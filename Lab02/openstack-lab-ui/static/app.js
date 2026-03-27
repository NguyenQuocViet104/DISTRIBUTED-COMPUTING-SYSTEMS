const state = {
  connection: {},
  floatingIps: [],
  loadBalancers: [],
  listeners: [],
  pools: [],
  membersByPool: {},
};

const authForm = document.getElementById("auth-form");
const keypairForm = document.getElementById("keypair-form");
const networkForm = document.getElementById("network-form");
const subnetForm = document.getElementById("subnet-form");
const deleteNetworkForm = document.getElementById("delete-network-form");
const deleteSubnetForm = document.getElementById("delete-subnet-form");
const routerForm = document.getElementById("router-form");
const routerInterfaceForm = document.getElementById("router-interface-form");
const deleteRouterForm = document.getElementById("delete-router-form");
const deleteRouterInterfaceForm = document.getElementById("delete-router-interface-form");
const securityGroupForm = document.getElementById("security-group-form");
const securityRuleForm = document.getElementById("security-rule-form");
const serverForm = document.getElementById("server-form");
const fipForm = document.getElementById("fip-form");
const loadBalancerForm = document.getElementById("load-balancer-form");
const listenerForm = document.getElementById("listener-form");
const poolForm = document.getElementById("pool-form");
const deletePoolForm = document.getElementById("delete-pool-form");
const memberForm = document.getElementById("member-form");
const memberDeleteForm = document.getElementById("member-delete-form");
const scaleUpForm = document.getElementById("scale-up-form");
const scaleDownForm = document.getElementById("scale-down-form");
const overviewButton = document.getElementById("overview-button");
const deletePoolButton = document.getElementById("delete-pool-button");
const portsButton = document.getElementById("ports-button");
const downloadKeypairButton = document.getElementById("download-keypair-button");
const deleteKeypairButton = document.getElementById("delete-keypair-button");
const detachFloatingIpButton = document.getElementById("detach-floating-ip-button");
const deleteFloatingIpButton = document.getElementById("delete-floating-ip-button");
const overviewOutput = document.getElementById("overview-output");
const keypairOutput = document.getElementById("keypair-output");
const networkOutput = document.getElementById("network-output");
const routerOutput = document.getElementById("router-output");
const securityGroupOutput = document.getElementById("security-group-output");
const serverOutput = document.getElementById("server-output");
const fipOutput = document.getElementById("fip-output");
const loadBalancerOutput = document.getElementById("load-balancer-output");
const logOutput = document.getElementById("log-output");
const authStatus = document.getElementById("auth-status");
const listedKeypairSelect = document.getElementById("listed-keypair-select");
const listedNetworkSelect = document.getElementById("listed-network-select");
const listedSubnetSelect = document.getElementById("listed-subnet-select");
const listedRouterSelect = document.getElementById("listed-router-select");
const listedServerSelect = document.getElementById("listed-server-select");
const listedFloatingIpSelect = document.getElementById("listed-floating-ip-select");
const listedLoadBalancerSelect = document.getElementById("listed-load-balancer-select");
const listedPoolSelect = document.getElementById("listed-pool-select");
const listedMemberSelect = document.getElementById("listed-member-select");
const fipServerSelect = document.getElementById("fip-server-select");
const fipExternalNetworkSelect = document.getElementById("fip-external-network-select");
const serverAvailabilityZoneSelect = document.getElementById("server-availability-zone-select");
const listedSecurityGroupSelect = document.getElementById("listed-security-group-select");
const routerCreateExternalNetworkSelect = document.getElementById("router-create-external-network-select");
const serverBootSourceSelect = document.getElementById("server-boot-source-select");
const serverCreateVolumeSelect = document.getElementById("server-create-volume-select");
const serverVolumeSizeInput = document.getElementById("server-volume-size-input");
const serverDeleteVolumeSelect = document.getElementById("server-delete-volume-select");
const routerInterfaceRouterSelect = document.getElementById("router-interface-router-select");
const routerInterfaceSubnetSelect = document.getElementById("router-interface-subnet-select");
const deleteRouterInterfaceRouterSelect = document.getElementById("delete-router-interface-router-select");
const deleteRouterInterfaceSubnetSelect = document.getElementById("delete-router-interface-subnet-select");
const serverImageSelect = document.getElementById("server-image-select");
const serverFlavorSelect = document.getElementById("server-flavor-select");
const serverNetworkSelect = document.getElementById("server-network-select");
const serverKeypairSelect = document.getElementById("server-keypair-select");
const serverSecurityGroupSelect = document.getElementById("server-security-group-select");
const ruleSecurityGroupSelect = document.getElementById("rule-security-group-select");
const rulePresetSelect = document.getElementById("rule-preset-select");
const subnetNetworkSelect = document.getElementById("subnet-network-select");
const deleteNetworkSelect = document.getElementById("delete-network-select");
const deleteSubnetSelect = document.getElementById("delete-subnet-select");
const deleteRouterSelect = document.getElementById("delete-router-select");
const loadBalancerSubnetSelect = document.getElementById("load-balancer-subnet-select");
const listenerLoadBalancerSelect = document.getElementById("listener-load-balancer-select");
const poolListenerSelect = document.getElementById("pool-listener-select");
const memberPoolSelect = document.getElementById("member-pool-select");
const memberServerSelect = document.getElementById("member-server-select");
const memberDeletePoolSelect = document.getElementById("member-delete-pool-select");
const memberDeleteServerSelect = document.getElementById("member-delete-server-select");
const scaleUpPoolSelect = document.getElementById("scale-up-pool-select");
const scaleUpImageSelect = document.getElementById("scale-up-image-select");
const scaleUpFlavorSelect = document.getElementById("scale-up-flavor-select");
const scaleUpNetworkSelect = document.getElementById("scale-up-network-select");
const scaleUpKeypairSelect = document.getElementById("scale-up-keypair-select");
const scaleUpSecurityGroupSelect = document.getElementById("scale-up-security-group-select");
const scaleUpAvailabilityZoneSelect = document.getElementById("scale-up-availability-zone-select");
const scaleDownPoolSelect = document.getElementById("scale-down-pool-select");
const scaleDownMemberSelect = document.getElementById("scale-down-member-select");
const scaleDownServerSelect = document.getElementById("scale-down-server-select");
const deletePoolSelect = document.getElementById("delete-pool-select");

