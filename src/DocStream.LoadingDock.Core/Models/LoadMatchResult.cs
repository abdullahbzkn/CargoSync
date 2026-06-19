using DocStream.LoadingDock.Core.Enums;

namespace DocStream.LoadingDock.Core.Models;

public class LoadMatchResult
{
    public LoadMatchStatus Status { get; set; }
    public string Message { get; set; } = string.Empty;
    public Guid? MatchedExpectedLoadId { get; set; }
}
