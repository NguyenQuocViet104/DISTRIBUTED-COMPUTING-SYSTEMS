import os

from flask import Flask, jsonify, render_template, request

from services.openstack_client import OpenStackClient, OpenStackError


app = Flask(__name__)


def build_client_from_request(payload):
    return OpenStackClient(
        username=payload.get("username"),
        password=payload.get("password"),
        project_name=payload.get("project_name"),
        user_domain=payload.get("user_domain", "Default"),
        project_domain=payload.get("project_domain", "Default"),
        identity_url=payload.get("identity_url"),
        compute_url=payload.get("compute_url"),
        network_url=payload.get("network_url"),
        image_url=payload.get("image_url"),
        loadbalancer_url=payload.get("loadbalancer_url"),
        external_network_id=payload.get("external_network_id"),
    )


@app.route("/")
def index():
    defaults = {
        "username": os.getenv("OS_USERNAME", ""),
        "password": os.getenv("OS_PASSWORD", ""),
        "project_name": os.getenv("OS_PROJECT_NAME", ""),
        "identity_url": os.getenv("OS_IDENTITY_URL", "https://cloud-identity.uitiot.vn/v3/auth/tokens"),
        "compute_url": os.getenv("OS_COMPUTE_URL", "https://cloud-compute.uitiot.vn/v2.1"),
        "network_url": os.getenv("OS_NETWORK_URL", "https://cloud-network.uitiot.vn"),
        "image_url": os.getenv("OS_IMAGE_URL", "https://cloud-image.uitiot.vn"),
        "loadbalancer_url": os.getenv("OS_LOADBALANCER_URL", "https://cloud-loadbalancer.uitiot.vn"),
    }
    return render_template("index.html", defaults=defaults)


@app.post("/api/auth")
def auth():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        token = client.authenticate()
        return jsonify({"ok": True, "token_preview": token[:16] + "...", "project_id": client.project_id})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/overview")
def overview():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify(
            {
                "ok": True,
                "flavors": client.list_flavors(),
                "availability_zones": client.list_availability_zones(),
                "images": client.list_images(),
                "keypairs": client.list_keypairs(),
                "networks": client.list_networks(),
                "subnets": client.list_subnets(),
                "routers": client.list_routers(),
                "servers": client.list_servers(),
                "floating_ips": client.list_floating_ips(),
                "load_balancers": client.list_load_balancers(),
                "load_balancer_flavors": client.list_load_balancer_flavors(),
                "load_balancer_availability_zones": client.list_load_balancer_availability_zones(),
                "listeners": client.list_listeners(),
                "pools": client.list_pools(),
            }
        )
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/networks")
def list_networks():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "networks": client.list_networks()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/subnets")
def list_subnets():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "subnets": client.list_subnets()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/routers")
def list_routers():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "routers": client.list_routers()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/servers")
def list_servers():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "servers": client.list_servers()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/availability-zones")
def list_availability_zones():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "availability_zones": client.list_availability_zones()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/keypairs")
def list_keypairs():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "keypairs": client.list_keypairs()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/keypair")
def create_keypair():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        keypair = client.create_keypair(payload["name"], payload.get("public_key") or None)
        return jsonify({"ok": True, "keypair": keypair})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/keypair/delete")
