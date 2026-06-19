using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace DocStream.LoadingDock.Infrastructure.Persistence.Migrations
{
    /// <inheritdoc />
    public partial class InitialCreate : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "ExpectedLoads",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "uuid", nullable: false),
                    ShipmentNumber = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    ProductCode = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    BatchNumber = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    Quantity = table.Column<decimal>(type: "numeric(18,4)", precision: 18, scale: 4, nullable: false),
                    CreatedAt = table.Column<DateTimeOffset>(type: "timestamp with time zone", nullable: false),
                    Status = table.Column<string>(type: "character varying(50)", maxLength: 50, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_ExpectedLoads", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "ScannedLoads",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "uuid", nullable: false),
                    ExpectedLoadId = table.Column<Guid>(type: "uuid", nullable: true),
                    ProductCode = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    BatchNumber = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    Quantity = table.Column<decimal>(type: "numeric(18,4)", precision: 18, scale: 4, nullable: true),
                    CapturedAt = table.Column<DateTimeOffset>(type: "timestamp with time zone", nullable: false),
                    CameraId = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    RawOcrText = table.Column<string>(type: "text", nullable: true),
                    MatchResult = table.Column<string>(type: "character varying(50)", maxLength: 50, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_ScannedLoads", x => x.Id);
                    table.ForeignKey(
                        name: "FK_ScannedLoads_ExpectedLoads_ExpectedLoadId",
                        column: x => x.ExpectedLoadId,
                        principalTable: "ExpectedLoads",
                        principalColumn: "Id",
                        onDelete: ReferentialAction.SetNull);
                });

            migrationBuilder.CreateIndex(
                name: "IX_ExpectedLoads_ShipmentNumber",
                table: "ExpectedLoads",
                column: "ShipmentNumber");

            migrationBuilder.CreateIndex(
                name: "IX_ScannedLoads_ExpectedLoadId",
                table: "ScannedLoads",
                column: "ExpectedLoadId");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "ScannedLoads");

            migrationBuilder.DropTable(
                name: "ExpectedLoads");
        }
    }
}
