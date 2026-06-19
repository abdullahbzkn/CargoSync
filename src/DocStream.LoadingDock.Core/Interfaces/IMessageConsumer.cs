namespace DocStream.LoadingDock.Core.Interfaces;

public interface IMessageConsumer
{
    Task StartConsumingAsync(string queueName, Func<string, CancellationToken, Task> onMessageReceived, CancellationToken cancellationToken = default);
    Task StopConsumingAsync(CancellationToken cancellationToken = default);
}
