using DocStream.LoadingDock.Core.Enums;

namespace DocStream.LoadingDock.Core.Models;

public class ExpectedLoad
{
    public Guid Id { get; set; }
    public string ShipmentNumber { get; set; } = string.Empty;
    public string ProductCode { get; set; } = string.Empty;
    public string BatchNumber { get; set; } = string.Empty;
    public decimal Quantity { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public ExpectedLoadStatus Status { get; set; } = ExpectedLoadStatus.Pending;
}
