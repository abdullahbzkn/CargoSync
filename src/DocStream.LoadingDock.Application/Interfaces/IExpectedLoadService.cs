using DocStream.LoadingDock.Application.DTOs;

namespace DocStream.LoadingDock.Application.Interfaces;

public interface IExpectedLoadService
{
    Task<ExpectedLoadResponse> CreateAsync(CreateExpectedLoadRequest request, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ExpectedLoadResponse>> GetPendingAsync(string? shipmentNumber = null, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<ExpectedLoadResponse>> GetPendingByShipmentAsync(string shipmentNumber, CancellationToken cancellationToken = default);
    Task<bool> DeleteAsync(Guid id, CancellationToken cancellationToken = default);
    Task<int> ClearPendingAsync(string? shipmentNumber = null, CancellationToken cancellationToken = default);
}
