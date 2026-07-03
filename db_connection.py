from contextlib import contextmanager
from typing import Iterator

import oracledb

from config import AppConfig


def build_dsn(config: AppConfig) -> str:
    """Create Oracle DSN from host, port, and either SID or service name."""

    # SID and service name are different Oracle connection styles.
    # If SMF_DB_SID is provided, use SID. Otherwise use service name.
    if config.smf_db_sid:
        return oracledb.makedsn(
            config.smf_db_host,
            config.smf_db_port,
            sid=config.smf_db_sid,
        )

    return oracledb.makedsn(
        config.smf_db_host,
        config.smf_db_port,
        service_name=config.smf_db_service_name,
    )


@contextmanager
def get_smf_connection(config: AppConfig) -> Iterator[oracledb.Connection]:
    """Open and close the SMF database connection for one voucher check."""

    # Thin mode does not require Oracle Instant Client.
    # If your local Oracle setup needs thick mode, configure Instant Client first.
    if config.oracle_client_mode == "thick":
        oracledb.init_oracle_client()

    connection = oracledb.connect(
        user=config.smf_db_username,
        password=config.smf_db_password,
        dsn=build_dsn(config),
    )

    try:
        yield connection
    finally:
        connection.close()
