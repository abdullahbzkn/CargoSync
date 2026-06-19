using DocStream.LoadingDock.Core.Notifications;

namespace DocStream.LoadingDock.Core.Interfaces;

public interface ILoadVerificationNotifier
{
    Task NotifyMismatchAsync(LoadMismatchAlert alert, CancellationToken cancellationToken = default);
    Task NotifyMatchAsync(LoadMatchApproved approval, CancellationToken cancellationToken = default);
}
