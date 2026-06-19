namespace DocStream.LoadingDock.Application.DTOs;

public class ScannedLoadResponse
{
    public Guid Id { get; set; }
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string BatchNumber { get; set; } = string.Empty;
    public decimal? Quantity { get; set; }
    public string CameraId { get; set; } = string.Empty;
    public DateTimeOffset CapturedAt { get; set; }
    public string MatchResult { get; set; } = string.Empty;
    public string Message { get; set; } = string.Empty;
    public Guid? MatchedExpectedLoadId { get; set; }
}
