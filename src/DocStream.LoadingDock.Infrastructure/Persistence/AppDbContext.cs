using DocStream.LoadingDock.Core.Models;
using Microsoft.EntityFrameworkCore;

namespace DocStream.LoadingDock.Infrastructure.Persistence;

public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options)
    {
    }

    public DbSet<ExpectedLoad> ExpectedLoads => Set<ExpectedLoad>();
    public DbSet<ScannedLoad> ScannedLoads => Set<ScannedLoad>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<ExpectedLoad>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.ShipmentNumber).HasMaxLength(100).IsRequired();
            entity.Property(e => e.ProductCode).HasMaxLength(100).IsRequired();
            entity.Property(e => e.BatchNumber).HasMaxLength(100);
            entity.Property(e => e.Quantity).HasPrecision(18, 4);
            entity.Property(e => e.Status).HasConversion<string>().HasMaxLength(50);
            entity.HasIndex(e => e.ShipmentNumber);
        });

        modelBuilder.Entity<ScannedLoad>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.ShipmentNumber).HasMaxLength(100);
            entity.Property(e => e.ProductCode).HasMaxLength(100).IsRequired();
            entity.Property(e => e.BatchNumber).HasMaxLength(100);
            entity.Property(e => e.Quantity).HasPrecision(18, 4);
            entity.Property(e => e.CameraId).HasMaxLength(100).IsRequired();
            entity.Property(e => e.MatchResult).HasConversion<string>().HasMaxLength(50);
            entity.Property(e => e.MatchMessage).HasMaxLength(500);
            entity.HasOne(e => e.ExpectedLoad)
                .WithMany()
                .HasForeignKey(e => e.ExpectedLoadId)
                .OnDelete(DeleteBehavior.SetNull);
        });
    }
}
