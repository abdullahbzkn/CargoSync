namespace DocStream.LoadingDock.Core.Messaging;

public class CameraFrameMessage
{
    public Guid ScannedLoadId { get; set; }
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string BatchNumber { get; set; } = string.Empty;
    public decimal? Quantity { get; set; }
    public string CameraId { get; set; } = string.Empty;
    public DateTimeOffset CapturedAt { get; set; }
    public string? RawOcrText { get; set; }
}
