using DocStream.LoadingDock.Application.Services;
using DocStream.LoadingDock.Core.Enums;
using DocStream.LoadingDock.Core.Models;

namespace DocStream.LoadingDock.Application.Tests;

public class LoadVerificationServiceTests
{
    private readonly LoadVerificationService _service = new();

    private static ExpectedLoad CreateExpected(
        string product = "PAL-ALPHA",
        string batch = "BATCH-01",
        decimal quantity = 10) =>
        new()
        {
            Id = Guid.NewGuid(),
            ShipmentNumber = "SHP-SUNUM-001",
            ProductCode = product,
            BatchNumber = batch,
            Quantity = quantity,
            Status = ExpectedLoadStatus.Pending
        };

    private static ScannedLoad CreateScanned(
        string product = "PAL-ALPHA",
        string batch = "BATCH-01",
        decimal? quantity = 10) =>
        new()
        {
            Id = Guid.NewGuid(),
            ShipmentNumber = "SHP-SUNUM-001",
            ProductCode = product,
            BatchNumber = batch,
            Quantity = quantity,
            CameraId = "CAM-TEST"
        };

    [Fact]
    public async Task MatchAsync_AllFieldsMatch_ReturnsMatch()
    {
        var result = await _service.MatchAsync(CreateExpected(), CreateScanned());

        Assert.Equal(LoadMatchStatus.Match, result.Status);
        Assert.NotNull(result.MatchedExpectedLoadId);
    }

    [Fact]
    public async Task MatchAsync_ProductMismatch_ReturnsMismatch()
    {
        var result = await _service.MatchAsync(CreateExpected(), CreateScanned(product: "PAL-WRONG"));

        Assert.Equal(LoadMatchStatus.Mismatch, result.Status);
        Assert.Null(result.MatchedExpectedLoadId);
        Assert.Contains("ürün yok", result.Message, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public async Task MatchAsync_BatchMismatch_ReturnsMismatch()
    {
        var result = await _service.MatchAsync(CreateExpected(), CreateScanned(batch: "BATCH-99"));

        Assert.Equal(LoadMatchStatus.Mismatch, result.Status);
        Assert.Contains("Parti numarası uyuşmuyor", result.Message);
    }

    [Fact]
    public async Task MatchAsync_QuantityLess_ReturnsMismatch()
    {
        var result = await _service.MatchAsync(CreateExpected(quantity: 150), CreateScanned(quantity: 50));

        Assert.Equal(LoadMatchStatus.Mismatch, result.Status);
        Assert.Contains("Miktar uyuşmuyor", result.Message);
    }

    [Fact]
    public async Task MatchAsync_QuantityGreater_ReturnsMismatch()
    {
        var result = await _service.MatchAsync(CreateExpected(quantity: 150), CreateScanned(quantity: 200));

        Assert.Equal(LoadMatchStatus.Mismatch, result.Status);
        Assert.Contains("Miktar uyuşmuyor", result.Message);
    }

    [Fact]
    public async Task MatchAsync_MissingScannedBatch_WhenExpectedBatchSet_ReturnsMismatch()
    {
        var result = await _service.MatchAsync(CreateExpected(), CreateScanned(batch: ""));

        Assert.Equal(LoadMatchStatus.Mismatch, result.Status);
        Assert.Contains("Parti numarası okunamadı", result.Message);
    }

    [Fact]
    public async Task MatchAsync_MissingScannedQuantity_ReturnsMismatch()
    {
        var result = await _service.MatchAsync(CreateExpected(), CreateScanned(quantity: null));

        Assert.Equal(LoadMatchStatus.Mismatch, result.Status);
        Assert.Contains("Miktar okunamadı", result.Message);
    }

    [Fact]
    public async Task MatchAsync_EmptyExpectedBatch_SkipsBatchCheck()
    {
        var expected = CreateExpected(batch: "");
        var scanned = CreateScanned(batch: "");

        var result = await _service.MatchAsync(expected, scanned);

        Assert.Equal(LoadMatchStatus.Match, result.Status);
    }
}
