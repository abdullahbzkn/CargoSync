using System.Text.Json;
using DocStream.LoadingDock.Core.Constants;
using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Messaging;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

namespace DocStream.LoadingDock.Infrastructure.Messaging;

public class CameraFrameConsumerWorker : BackgroundService
{
    private readonly IMessageConsumer _messageConsumer;
    private readonly ILogger<CameraFrameConsumerWorker> _logger;

    public CameraFrameConsumerWorker(IMessageConsumer messageConsumer, ILogger<CameraFrameConsumerWorker> logger)
    {
        _messageConsumer = messageConsumer;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        var delay = TimeSpan.FromSeconds(2);

        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                await _messageConsumer.StartConsumingAsync(
                    RabbitMqQueues.CameraFrames,
                    HandleMessageAsync,
                    stoppingToken);
                return;
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogWarning(
                    ex,
                    "RabbitMQ consumer başlatılamadı, {DelaySeconds}s sonra tekrar denenecek.",
                    delay.TotalSeconds);
                await Task.Delay(delay, stoppingToken);
                delay = TimeSpan.FromSeconds(Math.Min(delay.TotalSeconds * 2, 30));
            }
        }
    }

    private Task HandleMessageAsync(string message, CancellationToken cancellationToken)
    {
        var frame = JsonSerializer.Deserialize<CameraFrameMessage>(message);

        if (frame is null)
        {
            _logger.LogWarning("camera.frames kuyruğundan geçersiz mesaj alındı.");
            return Task.CompletedTask;
        }

        _logger.LogInformation(
            "camera.frames mesajı alındı. ScannedLoadId={ScannedLoadId}, Shipment={ShipmentNumber}, Product={ProductCode}",
            frame.ScannedLoadId,
            frame.ShipmentNumber,
            frame.ProductCode);

        return Task.CompletedTask;
    }

    public override async Task StopAsync(CancellationToken cancellationToken)
    {
        await _messageConsumer.StopConsumingAsync(cancellationToken);
        await base.StopAsync(cancellationToken);
    }
}
