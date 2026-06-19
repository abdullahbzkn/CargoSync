namespace DocStream.LoadingDock.Core.Notifications;

public class LoadMatchApproved
{
    public Guid ScannedLoadId { get; set; }
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string Message { get; set; } = string.Empty;
    public DateTimeOffset Timestamp { get; set; }
}
