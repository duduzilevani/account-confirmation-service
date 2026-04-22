import tempfile
from pathlib import Path

from document_payload_builder import DocumentPayloadBuilder, AccountConfirmationData


def test_replace_values_in_template():
    with tempfile.TemporaryDirectory() as tmpdir:
        template_path = Path(tmpdir) / "document_input.xml"
        template_path.write_text(
            "<root><name>${name}</name><account>${account_number}</account></root>",
            encoding="utf-8",
        )

        builder = DocumentPayloadBuilder(
            template_id="sample-template",
            stamp_label="Sample Branch",
            stamp_code="000000",
            footer_line_2="Line 2",
            footer_line_3="Line 3",
            footer_line_4="Line 4",
            template_dir=tmpdir,
        )

        result = builder.replace_values_in_template(
            values_map={"name": "John", "account_number": "123456789"},
            template_filename="document_input.xml",
            clean_empty_tags=False,
        )

        assert "<name>John</name>" in result
        assert "<account>123456789</account>" in result


def test_clean_empty_tags_removes_empty_xml_nodes():
    xml_text = """
    <root>
        <name>John</name>
        <surname></surname>
        <address/>
    </root>
    """

    cleaned = DocumentPayloadBuilder.clean_empty_tags(xml_text)

    assert "<name>John</name>" in cleaned
    assert "<surname></surname>" not in cleaned
    assert "<address/>" not in cleaned


def test_get_encoded_string_returns_base64_text():
    with tempfile.TemporaryDirectory() as tmpdir:
        template_path = Path(tmpdir) / "document_input.xml"
        template_path.write_text(
            """
            <root>
                <template>${template_id}</template>
                <name>${name}</name>
                <account>${account_number}</account>
                <type>${account_type}</type>
                <branch>${branch_name}</branch>
                <branch_code>${branch_code}</branch_code>
                <opened>${date_acc_opened}</opened>
                <consultant>${line1}</consultant>
                <line2>${line2}</line2>
                <line3>${line3}</line3>
                <line4>${line4}</line4>
                <stamp>${stamp_branch}</stamp>
                <stamp_code>${stamp_branch_code}</stamp_code>
                <stamp_date>${stamp_date}</stamp_date>
                <comm_date>${comm_data_date}</comm_date>
                <surname>${surname}</surname>
                <id_number>${id_number}</id_number>
                <se_name>${se_name}</se_name>
            </root>
            """,
            encoding="utf-8",
        )

        builder = DocumentPayloadBuilder(
            template_id="sample-template",
            stamp_label="Sample Branch",
            stamp_code="000000",
            footer_line_2="Line 2",
            footer_line_3="Line 3",
            footer_line_4="Line 4",
            template_dir=tmpdir,
        )

        record = AccountConfirmationData(
            customer_name="Jane Doe",
            account_number="123456789",
            account_type="Business",
            branch_name="Main Branch",
            branch_code="123456",
            opened_date="2024-01-01",
            consultant_name="Consultant A",
        )

        encoded = builder.get_encoded_string(record)

        assert isinstance(encoded, str)
        assert len(encoded) > 0