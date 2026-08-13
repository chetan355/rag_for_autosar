import sqlite_db
import ecu_arxml_storing as eas
import ecu_arxml_parsing as eap
import json
def store_all(data, cursor):

    # --------------------------------------------------------
    # 1. COMPONENTS
    # --------------------------------------------------------

    eas.store_components(
        cursor,
        data["components"]
    )

    # --------------------------------------------------------
    # 2. INTERFACES
    # --------------------------------------------------------

    eas.store_interfaces(
        cursor,
        data["interfaces"]
    )

    # --------------------------------------------------------
    # 3. PORTS
    # --------------------------------------------------------

    eas.store_ports(
        cursor,
        data["ports"]
    )

    # --------------------------------------------------------
    # 4. DATA ELEMENTS
    # --------------------------------------------------------

    eas.store_data_elements(
        cursor,
        data["interfaces"]
    )

    # --------------------------------------------------------
    # 5. OPERATIONS
    # --------------------------------------------------------

    eas.store_operations(
        cursor,
        data["interfaces"]
    )

    # --------------------------------------------------------
    # 6. OPERATION ARGUMENTS
    # --------------------------------------------------------

    eas.store_operation_arguments(
        cursor,
        data["interfaces"]
    )

    # --------------------------------------------------------
    # 7. CONNECTORS
    # --------------------------------------------------------

    eas.store_connectors(
        cursor,
        data["connectors"]
    )
def main():

    arxml_file = "EcuExtract.arxml"

    cursor, conn = sqlite_db.get_connection(
        "autosar_arxml.db"
    )

    try:
        sqlite_db.init_schema(
            cursor,
            conn
        )

        # --------------------------------------------
        # PARSE
        # --------------------------------------------

        data = eap.parse(
            arxml_file
        )

        # --------------------------------------------
        # PRINT COMPLETE PARSED JSON
        # --------------------------------------------

        print(
            "\n======================================"
        )

        print(
            "COMPLETE PARSED ARXML JSON"
        )

        print(
            "======================================"
        )

        print(
            json.dumps(
                data,
                indent=4
            )
        )

        # --------------------------------------------
        # STORE
        # --------------------------------------------

        store_all(
            data,
            cursor
        )

        print(
            "\nData successfully stored."
        )

    except Exception as e:

        print(
            f"ERROR: {e}"
        )

        raise

    finally:

        conn.close()


if __name__ == "__main__":
    main()