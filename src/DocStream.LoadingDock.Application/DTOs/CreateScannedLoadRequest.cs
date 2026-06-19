namespace DocStream.LoadingDock.Application.DTOs;

public class CreateScannedLoadRequest
{
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string BatchNumber { get; set; } = string.Empty;
    public decimal? Quantity { get; set; }
    public string CameraId { get; set; } = string.Empty;
    public string? RawOcrText { get; set; }
}
