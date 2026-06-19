namespace DocStream.LoadingDock.Application.DTOs;

public class CreateExpectedLoadRequest
{
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string BatchNumber { get; set; } = string.Empty;
    public decimal Quantity { get; set; }
}
