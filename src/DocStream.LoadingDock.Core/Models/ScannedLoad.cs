using DocStream.LoadingDock.Core.Enums;

namespace DocStream.LoadingDock.Core.Models;

public class ScannedLoad
{
    public Guid Id { get; set; }
    public Guid? ExpectedLoadId { get; set; }
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string BatchNumber { get; set; } = string.Empty;
    public decimal? Quantity { get; set; }
    public DateTimeOffset CapturedAt { get; set; }
    public string CameraId { get; set; } = string.Empty;
    public string? RawOcrText { get; set; }
    public LoadMatchStatus MatchResult { get; set; } = LoadMatchStatus.Pending;
    public string? MatchMessage { get; set; }

    public ExpectedLoad? ExpectedLoad { get; set; }
}
