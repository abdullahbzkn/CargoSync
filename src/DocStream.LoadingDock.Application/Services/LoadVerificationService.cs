using DocStream.LoadingDock.Core.Enums;
using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Models;

namespace DocStream.LoadingDock.Application.Services;

public class LoadVerificationService : ILoadMatchService
{
    public Task<LoadMatchResult> MatchAsync(
        ExpectedLoad expectedLoad,
        ScannedLoad scannedLoad,
        CancellationToken cancellationToken = default)
    {
        if (!string.Equals(expectedLoad.ProductCode, scannedLoad.ProductCode, StringComparison.OrdinalIgnoreCase))
        {
            return Task.FromResult(new LoadMatchResult
            {
                Status = LoadMatchStatus.Mismatch,
                Message = $"DUR! İrsaliyede bu ürün yok. Beklenen: {expectedLoad.ProductCode}, Okunan: {scannedLoad.ProductCode}",
                MatchedExpectedLoadId = null
            });
        }

        if (!string.IsNullOrWhiteSpace(expectedLoad.BatchNumber))
        {
            if (string.IsNullOrWhiteSpace(scannedLoad.BatchNumber))
            {
                return Task.FromResult(new LoadMatchResult
                {
                    Status = LoadMatchStatus.Mismatch,
                    Message = $"DUR! Parti numarası okunamadı. Beklenen: {expectedLoad.BatchNumber}",
                    MatchedExpectedLoadId = expectedLoad.Id
                });
            }

            if (!string.Equals(expectedLoad.BatchNumber, scannedLoad.BatchNumber, StringComparison.OrdinalIgnoreCase))
            {
                return Task.FromResult(new LoadMatchResult
                {
                    Status = LoadMatchStatus.Mismatch,
                    Message = $"DUR! Parti numarası uyuşmuyor. Beklenen: {expectedLoad.BatchNumber}, Okunan: {scannedLoad.BatchNumber}",
                    MatchedExpectedLoadId = expectedLoad.Id
                });
            }
        }

        if (!scannedLoad.Quantity.HasValue)
        {
            return Task.FromResult(new LoadMatchResult
            {
                Status = LoadMatchStatus.Mismatch,
                Message = $"DUR! Miktar okunamadı. Beklenen: {expectedLoad.Quantity}",
                MatchedExpectedLoadId = expectedLoad.Id
            });
        }

        if (scannedLoad.Quantity.Value != expectedLoad.Quantity)
        {
            return Task.FromResult(new LoadMatchResult
            {
                Status = LoadMatchStatus.Mismatch,
                Message = $"DUR! Miktar uyuşmuyor. Beklenen: {expectedLoad.Quantity}, Okunan: {scannedLoad.Quantity.Value}",
                MatchedExpectedLoadId = expectedLoad.Id
            });
        }

        return Task.FromResult(new LoadMatchResult
        {
            Status = LoadMatchStatus.Match,
            Message = "Eşleşme başarılı. Yükleme onaylandı.",
            MatchedExpectedLoadId = expectedLoad.Id
        });
    }
}
