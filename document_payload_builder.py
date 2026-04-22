#document_payload_builder.py
import base64
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from string import Template


@dataclass
class AccountConfirmationData:
    customer_name: str
    account_number: str
    account_type: str
    branch_name: str
    branch_code: str
    opened_date: str
    consultant_name: str


class DocumentPayloadBuilder:
    """Builds and base64-encodes XML payloads for a document generation service."""

    def __init__(
        self,
        template_id: str,
        stamp_label: str,
        stamp_code: str,
        footer_line_2: str,
        footer_line_3: str,
        footer_line_4: str,
        template_dir: str,
    ) -> None:
        self.template_id = template_id
        self.stamp_label = stamp_label
        self.stamp_code = stamp_code
        self.footer_line_2 = footer_line_2
        self.footer_line_3 = footer_line_3
        self.footer_line_4 = footer_line_4
        self.template_dir = Path(template_dir)

    def get_encoded_string(self, record: AccountConfirmationData) -> str:
        values_map = {
            "template_id": self.template_id,
            "name": record.customer_name,
            "surname": "",
            "comm_data_date": datetime.now().strftime("%Y-%m-%d"),
            "account_number": record.account_number,
            "account_type": record.account_type,
            "branch_name": record.branch_name,
            "branch_code": record.branch_code,
            "date_acc_opened": record.opened_date,
            "account_purpose": "Business Account",
            "account_note": "This account confirmation is generated for demonstration purposes.",
            "se_name": "",
            "stamp_branch": self.stamp_label,
            "stamp_date": datetime.now().strftime("%d-%m-%Y"),
            "stamp_branch_code": self.stamp_code,
            "line1": record.consultant_name,
            "line2": self.footer_line_2,
            "line3": self.footer_line_3,
            "line4": self.footer_line_4,
        }

        xml_request = self.replace_values_in_template(
            values_map=values_map,
            template_filename="document_input.xml",
            clean_empty_tags=True,
        )
        return base64.b64encode(xml_request.encode("utf-8")).decode("utf-8")

    def replace_values_in_template(
        self,
        values_map: dict[str, str],
        template_filename: str,
        clean_empty_tags: bool = True,
    ) -> str:
        file_path = self.template_dir / template_filename
        template_content = file_path.read_text(encoding="utf-8")

        template = Template(template_content)
        resolved_request = template.safe_substitute(values_map)

        if clean_empty_tags:
            resolved_request = self.clean_empty_tags(resolved_request)

        return resolved_request

    @staticmethod
    def clean_empty_tags(xml_text: str) -> str:
        patterns = [
            r"\s*<\w+>\${\w+}</\w+>",
            r"\s*<\w+:\w+>\${\w+}</\w+:\w+>",
            r"\s*<\w+\s*/>",
            r"\s*<\w+:\w+\s*/>",
            r"\s*<\w+/>",
            r"\s*<\w+:\w+/>",
            r"\s*<\w+></\w+>",
            r"\s*<\w+:\w+></\w+:\w+>",
            r"\s*<\w+>\n*\s*</\w+>",
            r"\s*<\w+:\w+>\n*\s*</\w+:\w+>",
            r"\s*<\w+>\r*\s*</\w+>",
            r"\s*<\w+:\w+>\r*\s*</\w+:\w+>",
            r"\s*<\w+>\r\n*\s*</\w+>",
            r"\s*<\w+:\w+>\r\n*\s*</\w+:\w+>",
        ]

        for pattern in patterns:
            xml_text = re.sub(pattern, "", xml_text)

        return xml_text