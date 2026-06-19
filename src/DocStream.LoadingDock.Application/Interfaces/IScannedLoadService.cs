using DocStream.LoadingDock.Application.DTOs;

namespace DocStream.LoadingDock.Application.Interfaces;

public interface IScannedLoadService
{
    Task<ScannedLoadResponse> ProcessAsync(CreateScannedLoadRequest request, CancellationToken cancellationToken = default);
    Task<ScannedLoadResponse?> GetLatestAsync(CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ScannedLoadResponse>> GetAllAsync(int? limit = null, CancellationToken cancellationToken = default);
}
