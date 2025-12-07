from usecases.interfaces.i_table_repository import ITableRepository
import sqlite3
from typing import Optional, List
from entities.table import Table, Status
from entities.consumed_item import ConsumedItem


class TableRepository(ITableRepository):
    def __init__(self, db_path):
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tables (
                id TEXT PRIMARY KEY,
                number INTEGER NOT NULL UNIQUE,
                status INTEGER NOT NULL,
                occupation_tax REAL DEFAULT 0,
                total REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS table_items (
                id TEXT PRIMARY KEY,
                table_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                product_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (table_id) REFERENCES tables(id) ON DELETE CASCADE
            )
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_table_items_table_id 
            ON table_items(table_id)
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tables_number 
            ON tables(number)
        """
        )

        conn.commit()
        conn.close()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _row_to_table(self, row, items: List[ConsumedItem] = None) -> Table:
        return Table(
            number=row["number"],
            id=str(row["id"]),
            status=Status(row["status"]),
            occupation_tax=row["occupation_tax"],
            itens=items if items is not None else [],
            total=row["total"],
        )

    def _row_to_consumed_item(self, row) -> ConsumedItem:
        item = ConsumedItem(
            product_id=row["product_id"],
            product_name=row["product_name"],
            product_price=row["product_price"],
            quantity=row["quantity"],
        )
        item.id = row["id"]
        return item

    def _get_table_items(self, table_id: str) -> List[ConsumedItem]:
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM table_items WHERE table_id = ? ORDER BY created_at",
            (table_id,),
        )

        rows = cursor.fetchall()
        conn.close()

        return [self._row_to_consumed_item(row) for row in rows]

    def save(self, table: Table) -> Table:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO tables (id, number, status, occupation_tax, total)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    str(table.id),
                    table.number,
                    table.status.value,
                    table.occupation_tax,
                    table.total,
                ),
            )

            if table.itens:
                for item in table.itens:
                    cursor.execute(
                        """
                        INSERT INTO table_items (
                            id, table_id, product_id, product_name, 
                            product_price, quantity, subtotal
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            str(item.id),
                            str(table.id),
                            str(item.product_id),
                            item.product_name,
                            item.product_price,
                            item.quantity,
                            item.subtotal,
                        ),
                    )

            conn.commit()
            return table

        except sqlite3.IntegrityError as e:
            conn.rollback()
            raise ValueError(f"Mesa com número {table.number} já existe") from e
        finally:
            conn.close()

    def get_by_id(self, table_id: str) -> Optional[Table]:
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tables WHERE id = ?", (str(table_id),))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        items = self._get_table_items(str(table_id))

        return self._row_to_table(row, items)

    def get_by_number(self, number: int) -> Optional[Table]:
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tables WHERE number = ?", (number,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        items = self._get_table_items(row["id"])
        return self._row_to_table(row, items)

    def get_all(self) -> List[Table]:
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tables ORDER BY number")
        rows = cursor.fetchall()
        conn.close()

        tables = []
        for row in rows:
            items = self._get_table_items(row["id"])
            tables.append(self._row_to_table(row, items))

        return tables

    def update(self, table: Table) -> Table:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                UPDATE tables 
                SET number = ?, 
                    status = ?, 
                    occupation_tax = ?, 
                    total = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """,
                (
                    table.number,
                    table.status.value,
                    table.occupation_tax,
                    table.total,
                    str(table.id),
                ),
            )

            if cursor.rowcount == 0:
                raise ValueError(f"Mesa com ID {table.id} não encontrada")

            cursor.execute(
                "DELETE FROM table_items WHERE table_id = ?", (str(table.id),)
            )

            if table.itens:
                for item in table.itens:
                    cursor.execute(
                        """
                        INSERT INTO table_items (
                            id, table_id, product_id, product_name, 
                            product_price, quantity, subtotal
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            str(item.id),
                            str(table.id),
                            str(item.product_id),
                            item.product_name,
                            item.product_price,
                            item.quantity,
                            item.subtotal,
                        ),
                    )

            conn.commit()
            return table

        except sqlite3.IntegrityError as e:
            conn.rollback()
            raise ValueError(f"Erro ao atualizar mesa: {e}") from e
        finally:
            conn.close()

    def delete(self, table_id: str) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM tables WHERE id = ?", (str(table_id),))
        deleted = cursor.rowcount > 0

        conn.commit()
        conn.close()

        return deleted

    def add_item_to_table(self, table_id: str, item: ConsumedItem) -> Table:
        table = self.get_by_id(table_id)

        if not table:
            raise ValueError(f"Mesa com ID {table_id} não encontrada")

        table.itens.append(item)
        table.calculate_total()

        return self.update(table)

    def remove_item_from_table(self, table_id: str, item_id: str) -> Table:
        table = self.get_by_id(table_id)

        if not table:
            raise ValueError(f"Mesa com ID {table_id} não encontrada")

        table.itens = [item for item in table.itens if str(item.id) != str(item_id)]
        table.calculate_total()

        return self.update(table)

    def update_table_status(self, table_id: str, status: Status) -> Table:
        table = self.get_by_id(table_id)

        if not table:
            raise ValueError(f"Mesa com ID {table_id} não encontrada")

        table.status = status
        return self.update(table)
