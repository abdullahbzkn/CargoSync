using DocStream.LoadingDock.Application.DTOs;
using DocStream.LoadingDock.Application.Interfaces;
using DocStream.LoadingDock.Core.Enums;
using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Models;

namespace DocStream.LoadingDock.Application.Services;

public class ExpectedLoadService : IExpectedLoadService
{
    private readonly IExpectedLoadRepository _repository;

    public ExpectedLoadService(IExpectedLoadRepository repository)
    {
        _repository = repository;
    }

    public async Task<ExpectedLoadResponse> CreateAsync(CreateExpectedLoadRequest request, CancellationToken cancellationToken = default)
    {
        var entity = new ExpectedLoad
        {
            Id = Guid.NewGuid(),
            ShipmentNumber = request.ShipmentNumber,
            ProductCode = request.ProductCode,
            BatchNumber = request.BatchNumber,
            Quantity = request.Quantity,
            CreatedAt = DateTimeOffset.UtcNow,
            Status = ExpectedLoadStatus.Pending
        };

        await _repository.AddAsync(entity, cancellationToken);
        return MapToResponse(entity);
    }

    public async Task<IReadOnlyList<ExpectedLoadResponse>> GetPendingByShipmentAsync(string shipmentNumber, CancellationToken cancellationToken = default)
    {
        var loads = await _repository.GetPendingByShipmentAsync(shipmentNumber, cancellationToken);
        return loads.Select(MapToResponse).ToList();
    }

    public async Task<IReadOnlyList<ExpectedLoadResponse>> GetPendingAsync(string? shipmentNumber = null, CancellationToken cancellationToken = default)
    {
        var loads = string.IsNullOrWhiteSpace(shipmentNumber)
            ? await _repository.GetAllPendingAsync(cancellationToken)
            : await _repository.GetPendingByShipmentAsync(shipmentNumber, cancellationToken);

        return loads.Select(MapToResponse).ToList();
    }

    public async Task<bool> DeleteAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var entity = await _repository.GetByIdAsync(id, cancellationToken);
        if (entity is null || entity.Status != ExpectedLoadStatus.Pending)
        {
            return false;
        }

        return await _repository.DeleteAsync(id, cancellationToken);
    }

    public Task<int> ClearPendingAsync(string? shipmentNumber = null, CancellationToken cancellationToken = default)
        => _repository.DeletePendingAsync(shipmentNumber, cancellationToken);

    private static ExpectedLoadResponse MapToResponse(ExpectedLoad entity) => new()
    {
        Id = entity.Id,
        ShipmentNumber = entity.ShipmentNumber,
        ProductCode = entity.ProductCode,
        BatchNumber = entity.BatchNumber,
        Quantity = entity.Quantity,
        CreatedAt = entity.CreatedAt,
        Status = entity.Status.ToString()
    };
}
