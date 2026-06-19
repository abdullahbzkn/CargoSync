using DocStream.LoadingDock.Core.Models;

namespace DocStream.LoadingDock.Core.Interfaces;

public interface IScannedLoadRepository
{
    Task<ScannedLoad?> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<ScannedLoad?> GetLatestAsync(CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ScannedLoad>> GetAllAsync(CancellationToken cancellationToken = default);
    Task AddAsync(ScannedLoad scannedLoad, CancellationToken cancellationToken = default);
    Task UpdateAsync(ScannedLoad scannedLoad, CancellationToken cancellationToken = default);
}
