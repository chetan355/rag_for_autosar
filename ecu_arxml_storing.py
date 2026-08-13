import json

def store_components(cursor, components):

    print("\n========== COMPONENTS ==========")

    for component in components:

        print(
            json.dumps(
                component,
                indent=4
            )
        )

        cursor.execute("""
            INSERT OR REPLACE INTO components
            (
                arxml_path,
                short_name,
                category,
                content_hash,
                raw_xml,
                source_file
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            component["arxml_path"],
            component["short_name"],
            component["category"],
            component["content_hash"],
            component["raw_xml"],
            component["source_file"]
        ))

def store_interfaces(cursor, interfaces):

    print("\n========== INTERFACES ==========")

    for interface in interfaces:

        data = {
            key: value
            for key, value in interface.items()
            if key not in (
                "data_elements",
                "operations"
            )
        }

        print(
            json.dumps(
                data,
                indent=4
            )
        )

        cursor.execute("""
            INSERT OR REPLACE INTO interfaces
            (
                arxml_path,
                short_name,
                interface_type,
                content_hash,
                source_file
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            interface["arxml_path"],
            interface["short_name"],
            interface["interface_type"],
            interface["content_hash"],
            interface["source_file"]
        ))


def get_component_id(cursor, arxml_path):

    row = cursor.execute("""
        SELECT id
        FROM components
        WHERE arxml_path = ?
    """, (arxml_path,)).fetchone()

    return row[0] if row else None

def get_interface_id(cursor, arxml_path):

    row = cursor.execute("""
        SELECT id
        FROM interfaces
        WHERE arxml_path = ?
    """, (arxml_path,)).fetchone()

    return row[0] if row else None

def store_ports(cursor, ports):

    print("\n========== PORTS ==========")

    for port in ports:

        print(
            json.dumps(
                port,
                indent=4
            )
        )

        component_id = get_component_id(
            cursor,
            port["component_path"]
        )

        interface_id = get_interface_id(
            cursor,
            port["interface_ref"]
        )

        if component_id is None:

            print(
                f"WARNING: Component not found: "
                f"{port['component_path']}"
            )

            continue

        if interface_id is None:

            print(
                f"WARNING: Interface not found: "
                f"{port['interface_ref']}"
            )

            continue

        cursor.execute("""
            INSERT OR REPLACE INTO ports
            (
                component_id,
                arxml_path,
                name,
                kind,
                interface_id
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            component_id,
            port["arxml_path"],
            port["name"],
            port["kind"],
            interface_id
        ))

def store_data_elements(cursor, interfaces):

    print("\n========== DATA ELEMENTS ==========")

    for interface in interfaces:

        interface_id = get_interface_id(
            cursor,
            interface["arxml_path"]
        )

        if interface_id is None:
            continue

        for element in interface.get(
            "data_elements",
            []
        ):

            print(
                json.dumps(
                    {
                        "interface_path":
                            interface["arxml_path"],
                        "interface_id":
                            interface_id,
                        "name":
                            element["name"],
                        "data_type":
                            element["data_type"]
                    },
                    indent=4
                )
            )

            cursor.execute("""
                INSERT INTO data_elements
                (
                    interface_id,
                    name,
                    data_type
                )
                VALUES (?, ?, ?)
            """, (
                interface_id,
                element["name"],
                element["data_type"]
            ))
def store_operations(cursor, interfaces):

    print("\n========== OPERATIONS ==========")

    for interface in interfaces:

        interface_id = get_interface_id(
            cursor,
            interface["arxml_path"]
        )

        if interface_id is None:
            continue

        for operation in interface.get(
            "operations",
            []
        ):

            print(
                json.dumps(
                    {
                        "interface_path":
                            interface["arxml_path"],
                        "name":
                            operation["name"]
                    },
                    indent=4
                )
            )

            cursor.execute("""
                INSERT INTO operations
                (
                    interface_id,
                    name
                )
                VALUES (?, ?)
            """, (
                interface_id,
                operation["name"]
            ))

def get_operation_id(
    cursor,
    interface_id,
    operation_name
):

    row = cursor.execute("""
        SELECT id
        FROM operations
        WHERE interface_id = ?
        AND name = ?
    """, (
        interface_id,
        operation_name
    )).fetchone()

    return row[0] if row else None

def store_operation_arguments(
    cursor,
    interfaces
):

    print(
        "\n========== OPERATION ARGUMENTS =========="
    )

    for interface in interfaces:

        interface_id = get_interface_id(
            cursor,
            interface["arxml_path"]
        )

        if interface_id is None:
            continue

        for operation in interface.get(
            "operations",
            []
        ):

            operation_id = get_operation_id(
                cursor,
                interface_id,
                operation["name"]
            )

            if operation_id is None:
                continue

            for argument in operation.get(
                "arguments",
                []
            ):

                data = {

                    "operation_id":
                        operation_id,

                    "name":
                        argument["name"],

                    "direction":
                        argument["direction"],

                    "data_type":
                        argument["data_type"]
                }

                print(
                    json.dumps(
                        data,
                        indent=4
                    )
                )

                cursor.execute("""
                    INSERT INTO operation_arguments
                    (
                        operation_id,
                        name,
                        direction,
                        data_type
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    operation_id,
                    argument["name"],
                    argument["direction"],
                    argument["data_type"]
                ))

def get_port_id(cursor, arxml_path):

    row = cursor.execute("""
        SELECT id
        FROM ports
        WHERE arxml_path = ?
    """, (arxml_path,)).fetchone()

    return row[0] if row else None

def store_connectors(cursor, connectors):

    print("\n========== CONNECTORS ==========")

    for connector in connectors:

        provider_id = None
        requester_id = None

        if connector["provider_port_ref"]:

            provider_id = get_port_id(
                cursor,
                connector["provider_port_ref"]
            )

        if connector["requester_port_ref"]:

            requester_id = get_port_id(
                cursor,
                connector["requester_port_ref"]
            )

        data = {

            "composition_path":
                connector["composition_path"],

            "provider_port_ref":
                connector["provider_port_ref"],

            "provider_port_id":
                provider_id,

            "requester_port_ref":
                connector["requester_port_ref"],

            "requester_port_id":
                requester_id,

            "type":
                connector["type"]
        }

        print(
            json.dumps(
                data,
                indent=4
            )
        )

        cursor.execute("""
            INSERT INTO connectors
            (
                composition_path,
                provider_port_id,
                requester_port_id,
                type
            )
            VALUES (?, ?, ?, ?)
        """, (
            connector["composition_path"],
            provider_id,
            requester_id,
            connector["type"]
        ))