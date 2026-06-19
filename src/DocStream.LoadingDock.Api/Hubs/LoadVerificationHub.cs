using Microsoft.AspNetCore.SignalR;

namespace DocStream.LoadingDock.Api.Hubs;

public class LoadVerificationHub : Hub
{
    public override Task OnConnectedAsync()
    {
        return base.OnConnectedAsync();
    }
}
