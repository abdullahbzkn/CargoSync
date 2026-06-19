using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Models;
using Microsoft.EntityFrameworkCore;

namespace DocStream.LoadingDock.Infrastructure.Persistence.Repositories;

public class ScannedLoadRepository : IScannedLoadRepository
{
    private readonly AppDbContext _context;

    public ScannedLoadRepository(AppDbContext context)
    {
        _context = context;
    }

    public async Task<ScannedLoad?> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        return await _context.ScannedLoads
            .AsNoTracking()
            .Include(s => s.ExpectedLoad)
            .FirstOrDefaultAsync(s => s.Id == id, cancellationToken);
    }

    public async Task<ScannedLoad?> GetLatestAsync(CancellationToken cancellationToken = default)
    {
        return await _context.ScannedLoads
            .AsNoTracking()
            .Include(s => s.ExpectedLoad)
            .OrderByDescending(s => s.CapturedAt)
            .FirstOrDefaultAsync(cancellationToken);
    }

    public async Task<IReadOnlyList<ScannedLoad>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        return await _context.ScannedLoads
            .AsNoTracking()
            .Include(s => s.ExpectedLoad)
            .OrderByDescending(s => s.CapturedAt)
            .ToListAsync(cancellationToken);
    }

    public async Task AddAsync(ScannedLoad scannedLoad, CancellationToken cancellationToken = default)
    {
        await _context.ScannedLoads.AddAsync(scannedLoad, cancellationToken);
        await _context.SaveChangesAsync(cancellationToken);
    }

    public async Task UpdateAsync(ScannedLoad scannedLoad, CancellationToken cancellationToken = default)
    {
        _context.ScannedLoads.Update(scannedLoad);
        await _context.SaveChangesAsync(cancellationToken);
    }
}
