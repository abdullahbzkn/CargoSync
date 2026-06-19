using DocStream.LoadingDock.Api.Hubs;
using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Notifications;
using Microsoft.AspNetCore.SignalR;

namespace DocStream.LoadingDock.Api.Notifications;

public class SignalRLoadVerificationNotifier : ILoadVerificationNotifier
{
    private readonly IHubContext<LoadVerificationHub> _hubContext;

    public SignalRLoadVerificationNotifier(IHubContext<LoadVerificationHub> hubContext)
    {
        _hubContext = hubContext;
    }

    public Task NotifyMismatchAsync(LoadMismatchAlert alert, CancellationToken cancellationToken = default)
    {
        return _hubContext.Clients.All.SendAsync("LoadMismatchAlert", alert, cancellationToken);
    }

    public Task NotifyMatchAsync(LoadMatchApproved approval, CancellationToken cancellationToken = default)
    {
        return _hubContext.Clients.All.SendAsync("LoadMatchApproved", approval, cancellationToken);
    }
}
