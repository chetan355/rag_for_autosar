import xml.etree.ElementTree as ET
import hashlib



_NS = "http://autosar.org/schema/r4.0"


# ============================================================
# XML HELPERS
# ============================================================

def _tag(local_name):
    return f"{{{_NS}}}{local_name}"


def _local_tag(element):
    return element.tag.split("}")[-1]


def _text(element, tag_name):
    child = element.find(_tag(tag_name))

    if child is not None and child.text:
        return child.text.strip()

    return ""


def _type_ref(element):
    ref = element.find(".//" + _tag("TYPE-TREF"))

    if ref is not None and ref.text:
        return ref.text.strip()

    return ""


def _hash_content(content):
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def _element_xml(element):
    return ET.tostring(
        element,
        encoding="unicode"
    )


# ============================================================
# GENERIC AUTOSAR PATH
# ============================================================

def _build_path(current_path, short_name):

    if not short_name:
        return current_path

    return f"{current_path}/{short_name}"


# ============================================================
# COMPONENT PARSING
# ============================================================

def parse_component(element, current_path):

    short_name = _text(element, "SHORT-NAME")

    if not short_name:
        return None

    arxml_path = f"{current_path}"

    raw_xml = _element_xml(element)

    return {
        "arxml_path": arxml_path,
        "short_name": short_name,
        "category": _local_tag(element),
        "content_hash": _hash_content(raw_xml),
        "raw_xml": raw_xml,
        "source_file": "EcuExtract.arxml"
    }


# ============================================================
# PORT PARSING
# ============================================================

def parse_ports(swc_element, swc_path):

    ports = []

    ports_element = swc_element.find(
        _tag("PORTS")
    )

    if ports_element is None:
        return ports

    kind_map = {

        "R-PORT-PROTOTYPE": (
            "R-PORT",
            "REQUIRED-INTERFACE-TREF"
        ),

        "P-PORT-PROTOTYPE": (
            "P-PORT",
            "PROVIDED-INTERFACE-TREF"
        ),

        "PR-PORT-PROTOTYPE": (
            "PR-PORT",
            "PROVIDED-REQUIRED-INTERFACE-TREF"
        )
    }

    for port_element in ports_element:

        port_tag = _local_tag(port_element)

        if port_tag not in kind_map:
            continue

        port_kind, interface_ref_tag = kind_map[port_tag]

        port_name = _text(
            port_element,
            "SHORT-NAME"
        )

        if not port_name:
            continue

        interface_ref_element = port_element.find(
            _tag(interface_ref_tag)
        )

        interface_ref = ""

        if (
            interface_ref_element is not None
            and interface_ref_element.text
        ):
            interface_ref = (
                interface_ref_element.text.strip()
            )

        interface_type = ""

        if interface_ref_element is not None:
            interface_type = interface_ref_element.get(
                "DEST",
                ""
            )

        current_element_ref = (
            f"{swc_path}/{port_name}"
        )

        ports.append({

            "arxml_path": current_element_ref,

            "name": port_name,

            "kind": port_kind,

            "interface_ref": interface_ref,

            "interface_type": interface_type,

            "component_path": swc_path,

        })

    return ports


# ============================================================
# INTERFACE PARSING
# ============================================================

def parse_sender_receiver_interface(element, current_path):

    short_name = _text(
        element,
        "SHORT-NAME"
    )

    if not short_name:
        return None

    interface_path = current_path

    data_elements = []

    for variable in element.iter(
        _tag("VARIABLE-DATA-PROTOTYPE")
    ):

        name = _text(
            variable,
            "SHORT-NAME"
        )

        if not name:
            continue

        data_elements.append({

            "name": name,

            "data_type": _type_ref(variable)

        })

    raw_xml = _element_xml(element)

    return {

        "arxml_path": interface_path,

        "short_name": short_name,

        "interface_type":
            "SENDER-RECEIVER-INTERFACE",

        "content_hash":
            _hash_content(raw_xml),

        "raw_xml": raw_xml,

        "source_file":
            "EcuExtract.arxml",

        "data_elements":
            data_elements
    }


# ============================================================
# CLIENT SERVER INTERFACE
# ============================================================

