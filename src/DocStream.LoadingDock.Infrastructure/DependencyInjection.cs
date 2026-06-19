using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Infrastructure.Messaging;
using DocStream.LoadingDock.Infrastructure.Persistence;
using DocStream.LoadingDock.Infrastructure.Persistence.Repositories;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace DocStream.LoadingDock.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, IConfiguration configuration)
    {
        services.Configure<RabbitMqSettings>(configuration.GetSection(RabbitMqSettings.SectionName));

        services.AddDbContext<AppDbContext>(options =>
            options.UseNpgsql(configuration.GetConnectionString("DefaultConnection")));

        services.AddScoped<IExpectedLoadRepository, ExpectedLoadRepository>();
        services.AddScoped<IScannedLoadRepository, ScannedLoadRepository>();
        services.AddSingleton<IMessagePublisher, RabbitMqPublisher>();
        services.AddSingleton<IMessageConsumer, RabbitMqConsumer>();
        services.AddHostedService<CameraFrameConsumerWorker>();

        return services;
    }
}
