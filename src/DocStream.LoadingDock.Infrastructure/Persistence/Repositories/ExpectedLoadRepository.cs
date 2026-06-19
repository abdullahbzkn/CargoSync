using DocStream.LoadingDock.Core.Enums;
using DocStream.LoadingDock.Core.Interfaces;
using DocStream.LoadingDock.Core.Models;
using Microsoft.EntityFrameworkCore;

namespace DocStream.LoadingDock.Infrastructure.Persistence.Repositories;

public class ExpectedLoadRepository : IExpectedLoadRepository
{
    private readonly AppDbContext _context;

    public ExpectedLoadRepository(AppDbContext context)
    {
        _context = context;
    }

    public async Task<ExpectedLoad?> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        return await _context.ExpectedLoads
            .AsNoTracking()
            .FirstOrDefaultAsync(e => e.Id == id, cancellationToken);
    }

    public async Task<IReadOnlyList<ExpectedLoad>> GetPendingByShipmentAsync(string shipmentNumber, CancellationToken cancellationToken = default)
    {
        return await _context.ExpectedLoads
            .AsNoTracking()
            .Where(e => e.ShipmentNumber == shipmentNumber && e.Status == ExpectedLoadStatus.Pending)
            .ToListAsync(cancellationToken);
    }

    public async Task<IReadOnlyList<ExpectedLoad>> GetAllPendingAsync(CancellationToken cancellationToken = default)
    {
        return await _context.ExpectedLoads
            .AsNoTracking()
            .Where(e => e.Status == ExpectedLoadStatus.Pending)
            .OrderByDescending(e => e.CreatedAt)
            .ToListAsync(cancellationToken);
    }

    public async Task<IReadOnlyList<ExpectedLoad>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        return await _context.ExpectedLoads
            .AsNoTracking()
            .OrderByDescending(e => e.CreatedAt)
            .ToListAsync(cancellationToken);
    }

    public async Task AddAsync(ExpectedLoad expectedLoad, CancellationToken cancellationToken = default)
    {
        await _context.ExpectedLoads.AddAsync(expectedLoad, cancellationToken);
        await _context.SaveChangesAsync(cancellationToken);
    }

    public async Task UpdateAsync(ExpectedLoad expectedLoad, CancellationToken cancellationToken = default)
    {
        _context.ExpectedLoads.Update(expectedLoad);
        await _context.SaveChangesAsync(cancellationToken);
    }

    public async Task<bool> DeleteAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var entity = await _context.ExpectedLoads.FindAsync([id], cancellationToken);
        if (entity is null)
        {
            return false;
        }

        _context.ExpectedLoads.Remove(entity);
        await _context.SaveChangesAsync(cancellationToken);
        return true;
    }

    public async Task<int> DeletePendingAsync(string? shipmentNumber = null, CancellationToken cancellationToken = default)
    {
        var query = _context.ExpectedLoads.Where(e => e.Status == ExpectedLoadStatus.Pending);
        if (!string.IsNullOrWhiteSpace(shipmentNumber))
        {
            query = query.Where(e => e.ShipmentNumber == shipmentNumber);
        }

        var entities = await query.ToListAsync(cancellationToken);
        if (entities.Count == 0)
        {
            return 0;
        }

        _context.ExpectedLoads.RemoveRange(entities);
        await _context.SaveChangesAsync(cancellationToken);
        return entities.Count;
    }
}