def parse_client_server_interface(element, current_path):

    short_name = _text(
        element,
        "SHORT-NAME"
    )

    if not short_name:
        return None

    interface_path = current_path

    operations = []

    for operation in element.iter(
        _tag("CLIENT-SERVER-OPERATION")
    ):

        operation_name = _text(
            operation,
            "SHORT-NAME"
        )

        if not operation_name:
            continue

        arguments = []

        for argument in operation.iter(
            _tag("ARGUMENT-DATA-PROTOTYPE")
        ):

            argument_name = _text(
                argument,
                "SHORT-NAME"
            )

            if not argument_name:
                continue

            direction = _text(
                argument,
                "DIRECTION"
            )

            arguments.append({

                "name":
                    argument_name,

                "direction":
                    direction,

                "data_type":
                    _type_ref(argument)

            })

        operations.append({

            "name":
                operation_name,

            "arguments":
                arguments

        })

    raw_xml = _element_xml(element)

    return {

        "arxml_path":
            interface_path,

        "short_name":
            short_name,

        "interface_type":
            "CLIENT-SERVER-INTERFACE",

        "content_hash":
            _hash_content(raw_xml),

        "raw_xml":
            raw_xml,

        "source_file":
            "EcuExtract.arxml",

        "operations":
            operations
    }


# ============================================================
# CONNECTOR PARSING
# ============================================================

def parse_connector(element, composition_path):

    connector_type = _local_tag(element)

    if connector_type not in (
        "ASSEMBLY-SW-CONNECTOR",
        "DELEGATION-SW-CONNECTOR"
    ):
        return None

    provider_port_ref = None
    requester_port_ref = None

    provider = element.find(
        _tag("PROVIDER-IREF")
    )

    if provider is not None:

        target = provider.find(
            _tag("TARGET-P-PORT-REF")
        )

        if target is not None and target.text:

            provider_port_ref = (
                target.text.strip()
            )

    requester = element.find(
        _tag("REQUESTER-IREF")
    )

    if requester is not None:

        target = requester.find(
            _tag("TARGET-R-PORT-REF")
        )

        if target is not None and target.text:

            requester_port_ref = (
                target.text.strip()
            )

    return {

        "composition_path":
            composition_path,

        "provider_port_ref":
            provider_port_ref,

        "requester_port_ref":
            requester_port_ref,

        "type":
            connector_type
    }


# ============================================================
# COMPLETE ARXML PARSER
# ============================================================

def parse(arxml_file):

    tree = ET.parse(arxml_file)

    root = tree.getroot()

    result = {

        "components": [],

        "interfaces": [],

        "ports": [],

        "connectors": []

    }

    def traverse(element, current_path=""):

        short_name = _text(
            element,
            "SHORT-NAME"
        )

        element_path = current_path

        if short_name:

            element_path = _build_path(
                current_path,
                short_name
            )

        element_type = _local_tag(element)

        # ----------------------------------------------------
        # COMPONENT
        # ----------------------------------------------------

        if element_type == \
                "APPLICATION-SW-COMPONENT-TYPE":

            component = parse_component(
                element,
                element_path
            )

            if component:

                result["components"].append(
                    component
                )

                ports = parse_ports(
                    element,
                    element_path
                )

                result["ports"].extend(
                    ports
                )

        # ----------------------------------------------------
        # SENDER RECEIVER INTERFACE
        # ----------------------------------------------------

        elif element_type == \
                "SENDER-RECEIVER-INTERFACE":

            interface = \
                parse_sender_receiver_interface(
                    element,
                    element_path
                )

            if interface:

                result["interfaces"].append(
                    interface
                )

        # ----------------------------------------------------
        # CLIENT SERVER INTERFACE
        # ----------------------------------------------------

        elif element_type == \
                "CLIENT-SERVER-INTERFACE":

            interface = \
                parse_client_server_interface(
                    element,
                    element_path
                )

            if interface:

                result["interfaces"].append(
                    interface
                )

        # ----------------------------------------------------
        # CONNECTOR
        # ----------------------------------------------------

        elif element_type in (
            "ASSEMBLY-SW-CONNECTOR",
            "DELEGATION-SW-CONNECTOR"
        ):

            connector = parse_connector(
                element,
                current_path
            )

            if connector:

                result["connectors"].append(
                    connector
                )

        # ----------------------------------------------------
        # CHILDREN
        # ----------------------------------------------------

        for child in element:

            traverse(
                child,
                element_path
            )

    traverse(root)

    return result