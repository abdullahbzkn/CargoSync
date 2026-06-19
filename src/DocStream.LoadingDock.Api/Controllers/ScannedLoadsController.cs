using DocStream.LoadingDock.Application.DTOs;
using DocStream.LoadingDock.Application.Interfaces;
using Microsoft.AspNetCore.Mvc;

namespace DocStream.LoadingDock.Api.Controllers;

[ApiController]
[Route("api/scanned-loads")]
public class ScannedLoadsController : ControllerBase
{
    private readonly IScannedLoadService _scannedLoadService;

    public ScannedLoadsController(IScannedLoadService scannedLoadService)
    {
        _scannedLoadService = scannedLoadService;
    }

    [HttpPost]
    public async Task<ActionResult<ScannedLoadResponse>> Process(
        [FromBody] CreateScannedLoadRequest request,
        CancellationToken cancellationToken)
    {
        var result = await _scannedLoadService.ProcessAsync(request, cancellationToken);
        return Ok(result);
    }

    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<ScannedLoadResponse>>> GetAll(
        [FromQuery] int? limit,
        CancellationToken cancellationToken)
    {
        var results = await _scannedLoadService.GetAllAsync(limit, cancellationToken);
        return Ok(results);
    }

    [HttpGet("latest")]
    public async Task<ActionResult<ScannedLoadResponse>> GetLatest(CancellationToken cancellationToken)
    {
        var result = await _scannedLoadService.GetLatestAsync(cancellationToken);
        if (result is null)
        {
            return NotFound(new { message = "No scanned loads found." });
        }

        return Ok(result);
    }
}
