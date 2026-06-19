using DocStream.LoadingDock.Application.Interfaces;
using DocStream.LoadingDock.Application.Services;
using DocStream.LoadingDock.Core.Interfaces;
using Microsoft.Extensions.DependencyInjection;

namespace DocStream.LoadingDock.Application;

public static class DependencyInjection
{
    public static IServiceCollection AddApplication(this IServiceCollection services)
    {
        services.AddScoped<ILoadMatchService, LoadVerificationService>();
        services.AddScoped<IExpectedLoadService, ExpectedLoadService>();
        services.AddScoped<IScannedLoadService, ScannedLoadProcessingService>();
        return services;
    }
}