let latestCreatedKeypair = null;

function formToObject(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function appendLog(title, payload) {
  const block = `[${new Date().toLocaleTimeString()}] ${title}\n${JSON.stringify(payload, null, 2)}\n\n`;
  logOutput.textContent = block + logOutput.textContent;
}

function buildPayload(extra = {}) {
  return { ...state.connection, ...extra };
}

function setOptions(select, items, labelBuilder, valueBuilder) {
  const defaultLabel = select.options.length > 0 ? select.options[0].textContent : "Select";
  select.innerHTML = "";
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = defaultLabel;
  select.appendChild(placeholder);
  for (const item of items) {
    const option = document.createElement("option");
    option.value = valueBuilder(item);
    option.textContent = labelBuilder(item);
    select.appendChild(option);
  }
}

function setSelectPlaceholder(select, text) {
  select.innerHTML = "";
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = text;
  select.appendChild(placeholder);
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return response.json();
}

async function authenticateAndBootstrap() {
  state.connection = formToObject(authForm);
  if (!state.connection.username || !state.connection.password || !state.connection.project_name) {
    authStatus.textContent = "Nhap username, password, project name de bat dau.";
    return false;
  }
  authStatus.textContent = "Dang authenticate va load du lieu...";
  const result = await postJson("/api/auth", state.connection);
  authStatus.textContent = result.ok ? `Connected. ${result.token_preview}` : result.error;
  appendLog("Authenticate", result);
  if (!result.ok) {
    return false;
  }
  await loadOverviewData();
  await loadKeypairsOnly();
  await loadRoutersOnly();
  await loadSecurityGroupsOnly();
  await loadServersOnly();
  await loadFloatingIpsOnly();
  await loadLoadBalancersOnly();
  return true;
}

async function loadOverviewData() {
  const result = await postJson("/api/overview", buildPayload());
  appendLog("Overview", { ok: result.ok, error: result.error || null });
  overviewOutput.textContent = JSON.stringify(result, null, 2);
  state.floatingIps = result.floating_ips || [];
  state.loadBalancers = result.load_balancers || [];
  state.listeners = result.listeners || [];
  state.pools = result.pools || [];
  networkOutput.textContent = JSON.stringify(
    {
      ok: result.ok,
      networks: result.networks || [],
      subnets: result.subnets || [],
    },
    null,
    2
  );
  if (!result.ok) {
    return result;
  }
  setOptions(
    serverImageSelect,
    result.images || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleUpImageSelect,
    result.images || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    serverFlavorSelect,
    result.flavors || [],
    (item) => `${item.name} | ${item.vcpus} vCPU | ${item.ram} MB | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleUpFlavorSelect,
    result.flavors || [],
    (item) => `${item.name} | ${item.vcpus} vCPU | ${item.ram} MB | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    serverAvailabilityZoneSelect,
    (result.availability_zones || []).filter((item) => item.zoneState?.available),
    (item) => item.zoneName,
    (item) => item.zoneName
  );
  setOptions(
    scaleUpAvailabilityZoneSelect,
    (result.availability_zones || []).filter((item) => item.zoneState?.available),
    (item) => item.zoneName,
    (item) => item.zoneName
  );
  setOptions(
    serverKeypairSelect,
    result.keypairs || [],
    (item) => item.name,
    (item) => item.name
  );
  setOptions(
    scaleUpKeypairSelect,
    result.keypairs || [],
    (item) => item.name,
    (item) => item.name
  );
  setOptions(
    listedNetworkSelect,
    result.networks || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    serverNetworkSelect,
    (result.networks || []).filter((item) => !item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleUpNetworkSelect,
    (result.networks || []).filter((item) => !item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    listedSubnetSelect,
    result.subnets || [],
    (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    loadBalancerSubnetSelect,
    result.subnets || [],
    (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    routerInterfaceSubnetSelect,
    result.subnets || [],
    (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    deleteRouterInterfaceSubnetSelect,
    result.subnets || [],
    (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    routerCreateExternalNetworkSelect,
    (result.networks || []).filter((item) => item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    fipExternalNetworkSelect,
    (result.networks || []).filter((item) => item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    subnetNetworkSelect,
    (result.networks || []).filter((item) => !item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    deleteNetworkSelect,
    (result.networks || []).filter((item) => !item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    deleteSubnetSelect,
    result.subnets || [],
    (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    listedLoadBalancerSelect,
    result.load_balancers || [],
    (item) => `${item.name || "(no name)"} | ${item.provisioning_status || "UNKNOWN"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    listenerLoadBalancerSelect,
    result.load_balancers || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    poolListenerSelect,
    result.listeners || [],
    (item) => `${item.name || "(no name)"} | ${item.protocol || "PROTO"}:${item.protocol_port} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    listedPoolSelect,
    result.pools || [],
    (item) => `${item.name || "(no name)"} | ${item.lb_algorithm || "ALG"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    deletePoolSelect,
    result.pools || [],
    (item) => `${item.name || "(no name)"} | ${item.lb_algorithm || "ALG"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    memberPoolSelect,
    result.pools || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    memberDeletePoolSelect,
    result.pools || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleUpPoolSelect,
    result.pools || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleDownPoolSelect,
    result.pools || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  return result;
}

async function loadKeypairsOnly() {
  const result = await postJson("/api/keypairs", buildPayload());
  appendLog("List keypairs", { ok: result.ok, error: result.error || null });
  if (result.ok) {
    keypairOutput.textContent = JSON.stringify(result, null, 2);
    setOptions(
      listedKeypairSelect,
      result.keypairs || [],
      (item) => `${item.name || "(no name)"}`,
      (item) => item.name
    );
    setOptions(
      serverKeypairSelect,
      result.keypairs || [],
      (item) => item.name,
      (item) => item.name
    );
    setOptions(
      scaleUpKeypairSelect,
      result.keypairs || [],
      (item) => item.name,
      (item) => item.name
    );
  } else {
    keypairOutput.textContent = JSON.stringify(result, null, 2);
  }
  return result;
}

async function loadNetworksOnly() {
  const result = await postJson("/api/networks", buildPayload());
  appendLog("List networks", { ok: result.ok, error: result.error || null });
  networkOutput.textContent = JSON.stringify(result, null, 2);
  if (!result.ok) {
    authStatus.textContent = result.error || "List networks failed.";
    return result;
  }
  authStatus.textContent = `Listed ${result.networks.length} networks.`;
  setOptions(
    listedNetworkSelect,
    result.networks || [],
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    subnetNetworkSelect,
    (result.networks || []).filter((item) => !item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    deleteNetworkSelect,
    (result.networks || []).filter((item) => !item["router:external"]),
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  return result;
}

async function loadSubnetsOnly() {
  const result = await postJson("/api/subnets", buildPayload());
  appendLog("List subnets", { ok: result.ok, error: result.error || null });
  if (result.ok) {
    authStatus.textContent = `Listed ${result.subnets.length} subnets.`;
    networkOutput.textContent = JSON.stringify(result, null, 2);
    setOptions(
      listedSubnetSelect,
      result.subnets || [],
      (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      deleteSubnetSelect,
      result.subnets || [],
      (item) => `${item.name || "(no name)"} | ${item.cidr} | ${item.id}`,
      (item) => item.id
    );
  } else {
    authStatus.textContent = result.error || "List subnets failed.";
    networkOutput.textContent = JSON.stringify(result, null, 2);
  }
  return result;
}

async function loadRoutersOnly() {
  const result = await postJson("/api/routers", buildPayload());
  appendLog("List routers", { ok: result.ok, error: result.error || null });
  if (result.ok) {
    authStatus.textContent = `Listed ${result.routers.length} routers.`;
    routerOutput.textContent = JSON.stringify(result, null, 2);
    setOptions(
      listedRouterSelect,
      result.routers || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      routerInterfaceRouterSelect,
      result.routers || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      deleteRouterInterfaceRouterSelect,
      result.routers || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      deleteRouterSelect,
      result.routers || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.id
    );
  } else {
    authStatus.textContent = result.error || "List routers failed.";
    routerOutput.textContent = JSON.stringify(result, null, 2);
  }
  return result;
}

async function loadServersOnly() {
  const result = await postJson("/api/servers", buildPayload());
  appendLog("List servers", { ok: result.ok, error: result.error || null });
  if (result.ok) {
    serverOutput.textContent = JSON.stringify(result, null, 2);
    setOptions(
      listedServerSelect,
      result.servers || [],
      (item) => `${item.name || "(no name)"} | ${item.status || "UNKNOWN"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      fipServerSelect,
      result.servers || [],
      (item) => `${item.name || "(no name)"} | ${item.status || "UNKNOWN"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      memberServerSelect,
      result.servers || [],
      (item) => `${item.name || "(no name)"} | ${item.status || "UNKNOWN"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      memberDeleteServerSelect,
      result.servers || [],
      (item) => `${item.name || "(no name)"} | ${item.status || "UNKNOWN"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      scaleDownServerSelect,
      result.servers || [],
      (item) => `${item.name || "(no name)"} | ${item.status || "UNKNOWN"} | ${item.id}`,
      (item) => item.id
    );
    await filterFloatingIpsForSelectedInstance();
  } else {
    serverOutput.textContent = JSON.stringify(result, null, 2);
  }
  return result;
}

async function loadFloatingIpsOnly() {
  const result = await postJson("/api/overview", buildPayload());
  if (result.ok) {
    state.floatingIps = result.floating_ips || [];
    await filterFloatingIpsForSelectedInstance();
  }
  return result;
}

async function loadLoadBalancersOnly() {
  const result = await postJson("/api/load-balancers", buildPayload());
  appendLog("List load balancers", { ok: result.ok, error: result.error || null });
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (!result.ok) {
    return result;
  }
  state.loadBalancers = result.load_balancers || [];
  state.listeners = result.listeners || [];
  state.pools = result.pools || [];
  setOptions(
    listedLoadBalancerSelect,
    state.loadBalancers,
    (item) => `${item.name || "(no name)"} | ${item.provisioning_status || "UNKNOWN"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    listenerLoadBalancerSelect,
    state.loadBalancers,
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    poolListenerSelect,
    state.listeners,
    (item) => `${item.name || "(no name)"} | ${item.protocol || "PROTO"}:${item.protocol_port} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    listedPoolSelect,
    state.pools,
    (item) => `${item.name || "(no name)"} | ${item.lb_algorithm || "ALG"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    deletePoolSelect,
    state.pools,
    (item) => `${item.name || "(no name)"} | ${item.lb_algorithm || "ALG"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    memberPoolSelect,
    state.pools,
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    memberDeletePoolSelect,
    state.pools,
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleUpPoolSelect,
    state.pools,
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  setOptions(
    scaleDownPoolSelect,
    state.pools,
    (item) => `${item.name || "(no name)"} | ${item.id}`,
    (item) => item.id
  );
  return result;
}

async function loadPoolMembers(poolId, targetSelect = listedMemberSelect) {
  if (!poolId) {
    setSelectPlaceholder(targetSelect, "Chon pool");
    return [];
  }
  const result = await postJson("/api/load-balancer/members", buildPayload({ pool_id: poolId }));
  appendLog("List pool members", { ok: result.ok, error: result.error || null, pool_id: poolId });
  if (!result.ok) {
    loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
    return [];
  }
  state.membersByPool[poolId] = result.members || [];
  setOptions(
    targetSelect,
    result.members || [],
    (item) => `${item.address || "(no ip)"} | ${item.protocol_port || 80} | ${item.id}`,
    (item) => item.id
  );
  return result.members || [];
}

async function filterFloatingIpsForSelectedInstance() {
  const serverId = fipServerSelect.value;
  if (!serverId) {
    setSelectPlaceholder(listedFloatingIpSelect, "Chon instance de loc floating IP");
    return;
  }

  const portResult = await postJson("/api/server-ports", buildPayload({ server_id: serverId }));
  if (!portResult.ok) {
    fipOutput.textContent = JSON.stringify(portResult, null, 2);
    return;
  }

  const portIds = new Set((portResult.ports || []).map((item) => item.id));
  const filtered = (state.floatingIps || []).filter((item) => item.port_id && portIds.has(item.port_id));
  if (filtered.length === 0) {
    setSelectPlaceholder(listedFloatingIpSelect, "Instance nay chua co floating IP");
    return;
  }
  setOptions(
    listedFloatingIpSelect,
    filtered,
    (item) => `${item.floating_ip_address || "(no address)"} | ${item.id}`,
    (item) => item.id
  );
}

async function loadSecurityGroupsOnly() {
  const result = await postJson("/api/security-groups", buildPayload());
  appendLog("List security groups", { ok: result.ok, error: result.error || null });
  if (result.ok) {
    securityGroupOutput.textContent = JSON.stringify(result, null, 2);
    setOptions(
      listedSecurityGroupSelect,
      result.security_groups || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.id
    );
    setOptions(
      serverSecurityGroupSelect,
      result.security_groups || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.name
    );
    setOptions(
      scaleUpSecurityGroupSelect,
      result.security_groups || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.name
    );
    setOptions(
      ruleSecurityGroupSelect,
      result.security_groups || [],
      (item) => `${item.name || "(no name)"} | ${item.id}`,
      (item) => item.id
    );
  } else {
    securityGroupOutput.textContent = JSON.stringify(result, null, 2);
  }
  return result;
}

function buildRulePayload(values) {
  const preset = values.rule_preset;
  if (preset === "ssh") {
    return {
      security_group_id: values.security_group_id,
      protocol: "tcp",
      port_min: 22,
      port_max: 22,
      remote_ip_prefix: "0.0.0.0/0",
    };
  }
  if (preset === "http") {
    return {
      security_group_id: values.security_group_id,
      protocol: "tcp",
      port_min: 80,
      port_max: 80,
      remote_ip_prefix: "0.0.0.0/0",
    };
  }
  return {
    security_group_id: values.security_group_id,
    protocol: "icmp",
    port_min: null,
    port_max: null,
    remote_ip_prefix: "0.0.0.0/0",
  };
}

function syncVolumeFields() {
  const shouldCreateVolume = serverCreateVolumeSelect.value === "true";
  serverVolumeSizeInput.disabled = !shouldCreateVolume;
  serverDeleteVolumeSelect.disabled = !shouldCreateVolume;
  serverVolumeSizeInput.required = shouldCreateVolume;
}

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  await authenticateAndBootstrap();
});

keypairForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/keypair", buildPayload(formToObject(keypairForm)));
  appendLog("Create keypair", result);
  if (result.ok) {
    latestCreatedKeypair = result.keypair || null;
    keypairOutput.textContent = JSON.stringify(result, null, 2);
    await loadKeypairsOnly();
  }
});

downloadKeypairButton.addEventListener("click", async () => {
  const selectedName = listedKeypairSelect.value || latestCreatedKeypair?.name;
  const privateKey = latestCreatedKeypair?.private_key;
  if (!selectedName || !privateKey) {
    keypairOutput.textContent = JSON.stringify(
      {
        ok: false,
        error: "Chi co the tai .pem ngay sau khi tao keypair moi trong phien hien tai.",
      },
      null,
      2
    );
    return;
  }
  const blob = new Blob([privateKey.endsWith("\n") ? privateKey : `${privateKey}\n`], {
    type: "application/x-pem-file",
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${selectedName}.pem`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
});

deleteKeypairButton.addEventListener("click", async () => {
  const name = listedKeypairSelect.value;
  if (!name) {
    keypairOutput.textContent = JSON.stringify({ ok: false, error: "Chon keypair truoc." }, null, 2);
    return;
  }
  const result = await postJson("/api/keypair/delete", buildPayload({ name }));
  appendLog("Delete keypair", result);
  keypairOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    if (latestCreatedKeypair?.name === name) {
      latestCreatedKeypair = null;
    }
    await loadKeypairsOnly();
  }
});

networkForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/network", buildPayload(formToObject(networkForm)));
  appendLog("Create network", result);
  if (result.ok) {
    await loadOverviewData();
  }
});

subnetForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/subnet", buildPayload(formToObject(subnetForm)));
  appendLog("Create subnet", result);
  if (result.ok) {
    await loadOverviewData();
  }
});

deleteNetworkForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/network/delete", buildPayload(formToObject(deleteNetworkForm)));
  appendLog("Delete network", result);
  if (result.ok) {
    await loadOverviewData();
  }
});

deleteSubnetForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/subnet/delete", buildPayload(formToObject(deleteSubnetForm)));
  appendLog("Delete subnet", result);
  if (result.ok) {
    await loadOverviewData();
  }
});

routerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/router", buildPayload(formToObject(routerForm)));
  appendLog("Create router", result);
  if (result.ok) {
    await loadRoutersOnly();
  }
});

routerInterfaceForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/router/interface", buildPayload(formToObject(routerInterfaceForm)));
  appendLog("Add router interface", result);
  routerOutput.textContent = JSON.stringify(result, null, 2);
});

deleteRouterForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/router/delete", buildPayload(formToObject(deleteRouterForm)));
  appendLog("Delete router", result);
  if (result.ok) {
    await loadRoutersOnly();
  }
});

deleteRouterInterfaceForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson(
    "/api/router/interface/delete",
    buildPayload(formToObject(deleteRouterInterfaceForm))
  );
  appendLog("Remove router interface", result);
  routerOutput.textContent = JSON.stringify(result, null, 2);
});

securityGroupForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/security-group", buildPayload(formToObject(securityGroupForm)));
  appendLog("Create security group", result);
  if (result.ok) {
    await loadSecurityGroupsOnly();
  }
});

securityRuleForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(securityRuleForm);
  const result = await postJson("/api/security-group-rule", buildPayload(buildRulePayload(values)));
  appendLog("Create security group rule", result);
  if (result.ok) {
    await loadSecurityGroupsOnly();
  }
});

serverForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(serverForm);
  values.security_groups = values.security_groups ? [values.security_groups] : ["default"];
  const result = await postJson("/api/server", buildPayload(values));
  appendLog("Create server", result);
  serverOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    fipForm.elements.server_id.value = result.server.id;
    await loadServersOnly();
    await loadFloatingIpsOnly();
  }
});

serverCreateVolumeSelect.addEventListener("change", () => {
  syncVolumeFields();
});

portsButton.addEventListener("click", async () => {
  const serverId = fipForm.elements.server_id.value;
  const result = await postJson("/api/server-ports", buildPayload({ server_id: serverId }));
  appendLog("Get server ports", result);
  if (result.ok && result.ports.length > 0) {
    fipForm.elements.port_id.value = result.ports[0].id;
    fipOutput.textContent = JSON.stringify(result, null, 2);
  }
});

fipForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(fipForm);
  if (!values.port_id) {
    const portResult = await postJson("/api/server-ports", buildPayload({ server_id: values.server_id }));
    appendLog("Get server ports", portResult);
    if (!portResult.ok || !portResult.ports || portResult.ports.length === 0) {
      fipOutput.textContent = JSON.stringify(portResult, null, 2);
      return;
    }
    values.port_id = portResult.ports[0].id;
    fipForm.elements.port_id.value = values.port_id;
  }
  const result = await postJson("/api/floating-ip", buildPayload(values));
  appendLog("Attach floating IP", result);
  fipOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadFloatingIpsOnly();
  }
});

overviewButton.addEventListener("click", async () => {
  await loadOverviewData();
  await loadKeypairsOnly();
  await loadRoutersOnly();
  await loadSecurityGroupsOnly();
  await loadServersOnly();
  await loadFloatingIpsOnly();
  await loadLoadBalancersOnly();
});

listedServerSelect.addEventListener("change", () => {
  if (listedServerSelect.value) {
    fipServerSelect.value = listedServerSelect.value;
  }
});

fipServerSelect.addEventListener("change", async () => {
  await filterFloatingIpsForSelectedInstance();
});

listedFloatingIpSelect.addEventListener("change", async () => {
  const floatingIpId = listedFloatingIpSelect.value;
  if (!floatingIpId) {
    return;
  }
  const result = await postJson("/api/overview", buildPayload());
  if (!result.ok) {
    return;
  }
  const match = (result.floating_ips || []).find((item) => item.id === floatingIpId);
  if (match) {
    fipOutput.textContent = JSON.stringify(match, null, 2);
  }
});

detachFloatingIpButton.addEventListener("click", async () => {
  const floatingIpId = listedFloatingIpSelect.value;
  if (!floatingIpId) {
    fipOutput.textContent = JSON.stringify({ ok: false, error: "Chon floating IP truoc." }, null, 2);
    return;
  }
  const result = await postJson("/api/floating-ip/detach", buildPayload({ floating_ip_id: floatingIpId }));
  appendLog("Detach floating IP", result);
  fipOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadFloatingIpsOnly();
  }
});

deleteFloatingIpButton.addEventListener("click", async () => {
  const floatingIpId = listedFloatingIpSelect.value;
  if (!floatingIpId) {
    fipOutput.textContent = JSON.stringify({ ok: false, error: "Chon floating IP truoc." }, null, 2);
    return;
  }
  const result = await postJson("/api/floating-ip/delete", buildPayload({ floating_ip_id: floatingIpId }));
  appendLog("Delete floating IP", result);
  fipOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadFloatingIpsOnly();
  }
});

loadBalancerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/load-balancer", buildPayload(formToObject(loadBalancerForm)));
  appendLog("Create load balancer", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadLoadBalancersOnly();
  }
});

listenerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/load-balancer/listener", buildPayload(formToObject(listenerForm)));
  appendLog("Create listener", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadLoadBalancersOnly();
  }
});

poolForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = await postJson("/api/load-balancer/pool", buildPayload(formToObject(poolForm)));
  appendLog("Create pool", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadLoadBalancersOnly();
  }
});

memberForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(memberForm);
  const result = await postJson("/api/load-balancer/member/from-server", buildPayload(values));
  appendLog("Add instance to pool", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadPoolMembers(values.pool_id, listedMemberSelect);
  }
});

memberDeleteForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(memberDeleteForm);
  const result = await postJson("/api/load-balancer/member/delete", buildPayload(values));
  appendLog("Remove pool member", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadPoolMembers(values.pool_id, listedMemberSelect);
  }
});

scaleUpForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(scaleUpForm);
  values.security_groups = values.security_groups ? [values.security_groups] : ["default"];
  const result = await postJson("/api/load-balancer/scale-up", buildPayload(values));
  appendLog("Scale up", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadServersOnly();
    await loadPoolMembers(values.pool_id, listedMemberSelect);
    await loadPoolMembers(values.pool_id, scaleDownMemberSelect);
  }
});

scaleDownForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = formToObject(scaleDownForm);
  const result = await postJson("/api/load-balancer/scale-down", buildPayload(values));
  appendLog("Scale down", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadServersOnly();
    await loadPoolMembers(values.pool_id, listedMemberSelect);
    await loadPoolMembers(values.pool_id, scaleDownMemberSelect);
  }
});

deletePoolForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const poolId = deletePoolSelect.value;
  if (!poolId) {
    loadBalancerOutput.textContent = JSON.stringify({ ok: false, error: "Chon pool truoc." }, null, 2);
    return;
  }
  const result = await postJson("/api/load-balancer/pool/delete", buildPayload({ pool_id: poolId }));
  appendLog("Delete pool", result);
  loadBalancerOutput.textContent = JSON.stringify(result, null, 2);
  if (result.ok) {
    await loadLoadBalancersOnly();
    setSelectPlaceholder(listedMemberSelect, "Chon pool");
    setSelectPlaceholder(scaleDownMemberSelect, "Chon pool");
  }
});

listedPoolSelect.addEventListener("change", async () => {
  await loadPoolMembers(listedPoolSelect.value, listedMemberSelect);
});

memberDeletePoolSelect.addEventListener("change", async () => {
  await loadPoolMembers(memberDeletePoolSelect.value, listedMemberSelect);
});

scaleDownPoolSelect.addEventListener("change", async () => {
  await loadPoolMembers(scaleDownPoolSelect.value, scaleDownMemberSelect);
});

window.addEventListener("load", async () => {
  syncVolumeFields();
  const presetPassword = authForm.elements.password.value;
  if (presetPassword && authForm.elements.username.value && authForm.elements.project_name.value) {
    await authenticateAndBootstrap();
  }
});
