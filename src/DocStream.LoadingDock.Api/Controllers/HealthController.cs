using Microsoft.AspNetCore.Mvc;

namespace DocStream.LoadingDock.Api.Controllers;

[ApiController]
[Route("health")]
public class HealthController : ControllerBase
{
    [HttpGet]
    public IActionResult Get()
    {
        return Ok(new
        {
            status = "healthy",
            service = "DocStream.LoadingDock.Api",
            timestamp = DateTimeOffset.UtcNow
        });
    }
}