def delete_keypair():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_keypair(payload["name"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/security-groups")
def list_security_groups():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify({"ok": True, "security_groups": client.list_security_groups()})
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/security-group")
def create_security_group():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        security_group = client.create_security_group(
            payload["name"],
            payload.get("description", ""),
        )
        return jsonify({"ok": True, "security_group": security_group})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/network-stack")
def create_network_stack():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        network = client.create_network(payload["network_name"])
        subnet = client.create_subnet(
            network_id=network["id"],
            name=payload["subnet_name"],
            cidr=payload["cidr"],
            gateway_ip=payload.get("gateway_ip") or None,
        )
        router = client.create_router(payload["router_name"], payload.get("external_network_id"))
        client.add_router_interface(router["id"], subnet["id"])
        return jsonify({"ok": True, "network": network, "subnet": subnet, "router": router})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/network")
def create_network():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        network = client.create_network(payload["network_name"])
        return jsonify({"ok": True, "network": network})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/subnet")
def create_subnet():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        subnet = client.create_subnet(
            network_id=payload["network_id"],
            name=payload["subnet_name"],
            cidr=payload["cidr"],
            gateway_ip=payload.get("gateway_ip") or None,
        )
        return jsonify({"ok": True, "subnet": subnet})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/network/delete")
def delete_network():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_network(payload["network_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/subnet/delete")
def delete_subnet():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_subnet(payload["subnet_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/router")
def create_router():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        router = client.create_router(payload["router_name"], payload["external_network_id"])
        return jsonify({"ok": True, "router": router})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/router/delete")
def delete_router():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_router(payload["router_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/router/interface")
def add_router_interface():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.add_router_interface(payload["router_id"], payload["subnet_id"])
        return jsonify({"ok": True, "router_interface": result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/router/interface/delete")
def remove_router_interface():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.remove_router_interface(payload["router_id"], payload["subnet_id"])
        return jsonify({"ok": True, "router_interface": result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/security-group-rule")
def create_security_group_rule():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        rule = client.create_security_group_rule(
            security_group_id=payload["security_group_id"],
            protocol=payload["protocol"],
            port_min=payload["port_min"],
            port_max=payload["port_max"],
            remote_ip_prefix=payload.get("remote_ip_prefix", "0.0.0.0/0"),
        )
        return jsonify({"ok": True, "rule": rule})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/server")
def create_server():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        server = client.create_server(
            name=payload["server_name"],
            image_id=payload["image_id"],
            flavor_id=payload["flavor_id"],
            network_id=payload["network_id"],
            key_name=payload["key_name"],
            security_group_names=payload.get("security_groups", ["default"]),
            user_data=payload.get("user_data", ""),
            availability_zone=payload.get("availability_zone") or None,
            count=int(payload.get("count", 1)),
            boot_source=payload.get("boot_source", "image"),
            create_new_volume=str(payload.get("create_new_volume", "false")).lower() == "true",
            volume_size=payload.get("volume_size") or None,
            delete_volume_on_termination=str(payload.get("delete_volume_on_termination", "false")).lower()
            == "true",
        )
        return jsonify({"ok": True, "server": server})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/floating-ip")
def attach_floating_ip():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        floating_ip = client.create_floating_ip(payload["external_network_id"])
        updated = client.attach_floating_ip(
            floating_ip_id=floating_ip["id"],
            port_id=payload["port_id"],
        )
        return jsonify({"ok": True, "floating_ip": updated})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/floating-ip/detach")
def detach_floating_ip():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        floating_ip = client.detach_floating_ip(payload["floating_ip_id"])
        return jsonify({"ok": True, "floating_ip": floating_ip})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/floating-ip/delete")
def delete_floating_ip():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_floating_ip(payload["floating_ip_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/server-ports")
def server_ports():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        ports = client.list_ports(device_id=payload["server_id"])
        return jsonify({"ok": True, "ports": ports})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

@app.post("/api/server/start")
def start_server():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.start_server(payload["server_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/server/stop")
def stop_server():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.stop_server(payload["server_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/server/delete")
def delete_server():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_server(payload["server_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancers")
def list_load_balancers():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        return jsonify(
            {
                "ok": True,
                "load_balancers": client.list_load_balancers(),
                "load_balancer_flavors": client.list_load_balancer_flavors(),
                "load_balancer_availability_zones": client.list_load_balancer_availability_zones(),
                "listeners": client.list_listeners(),
                "pools": client.list_pools(),
            }
        )
    except OpenStackError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer")
def create_load_balancer():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        load_balancer = client.create_load_balancer(
            name=payload["name"],
            vip_subnet_id=payload["vip_subnet_id"],
            description=payload.get("description") or None,
            vip_address=payload.get("vip_address") or None,
            admin_state_up=str(payload.get("admin_state_up", "true")).lower() == "true",
            availability_zone=payload.get("availability_zone") or None,
            flavor_id=payload.get("flavor_id") or None,
        )
        return jsonify({"ok": True, "load_balancer": load_balancer})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/listener")
def create_listener():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        listener = client.create_listener(
            name=payload["name"],
            loadbalancer_id=payload["loadbalancer_id"],
            protocol=payload.get("protocol", "HTTP"),
            protocol_port=int(payload.get("protocol_port", 80)),
            description=payload.get("description") or None,
            admin_state_up=str(payload.get("admin_state_up", "true")).lower() == "true",
            connection_limit=payload.get("connection_limit"),
            timeout_client_data=payload.get("timeout_client_data"),
            timeout_member_connect=payload.get("timeout_member_connect"),
            timeout_member_data=payload.get("timeout_member_data"),
            timeout_tcp_inspect=payload.get("timeout_tcp_inspect"),
            allowed_cidrs=[
                item.strip()
                for item in str(payload.get("allowed_cidrs", "")).splitlines()
                if item.strip()
            ],
            insert_headers={
                key: "true"
                for key, payload_key in {
                    "X-Forwarded-For": "insert_header_x_forwarded_for",
                    "X-Forwarded-Port": "insert_header_x_forwarded_port",
                    "X-Forwarded-Proto": "insert_header_x_forwarded_proto",
                }.items()
                if str(payload.get(payload_key, "false")).lower() == "true"
            }
            or None,
        )
        return jsonify({"ok": True, "listener": listener})
    except (OpenStackError, KeyError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/pool")
def create_pool():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        pool = client.create_pool(
            name=payload["name"],
            listener_id=payload["listener_id"],
            lb_algorithm=payload.get("lb_algorithm", "ROUND_ROBIN"),
            protocol=payload.get("protocol", "HTTP"),
            description=payload.get("description") or None,
            admin_state_up=str(payload.get("admin_state_up", "true")).lower() == "true",
        )
        return jsonify({"ok": True, "pool": pool})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/pool/delete")
def delete_pool():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_pool(payload["pool_id"])
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/members")
def list_pool_members():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        members = client.list_pool_members(payload["pool_id"])
        return jsonify({"ok": True, "members": members})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/member")
def create_pool_member():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        member = client.create_pool_member(
            pool_id=payload["pool_id"],
            address=payload["address"],
            protocol_port=int(payload.get("protocol_port", 80)),
            subnet_id=payload["subnet_id"],
        )
        return jsonify({"ok": True, "member": member})
    except (OpenStackError, KeyError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/member/delete")
def delete_pool_member():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        result = client.delete_pool_member(
            pool_id=payload["pool_id"],
            member_id=payload["member_id"],
        )
        return jsonify({"ok": True, **result})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/member/from-server")
def add_server_to_pool():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        fixed = client.find_server_fixed_ip(payload["server_id"])
        member = client.create_pool_member(
            pool_id=payload["pool_id"],
            address=fixed["ip_address"],
            protocol_port=int(payload.get("protocol_port", 80)),
            subnet_id=fixed["subnet_id"],
        )
        return jsonify({"ok": True, "member": member, "fixed_ip": fixed})
    except (OpenStackError, KeyError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/scale-up")
def scale_up():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        server = client.create_server(
            name=payload["server_name"],
            image_id=payload["image_id"],
            flavor_id=payload["flavor_id"],
            network_id=payload["network_id"],
            key_name=payload["key_name"],
            security_group_names=payload.get("security_groups", ["default"]),
            user_data=payload.get("user_data", ""),
            availability_zone=payload.get("availability_zone") or None,
            count=1,
            boot_source=payload.get("boot_source", "image"),
            create_new_volume=str(payload.get("create_new_volume", "false")).lower() == "true",
            volume_size=payload.get("volume_size") or None,
            delete_volume_on_termination=str(payload.get("delete_volume_on_termination", "false")).lower()
            == "true",
        )
        fixed = client.wait_for_server_fixed_ip(server["id"])
        member = client.create_pool_member(
            pool_id=payload["pool_id"],
            address=fixed["ip_address"],
            protocol_port=int(payload.get("protocol_port", 80)),
            subnet_id=fixed["subnet_id"],
        )
        return jsonify({"ok": True, "server": server, "member": member, "fixed_ip": fixed})
    except (OpenStackError, KeyError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/load-balancer/scale-down")
def scale_down():
    payload = request.get_json(force=True)
    try:
        client = build_client_from_request(payload)
        client.authenticate()
        member_result = client.delete_pool_member(
            pool_id=payload["pool_id"],
            member_id=payload["member_id"],
        )
        deleted_server = None
        if payload.get("server_id"):
            deleted_server = client.delete_server(payload["server_id"])
        return jsonify({"ok": True, **member_result, "deleted_server": deleted_server})
    except (OpenStackError, KeyError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

if __name__ == "__main__":
    app.run(debug=True)
