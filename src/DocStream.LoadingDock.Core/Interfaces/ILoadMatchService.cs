using DocStream.LoadingDock.Core.Models;

namespace DocStream.LoadingDock.Core.Interfaces;

public interface ILoadMatchService
{
    Task<LoadMatchResult> MatchAsync(ExpectedLoad expectedLoad, ScannedLoad scannedLoad, CancellationToken cancellationToken = default);
}
