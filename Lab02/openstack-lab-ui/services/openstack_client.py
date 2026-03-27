import base64
import os
import time

import requests
from dotenv import load_dotenv


load_dotenv()


class OpenStackError(Exception):
    pass


class OpenStackClient:
    def __init__(
        self,
        username=None,
        password=None,
        project_name=None,
        user_domain="Default",
        project_domain="Default",
        identity_url=None,
        compute_url=None,
        network_url=None,
        image_url=None,
        loadbalancer_url=None,
        external_network_id=None,
    ):
        self.username = username or os.getenv("OS_USERNAME")
        self.password = password or os.getenv("OS_PASSWORD")
        self.project_name = project_name or os.getenv("OS_PROJECT_NAME")
        self.user_domain = user_domain or os.getenv("OS_USER_DOMAIN", "Default")
        self.project_domain = project_domain or os.getenv("OS_PROJECT_DOMAIN", "Default")
        self.identity_url = identity_url or os.getenv("OS_IDENTITY_URL")
        self.compute_url = (compute_url or os.getenv("OS_COMPUTE_URL", "")).rstrip("/")
        self.network_url = (network_url or os.getenv("OS_NETWORK_URL", "")).rstrip("/")
        self.image_url = (image_url or os.getenv("OS_IMAGE_URL", "")).rstrip("/")
        self.loadbalancer_url = (loadbalancer_url or os.getenv("OS_LOADBALANCER_URL", "")).rstrip("/")
        self.external_network_id = external_network_id or os.getenv("DEFAULT_EXTERNAL_NETWORK_ID")
        self.token = None
        self.project_id = None

    def authenticate(self):
        if not self.identity_url:
            raise OpenStackError("Missing Identity endpoint.")
        body = {
            "auth": {
                "identity": {
                    "methods": ["password"],
                    "password": {
                        "user": {
                            "name": self.username,
                            "domain": {"name": self.user_domain},
                            "password": self.password,
                        }
                    },
                },
                "scope": {
                    "project": {
                        "name": self.project_name,
                        "domain": {"name": self.project_domain},
                    }
                },
            }
        }
        response = requests.post(self.identity_url, json=body, timeout=30)
        self._raise_for_error(response, "Authentication failed")
        self.token = response.headers.get("X-Subject-Token")
        token_body = response.json().get("token", {})
        self.project_id = token_body.get("project", {}).get("id")
        return self.token

    def headers(self):
        if not self.token:
            raise OpenStackError("Call authenticate() first.")
        return {"X-Auth-Token": self.token, "Content-Type": "application/json"}

    def list_flavors(self):
        response = requests.get(f"{self.compute_url}/flavors/detail", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list flavors")
        return response.json().get("flavors", [])

    def list_availability_zones(self):
        response = requests.get(f"{self.compute_url}/os-availability-zone", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list availability zones")
        return response.json().get("availabilityZoneInfo", [])

    def list_images(self):
        response = requests.get(f"{self.image_url}/v2/images", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list images")
        return response.json().get("images", [])

    def list_keypairs(self):
        response = requests.get(f"{self.compute_url}/os-keypairs", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list keypairs")
        return [item.get("keypair", {}) for item in response.json().get("keypairs", [])]

    def create_keypair(self, name, public_key=None):
        payload = {"name": name}
        if public_key:
            payload["public_key"] = public_key
        body = {"keypair": payload}
        response = requests.post(f"{self.compute_url}/os-keypairs", headers=self.headers(), json=body, timeout=30)
        self._raise_for_error(response, "Cannot create keypair")
        return response.json().get("keypair", {})

    def delete_keypair(self, name):
        response = requests.delete(f"{self.compute_url}/os-keypairs/{name}", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot delete keypair")
        return {"deleted_keypair_name": name}

    def list_networks(self):
        response = requests.get(f"{self.network_url}/v2.0/networks", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list networks")
        return response.json().get("networks", [])

    def list_subnets(self):
        response = requests.get(f"{self.network_url}/v2.0/subnets", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list subnets")
        return response.json().get("subnets", [])

    def list_security_groups(self):
        response = requests.get(f"{self.network_url}/v2.0/security-groups", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list security groups")
        return response.json().get("security_groups", [])

    def create_security_group(self, name, description=""):
        body = {"security_group": {"name": name, "description": description}}
        response = requests.post(
            f"{self.network_url}/v2.0/security-groups",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot create security group")
        return response.json()["security_group"]

    def list_routers(self):
        response = requests.get(f"{self.network_url}/v2.0/routers", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list routers")
        return response.json().get("routers", [])

    def delete_router(self, router_id):
        response = requests.delete(f"{self.network_url}/v2.0/routers/{router_id}", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot delete router")
        return {"deleted_router_id": router_id}

    def list_servers(self):
        response = requests.get(f"{self.compute_url}/servers/detail", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list servers")
        return response.json().get("servers", [])

    def list_floating_ips(self):
        response = requests.get(f"{self.network_url}/v2.0/floatingips", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list floating IPs")
        return response.json().get("floatingips", [])

    def list_ports(self, device_id=None):
        params = {}
        if device_id:
            params["device_id"] = device_id
        response = requests.get(f"{self.network_url}/v2.0/ports", headers=self.headers(), params=params, timeout=30)
        self._raise_for_error(response, "Cannot list ports")
        return response.json().get("ports", [])

    def list_load_balancers(self):
        response = requests.get(f"{self.loadbalancer_url}/v2/lbaas/loadbalancers", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list load balancers")
        return response.json().get("loadbalancers", [])

    def list_load_balancer_flavors(self):
        response = requests.get(f"{self.loadbalancer_url}/v2/lbaas/flavors", headers=self.headers(), timeout=30)
        if not response.ok:
            return []
        return response.json().get("flavors", [])

    def list_load_balancer_availability_zones(self):
        response = requests.get(
            f"{self.loadbalancer_url}/v2/lbaas/availabilityzones",
            headers=self.headers(),
            timeout=30,
        )
        if not response.ok:
            return []
        return response.json().get("availability_zones", [])

    def list_listeners(self):
        response = requests.get(f"{self.loadbalancer_url}/v2/lbaas/listeners", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list listeners")
        return response.json().get("listeners", [])

    def list_pools(self):
        response = requests.get(f"{self.loadbalancer_url}/v2/lbaas/pools", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot list pools")
        return response.json().get("pools", [])

    def list_pool_members(self, pool_id):
        response = requests.get(
            f"{self.loadbalancer_url}/v2/lbaas/pools/{pool_id}/members",
            headers=self.headers(),
            timeout=30,
        )
        self._raise_for_error(response, "Cannot list pool members")
        return response.json().get("members", [])

    def create_load_balancer(
        self,
        name,
        vip_subnet_id,
        description=None,
        vip_address=None,
        admin_state_up=True,
        availability_zone=None,
        flavor_id=None,
    ):
        load_balancer = {
            "name": name,
            "vip_subnet_id": vip_subnet_id,
            "admin_state_up": bool(admin_state_up),
        }
        if description:
            load_balancer["description"] = description
        if vip_address:
            load_balancer["vip_address"] = vip_address
        if availability_zone:
            load_balancer["availability_zone"] = availability_zone
        if flavor_id:
            load_balancer["flavor_id"] = flavor_id
        body = {"loadbalancer": load_balancer}
        response = requests.post(
            f"{self.loadbalancer_url}/v2/lbaas/loadbalancers",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot create load balancer")
        return response.json()["loadbalancer"]

    def create_listener(
        self,
        name,
        loadbalancer_id,
        protocol="HTTP",
        protocol_port=80,
        description=None,
        admin_state_up=True,
        connection_limit=None,
        timeout_client_data=None,
        timeout_member_connect=None,
        timeout_member_data=None,
        timeout_tcp_inspect=None,
        allowed_cidrs=None,
        insert_headers=None,
    ):
        listener = {
            "name": name,
            "loadbalancer_id": loadbalancer_id,
            "protocol": protocol,
            "protocol_port": int(protocol_port),
            "admin_state_up": bool(admin_state_up),
        }
        if description:
            listener["description"] = description
        if connection_limit not in (None, ""):
            listener["connection_limit"] = int(connection_limit)
        if timeout_client_data not in (None, ""):
            listener["timeout_client_data"] = int(timeout_client_data)
        if timeout_member_connect not in (None, ""):
            listener["timeout_member_connect"] = int(timeout_member_connect)
        if timeout_member_data not in (None, ""):
            listener["timeout_member_data"] = int(timeout_member_data)
        if timeout_tcp_inspect not in (None, ""):
            listener["timeout_tcp_inspect"] = int(timeout_tcp_inspect)
        if allowed_cidrs:
            listener["allowed_cidrs"] = [item.strip() for item in allowed_cidrs if item.strip()]
        if insert_headers:
            listener["insert_headers"] = insert_headers
        body = {"listener": listener}
        response = requests.post(
            f"{self.loadbalancer_url}/v2/lbaas/listeners",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot create listener")
        return response.json()["listener"]

    def create_pool(
        self,
        name,
        listener_id,
        lb_algorithm="ROUND_ROBIN",
        protocol="HTTP",
        description=None,
        admin_state_up=True,
    ):
        pool = {
            "name": name,
            "listener_id": listener_id,
            "lb_algorithm": lb_algorithm,
            "protocol": protocol,
            "admin_state_up": bool(admin_state_up),
        }
        if description:
            pool["description"] = description
        body = {"pool": pool}
        response = requests.post(
            f"{self.loadbalancer_url}/v2/lbaas/pools",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot create pool")
        return response.json()["pool"]

    def create_pool_member(self, pool_id, address, protocol_port, subnet_id):
        body = {
            "member": {
                "address": address,
                "protocol_port": int(protocol_port),
                "subnet_id": subnet_id,
            }
        }
        response = requests.post(
            f"{self.loadbalancer_url}/v2/lbaas/pools/{pool_id}/members",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot create pool member")
        return response.json()["member"]

    def delete_pool_member(self, pool_id, member_id):
        response = requests.delete(
            f"{self.loadbalancer_url}/v2/lbaas/pools/{pool_id}/members/{member_id}",
            headers=self.headers(),
            timeout=30,
        )
        self._raise_for_error(response, "Cannot delete pool member")
        return {"deleted_member_id": member_id, "pool_id": pool_id}

    def delete_pool(self, pool_id):
        response = requests.delete(
            f"{self.loadbalancer_url}/v2/lbaas/pools/{pool_id}",
            headers=self.headers(),
            timeout=30,
        )
        self._raise_for_error(response, "Cannot delete pool")
        return {"deleted_pool_id": pool_id}

    def find_server_fixed_ip(self, server_id):
        ports = self.list_ports(device_id=server_id)
        for port in ports:
            fixed_ips = port.get("fixed_ips") or []
            if fixed_ips:
                return {
                    "port_id": port["id"],
                    "subnet_id": fixed_ips[0].get("subnet_id"),
                    "ip_address": fixed_ips[0].get("ip_address"),
                }
        raise OpenStackError("Cannot find fixed IP for selected server.")

    def wait_for_server_fixed_ip(self, server_id, retries=12, delay_seconds=5):
        last_error = None
        for _ in range(retries):
            try:
                return self.find_server_fixed_ip(server_id)
            except OpenStackError as exc:
                last_error = exc
                time.sleep(delay_seconds)
        raise OpenStackError(str(last_error) if last_error else "Cannot find fixed IP for selected server.")

    def create_network(self, name):
        body = {"network": {"name": name, "admin_state_up": True}}
        response = requests.post(f"{self.network_url}/v2.0/networks", headers=self.headers(), json=body, timeout=30)
        self._raise_for_error(response, "Cannot create network")
        return response.json()["network"]

    def create_subnet(self, network_id, name, cidr, gateway_ip=None):
        subnet = {
            "network_id": network_id,
            "name": name,
            "ip_version": 4,
            "cidr": cidr,
            "enable_dhcp": True,
        }
        if gateway_ip:
            subnet["gateway_ip"] = gateway_ip
        body = {"subnet": subnet}
        response = requests.post(f"{self.network_url}/v2.0/subnets", headers=self.headers(), json=body, timeout=30)
        self._raise_for_error(response, "Cannot create subnet")
        return response.json()["subnet"]

    def delete_network(self, network_id):
        response = requests.delete(f"{self.network_url}/v2.0/networks/{network_id}", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot delete network")
        return {"deleted_network_id": network_id}

    def delete_subnet(self, subnet_id):
        response = requests.delete(f"{self.network_url}/v2.0/subnets/{subnet_id}", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot delete subnet")
        return {"deleted_subnet_id": subnet_id}

    def create_router(self, name, external_network_id=None):
        gateway_id = external_network_id or self.external_network_id
        if not gateway_id:
            raise OpenStackError("Missing external network ID for router.")
        body = {"router": {"name": name, "external_gateway_info": {"network_id": gateway_id}}}
        response = requests.post(f"{self.network_url}/v2.0/routers", headers=self.headers(), json=body, timeout=30)
        self._raise_for_error(response, "Cannot create router")
        return response.json()["router"]

    def add_router_interface(self, router_id, subnet_id):
        body = {"subnet_id": subnet_id}
        response = requests.put(
            f"{self.network_url}/v2.0/routers/{router_id}/add_router_interface",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot attach subnet to router")
        return response.json()

    def remove_router_interface(self, router_id, subnet_id):
        body = {"subnet_id": subnet_id}
        response = requests.put(
            f"{self.network_url}/v2.0/routers/{router_id}/remove_router_interface",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot detach subnet from router")
        return response.json()

    def create_security_group_rule(self, security_group_id, protocol, port_min, port_max, remote_ip_prefix):
        body = {
            "security_group_rule": {
                "direction": "ingress",
                "ethertype": "IPv4",
                "security_group_id": security_group_id,
                "protocol": protocol,
                "port_range_min": port_min,
                "port_range_max": port_max,
                "remote_ip_prefix": remote_ip_prefix,
            }
        }
        response = requests.post(
            f"{self.network_url}/v2.0/security-group-rules",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot create security group rule")
        return response.json()["security_group_rule"]

    def create_server(
        self,
        name,
        image_id,
        flavor_id,
        network_id,
        key_name,
        security_group_names,
        user_data="",
        availability_zone=None,
        count=1,
        boot_source="image",
        create_new_volume=False,
        volume_size=None,
        delete_volume_on_termination=False,
    ):
        server = {
            "name": name,
            "flavorRef": flavor_id,
            "networks": [{"uuid": network_id}],
            "key_name": key_name,
            "security_groups": [{"name": item} for item in security_group_names],
        }
        if create_new_volume:
            if not volume_size:
                raise OpenStackError("Volume size is required when booting from a new volume.")
            server["block_device_mapping_v2"] = [
                {
                    "boot_index": "0",
                    "uuid": image_id,
                    "source_type": boot_source,
                    "destination_type": "volume",
                    "volume_size": int(volume_size),
                    "delete_on_termination": bool(delete_volume_on_termination),
                }
            ]
        else:
            server["imageRef"] = image_id
        if availability_zone:
            server["availability_zone"] = availability_zone
        if user_data:
            server["user_data"] = base64.b64encode(user_data.encode("utf-8")).decode("ascii")
        body = {"server": server}
        response = requests.post(f"{self.compute_url}/servers", headers=self.headers(), json=body, timeout=30)
        self._raise_for_error(response, "Cannot create server")
        return response.json()["server"]

    def create_floating_ip(self, floating_network_id):
        body = {"floatingip": {"floating_network_id": floating_network_id}}
        response = requests.post(f"{self.network_url}/v2.0/floatingips", headers=self.headers(), json=body, timeout=30)
        self._raise_for_error(response, "Cannot allocate floating IP")
        return response.json()["floatingip"]

    def attach_floating_ip(self, floating_ip_id, port_id):
        body = {"floatingip": {"port_id": port_id}}
        response = requests.put(
            f"{self.network_url}/v2.0/floatingips/{floating_ip_id}",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot attach floating IP")
        return response.json()["floatingip"]

    def detach_floating_ip(self, floating_ip_id):
        body = {"floatingip": {"port_id": None}}
        response = requests.put(
            f"{self.network_url}/v2.0/floatingips/{floating_ip_id}",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot detach floating IP")
        return response.json()["floatingip"]

    def delete_floating_ip(self, floating_ip_id):
        response = requests.delete(
            f"{self.network_url}/v2.0/floatingips/{floating_ip_id}",
            headers=self.headers(),
            timeout=30,
        )
        self._raise_for_error(response, "Cannot delete floating IP")
        return {"deleted_floating_ip_id": floating_ip_id}

    def start_server(self, server_id):
        body = {"os-start": None}
        response = requests.post(
            f"{self.compute_url}/servers/{server_id}/action",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot start server")
        return {"started_server_id": server_id}

    def stop_server(self, server_id):
        body = {"os-stop": None}
        response = requests.post(
            f"{self.compute_url}/servers/{server_id}/action",
            headers=self.headers(),
            json=body,
            timeout=30,
        )
        self._raise_for_error(response, "Cannot stop server")
        return {"stopped_server_id": server_id}

    def delete_server(self, server_id):
        response = requests.delete(f"{self.compute_url}/servers/{server_id}", headers=self.headers(), timeout=30)
        self._raise_for_error(response, "Cannot delete server")
        return {"deleted_server_id": server_id}

    @staticmethod
    def _raise_for_error(response, message):
        if response.ok:
            return
        details = ""
        try:
            details = response.json()
        except ValueError:
            details = response.text
        raise OpenStackError(f"{message}: {details}")
