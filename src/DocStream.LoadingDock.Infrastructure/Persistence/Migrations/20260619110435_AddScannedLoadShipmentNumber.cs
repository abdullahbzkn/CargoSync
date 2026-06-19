using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace DocStream.LoadingDock.Infrastructure.Persistence.Migrations
{
    /// <inheritdoc />
    public partial class AddScannedLoadShipmentNumber : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "ShipmentNumber",
                table: "ScannedLoads",
                type: "character varying(100)",
                maxLength: 100,
                nullable: false,
                defaultValue: "");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "ShipmentNumber",
                table: "ScannedLoads");
        }
    }
}
