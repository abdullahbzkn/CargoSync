import pytest

from app.services.parsers import ParseError, parse_invoice_text, parse_load_text, parse_pallet_text


class TestParseLoadText:
    def test_single_line_match_format(self):
        result = parse_load_text("SHP-SUNUM-001 PAL-ALPHA BATCH-01 QTY: 10")
        assert result.shipment_number == "SHP-SUNUM-001"
        assert result.product_code == "PAL-ALPHA"
        assert result.batch_number == "BATCH-01"
        assert result.quantity == 10

    def test_multiline_format(self):
        text = "SHP-SUNUM-001\nPAL-ALPHA\nBATCH-01\nQTY: 10"
        result = parse_load_text(text)
        assert result.shipment_number == "SHP-SUNUM-001"
        assert result.product_code == "PAL-ALPHA"
        assert result.quantity == 10

    def test_turkish_labels(self):
        text = "Sevkiyat: SHP-001\nÜrün: PAL-001 Lot: BATCH-01 Miktar: 5"
        result = parse_load_text(text)
        assert result.shipment_number == "SHP-001"
        assert result.product_code == "PAL-001"
        assert result.batch_number == "BATCH-01"
        assert result.quantity == 5

    def test_shipment_override_when_missing_in_ocr(self):
        result = parse_load_text(
            "PAL-ALPHA BATCH-01 QTY: 10",
            shipment_number="SHP-OVERRIDE-99",
        )
        assert result.shipment_number == "SHP-OVERRIDE-99"
        assert result.product_code == "PAL-ALPHA"

    def test_shipment_override_does_not_replace_ocr_shipment(self):
        result = parse_load_text(
            "SHP-OCR-001 PAL-ALPHA BATCH-01 QTY: 10",
            shipment_number="SHP-FORM-001",
        )
        assert result.shipment_number == "SHP-OCR-001"

    def test_distinct_shipment_numbers_remain_distinct(self):
        a = parse_load_text("SHP-DEMO-D4567E90 PAL-11322-JJ BATCH-ALT QTY:150")
        b = parse_load_text("SHP-DEMO-D4567H7E90 PAL-11322-JJ BATCH-ALT QTY:150")
        assert a.shipment_number != b.shipment_number
        assert a.shipment_number == "SHP-DEMO-D4567E90"
        assert b.shipment_number == "SHP-DEMO-D4567H7E90"

    @pytest.mark.parametrize(
        "text,missing_field",
        [
            ("PAL-ALPHA BATCH-01 QTY: 10", "shipmentNumber"),
            ("SHP-001 BATCH-01 QTY: 10", "productCode"),
            ("SHP-001 PAL-ALPHA QTY: 10", "batchNumber"),
            ("SHP-001 PAL-ALPHA BATCH-01", "quantity"),
        ],
    )
    def test_missing_field_raises_parse_error(self, text, missing_field):
        with pytest.raises(ParseError) as exc_info:
            parse_load_text(text)
        assert missing_field in str(exc_info.value)


class TestParseInvoiceText:
    def test_header_shipment_applied_to_lines(self):
        text = "Sevkiyat: SHP-SUNUM-001\nPAL-ALPHA BATCH-01 Miktar: 10"
        items = parse_invoice_text(text)
        assert len(items) == 1
        assert items[0].shipment_number == "SHP-SUNUM-001"
        assert items[0].product_code == "PAL-ALPHA"
        assert items[0].quantity == 10

    def test_skips_incomplete_lines(self):
        text = "Sevkiyat: SHP-001\nPAL-ALPHA BATCH-01 Miktar: 10\nincomplete line"
        items = parse_invoice_text(text)
        assert len(items) == 1

    def test_empty_invoice_raises(self):
        with pytest.raises(ParseError):
            parse_invoice_text("   ")

    def test_no_valid_lines_raises(self):
        with pytest.raises(ParseError):
            parse_invoice_text("Sevkiyat: SHP-001\nonly header here")


class TestParsePalletText:
    def test_includes_camera_id(self):
        result = parse_pallet_text(
            "SHP-001 PAL-001 BATCH-01 QTY: 1",
            camera_id="CAM-WEB-BROWSER",
        )
        assert result.camera_id == "CAM-WEB-BROWSER"
        assert result.shipment_number == "SHP-001"


class TestLabelParseMode:
    def test_keyence_style_label(self):
        result = parse_load_text(
            "D4567E90 11322-JJ 150",
            shipment_number="SHP-DEMO-D4567E90",
            batch_number="BATCH-ALT",
            parse_mode="label",
        )
        assert result.shipment_number == "SHP-DEMO-D4567E90"
        assert result.product_code == "PAL-11322-JJ"
        assert result.batch_number == "BATCH-ALT"
        assert result.quantity == 150

    def test_label_product_normalization(self):
        result = parse_load_text(
            "11322-JJ QTY: 25",
            shipment_number="SHP-001",
            batch_number="BATCH-ALT",
            parse_mode="label",
        )
        assert result.product_code == "PAL-11322-JJ"
        assert result.quantity == 25

    def test_label_batch_override_required_when_missing_on_label(self):
        with pytest.raises(ParseError) as exc_info:
            parse_load_text(
                "D4567E90 11322-JJ 150",
                shipment_number="SHP-DEMO-D4567E90",
                parse_mode="label",
            )
        assert "batchNumber" in str(exc_info.value)
