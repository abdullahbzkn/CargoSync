using DocStream.LoadingDock.Application.DTOs;
using DocStream.LoadingDock.Application.Interfaces;
using Microsoft.AspNetCore.Mvc;

namespace DocStream.LoadingDock.Api.Controllers;

[ApiController]
[Route("api/expected-loads")]
public class ExpectedLoadsController : ControllerBase
{
    private readonly IExpectedLoadService _expectedLoadService;

    public ExpectedLoadsController(IExpectedLoadService expectedLoadService)
    {
        _expectedLoadService = expectedLoadService;
    }

    [HttpPost]
    public async Task<ActionResult<ExpectedLoadResponse>> Create(
        [FromBody] CreateExpectedLoadRequest request,
        CancellationToken cancellationToken)
    {
        var result = await _expectedLoadService.CreateAsync(request, cancellationToken);
        return CreatedAtAction(nameof(GetPending), new { shipmentNumber = result.ShipmentNumber }, result);
    }

    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<ExpectedLoadResponse>>> GetPending(
        [FromQuery] string? shipmentNumber,
        CancellationToken cancellationToken)
    {
        var results = await _expectedLoadService.GetPendingAsync(shipmentNumber, cancellationToken);
        return Ok(results);
    }

    [HttpDelete("{id:guid}")]
    public async Task<IActionResult> Delete(Guid id, CancellationToken cancellationToken)
    {
        var deleted = await _expectedLoadService.DeleteAsync(id, cancellationToken);
        if (!deleted)
        {
            return NotFound(new { message = "Expected load not found or cannot be deleted." });
        }

        return NoContent();
    }

    [HttpDelete("clear")]
    public async Task<ActionResult<object>> ClearPending(
        [FromQuery] string? shipmentNumber,
        CancellationToken cancellationToken)
    {
        var count = await _expectedLoadService.ClearPendingAsync(shipmentNumber, cancellationToken);
        return Ok(new { deletedCount = count });
    }
}
