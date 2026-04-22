# account_repository.py
import logging
import sqlite3


class AccountRepository:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def get_opened_date(self, account_number: str) -> str | None:
        logging.info("Looking up opened date for account %s", account_number)

        query = """
            SELECT opened_date
            FROM account_details
            WHERE account_number = ?
            LIMIT 1
        """

        with sqlite3.connect(self.db_path) as connection:
            cursor = connection.cursor()
            cursor.execute(query, (account_number,))
            row = cursor.fetchone()

        return row[0] if row else None