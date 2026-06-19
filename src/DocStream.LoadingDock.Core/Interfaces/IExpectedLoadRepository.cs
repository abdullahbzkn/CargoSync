using DocStream.LoadingDock.Core.Models;

namespace DocStream.LoadingDock.Core.Interfaces;

public interface IExpectedLoadRepository
{
    Task<ExpectedLoad?> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ExpectedLoad>> GetPendingByShipmentAsync(string shipmentNumber, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ExpectedLoad>> GetAllPendingAsync(CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ExpectedLoad>> GetAllAsync(CancellationToken cancellationToken = default);
    Task AddAsync(ExpectedLoad expectedLoad, CancellationToken cancellationToken = default);
    Task UpdateAsync(ExpectedLoad expectedLoad, CancellationToken cancellationToken = default);
    Task<bool> DeleteAsync(Guid id, CancellationToken cancellationToken = default);
    Task<int> DeletePendingAsync(string? shipmentNumber = null, CancellationToken cancellationToken = default);
}
