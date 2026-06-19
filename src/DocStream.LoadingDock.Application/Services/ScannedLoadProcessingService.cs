using DocStream.LoadingDock.Application.DTOs;
using DocStream.LoadingDock.Application.Interfaces;
using DocStream.LoadingDock.Core.Constants;
using DocStream.LoadingDock.Core.Enums;
using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Messaging;
using DocStream.LoadingDock.Core.Models;
using DocStream.LoadingDock.Core.Notifications;

namespace DocStream.LoadingDock.Application.Services;

public class ScannedLoadProcessingService : IScannedLoadService
{
    private readonly IExpectedLoadRepository _expectedLoadRepository;
    private readonly IScannedLoadRepository _scannedLoadRepository;
    private readonly ILoadMatchService _loadMatchService;
    private readonly IMessagePublisher _messagePublisher;
    private readonly ILoadVerificationNotifier _notifier;

    public ScannedLoadProcessingService(
        IExpectedLoadRepository expectedLoadRepository,
        IScannedLoadRepository scannedLoadRepository,
        ILoadMatchService loadMatchService,
        IMessagePublisher messagePublisher,
        ILoadVerificationNotifier notifier)
    {
        _expectedLoadRepository = expectedLoadRepository;
        _scannedLoadRepository = scannedLoadRepository;
        _loadMatchService = loadMatchService;
        _messagePublisher = messagePublisher;
        _notifier = notifier;
    }

    public async Task<ScannedLoadResponse> ProcessAsync(CreateScannedLoadRequest request, CancellationToken cancellationToken = default)
    {
        var scannedLoad = new ScannedLoad
        {
            Id = Guid.NewGuid(),
            ShipmentNumber = request.ShipmentNumber,
            ProductCode = request.ProductCode,
            BatchNumber = request.BatchNumber,
            Quantity = request.Quantity,
            CapturedAt = DateTimeOffset.UtcNow,
            CameraId = request.CameraId,
            RawOcrText = request.RawOcrText,
            MatchResult = LoadMatchStatus.Pending
        };

        var pendingLoads = await _expectedLoadRepository.GetPendingByShipmentAsync(request.ShipmentNumber, cancellationToken);

        LoadMatchResult matchResult;

        if (pendingLoads.Count == 0)
        {
            matchResult = new LoadMatchResult
            {
                Status = LoadMatchStatus.Mismatch,
                Message = "DUR! Bu sevkiyat için bekleyen yük bulunamadı.",
                MatchedExpectedLoadId = null
            };
        }
        else
        {
            var candidate = pendingLoads.FirstOrDefault(e =>
                string.Equals(e.ProductCode, request.ProductCode, StringComparison.OrdinalIgnoreCase));

            if (candidate is not null)
            {
                matchResult = await _loadMatchService.MatchAsync(candidate, scannedLoad, cancellationToken);
            }
            else
            {
                matchResult = await _loadMatchService.MatchAsync(pendingLoads[0], scannedLoad, cancellationToken);
            }
        }

        scannedLoad.MatchResult = matchResult.Status;
        scannedLoad.MatchMessage = matchResult.Message;
        scannedLoad.ExpectedLoadId = matchResult.MatchedExpectedLoadId;

        await _scannedLoadRepository.AddAsync(scannedLoad, cancellationToken);

        if (matchResult.MatchedExpectedLoadId.HasValue)
        {
            var expectedLoad = pendingLoads.First(e => e.Id == matchResult.MatchedExpectedLoadId.Value);
            expectedLoad.Status = matchResult.Status == LoadMatchStatus.Match
                ? ExpectedLoadStatus.Matched
                : ExpectedLoadStatus.Mismatch;
            await _expectedLoadRepository.UpdateAsync(expectedLoad, cancellationToken);
        }

        await _messagePublisher.PublishAsync(RabbitMqQueues.CameraFrames, new CameraFrameMessage
        {
            ScannedLoadId = scannedLoad.Id,
            ShipmentNumber = request.ShipmentNumber,
            ProductCode = scannedLoad.ProductCode,
            BatchNumber = scannedLoad.BatchNumber,
            Quantity = scannedLoad.Quantity,
            CameraId = scannedLoad.CameraId,
            CapturedAt = scannedLoad.CapturedAt,
            RawOcrText = scannedLoad.RawOcrText
        }, cancellationToken);

        if (matchResult.Status == LoadMatchStatus.Mismatch)
        {
            await _notifier.NotifyMismatchAsync(new LoadMismatchAlert
            {
                ScannedLoadId = scannedLoad.Id,
                ShipmentNumber = request.ShipmentNumber,
                ProductCode = scannedLoad.ProductCode,
                Message = matchResult.Message,
                Timestamp = DateTimeOffset.UtcNow
            }, cancellationToken);
        }
        else if (matchResult.Status == LoadMatchStatus.Match)
        {
            await _notifier.NotifyMatchAsync(new LoadMatchApproved
            {
                ScannedLoadId = scannedLoad.Id,
                ShipmentNumber = request.ShipmentNumber,
                ProductCode = scannedLoad.ProductCode,
                Message = matchResult.Message,
                Timestamp = DateTimeOffset.UtcNow
            }, cancellationToken);
        }

        return new ScannedLoadResponse
        {
            Id = scannedLoad.Id,
            ShipmentNumber = request.ShipmentNumber,
            ProductCode = scannedLoad.ProductCode,
            BatchNumber = scannedLoad.BatchNumber,
            Quantity = scannedLoad.Quantity,
            CameraId = scannedLoad.CameraId,
            CapturedAt = scannedLoad.CapturedAt,
            MatchResult = matchResult.Status.ToString(),
            Message = matchResult.Message,
            MatchedExpectedLoadId = matchResult.MatchedExpectedLoadId
        };
    }

    public async Task<ScannedLoadResponse?> GetLatestAsync(CancellationToken cancellationToken = default)
    {
        var scannedLoad = await _scannedLoadRepository.GetLatestAsync(cancellationToken);
        if (scannedLoad is null)
        {
            return null;
        }

        return MapToResponse(scannedLoad);
    }

    public async Task<IReadOnlyList<ScannedLoadResponse>> GetAllAsync(int? limit = null, CancellationToken cancellationToken = default)
    {
        var cap = limit is > 0 ? limit.Value : 100;
        var scannedLoads = await _scannedLoadRepository.GetAllAsync(cancellationToken);
        return scannedLoads
            .Take(cap)
            .Select(MapToResponse)
            .ToList();
    }

    private static ScannedLoadResponse MapToResponse(ScannedLoad scannedLoad) => new()
    {
        Id = scannedLoad.Id,
        ShipmentNumber = scannedLoad.ShipmentNumber,
        ProductCode = scannedLoad.ProductCode,
        BatchNumber = scannedLoad.BatchNumber,
        Quantity = scannedLoad.Quantity,
        CameraId = scannedLoad.CameraId,
        CapturedAt = scannedLoad.CapturedAt,
        MatchResult = scannedLoad.MatchResult.ToString(),
        Message = ResolveDisplayMessage(scannedLoad),
        MatchedExpectedLoadId = scannedLoad.ExpectedLoadId
    };

    private static string ResolveDisplayMessage(ScannedLoad scannedLoad)
    {
        if (!string.IsNullOrWhiteSpace(scannedLoad.MatchMessage))
        {
            return scannedLoad.MatchMessage;
        }

        return scannedLoad.MatchResult switch
        {
            LoadMatchStatus.Match => "Eşleşme başarılı.",
            LoadMatchStatus.Mismatch => "Eşleşme başarısız.",
            _ => "Beklemede."
        };
    }
}
