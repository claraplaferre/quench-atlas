
import pandas as pd

from src.database import get_connection


def load_quench_data() -> pd.DataFrame:
    """Retrieve validated experimental data from PostgreSQL."""

    query = """
        SELECT
            l.lab_id,
            m.magnet_id,
            m.magnet_type,
            c.campaign_id,
            c.test_date,
            q.quench_number,
            q.quench_current_a,
            q.temperature_k
        FROM quench_events AS q
        JOIN test_campaigns AS c
            ON q.campaign_id = c.campaign_id
        JOIN magnets AS m
            ON c.magnet_id = m.magnet_id
        JOIN laboratories AS l
            ON c.lab_id = l.lab_id
        ORDER BY
            m.magnet_id,
            l.lab_id,
            q.quench_number
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)

            columns = [
                column.name
                for column in cursor.description
            ]

            rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=columns)
