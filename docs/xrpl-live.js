/* Public-only, manual XRPL mainnet read-only observations.
 * Source: public JSON-RPC. Never requests or stores keys. No transactions.
 * A provider's validated claim is NOT independent consensus verification.
 */
(function (root) {
  "use strict";
  var ENDPOINT = "https://xrplcluster.com/";
  var ADDRESS_SHAPE = /^r[A-Za-z0-9]{24,34}$/;
  var HASH_SHAPE = /^[0-9A-Fa-f]{64}$/;
  var INTEGER_SHAPE = /^(0|[1-9][0-9]*)$/;
  var DECIMAL_SHAPE = /^[+-]?(?:0|[1-9][0-9]*)(?:[.][0-9]+)?(?:[eE][+-]?[0-9]{1,3})?$/;
  var MAX_ACCOUNT_LINES = 200;

  function refuse(reason) { throw new Error(reason); }
  function isObject(x) { return x !== null && typeof x === "object" && !Array.isArray(x); }
  function ledgerIndex(value) {
    var str = String(value);
    if (!INTEGER_SHAPE.test(str)) { refuse("Missing or invalid ledger index. Observation refused."); }
    var n = Number(str);
    if (!Number.isSafeInteger(n) || n < 1) { refuse("Unusable ledger index. Observation refused."); }
    return n;
  }
  function validHash(value) {
    if (typeof value !== "string" || !HASH_SHAPE.test(value)) {
      refuse("Missing or invalid ledger hash. Observation refused.");
    }
    return value.toUpperCase();
  }
  function getResult(payload) {
    if (!isObject(payload) || !isObject(payload.result)) {
      refuse("Malformed JSON-RPC response. Observation unavailable.");
    }
    return payload.result;
  }
  function ensureValidated(result) {
    if (result.status !== "success" || result.validated !== true) {
      refuse("Provider did not supply a successful validated-ledger observation.");
    }
  }
  function parseLedger(payload) {
    var r = getResult(payload);
    ensureValidated(r);
    var l = isObject(r.ledger) ? r.ledger : {};
    var index = ledgerIndex(r.ledger_index !== undefined ? r.ledger_index : l.ledger_index);
    var hash = validHash(r.ledger_hash || l.ledger_hash);
    if (r.ledger_hash && l.ledger_hash && r.ledger_hash.toUpperCase() !== l.ledger_hash.toUpperCase()) {
      refuse("Inconsistent ledger hashes. Observation refused.");
    }
    if (r.ledger_index !== undefined && l.ledger_index !== undefined &&
        ledgerIndex(r.ledger_index) !== ledgerIndex(l.ledger_index)) {
      refuse("Inconsistent ledger indices. Observation refused.");
    }
    // Ripple Epoch is 2000-01-01 UTC (946684800 UNIX seconds).
    // A provider-validated claim alone does not establish freshness.
    var closeTime = l.close_time;
    if (!Number.isSafeInteger(closeTime) || closeTime < 1 || closeTime > 4294967295) {
      refuse("Missing or invalid ledger close time. Observation refused.");
    }
    var closeMillis = (closeTime + 946684800) * 1000;
    if (l.close_time_iso !== undefined &&
        (typeof l.close_time_iso !== "string" || Date.parse(l.close_time_iso) !== closeMillis)) {
      refuse("Inconsistent ledger close time. Observation refused.");
    }
    return Object.freeze({
      network: "XRPL Mainnet", ledger_index: index, ledger_hash: hash,
      ledger_close_time_utc: new Date(closeMillis).toISOString(),
      source: ENDPOINT, provider_reports_validated: true
    });
  }
  function checkAddressShape(account) {
    if (typeof account !== "string" || !ADDRESS_SHAPE.test(account)) {
      refuse("Enter an XRPL classic address (r...); the server checks its validity.");
    }
    return account;
  }
  function nonNegativeInteger(value, label) {
    var str = String(value);
    if (!INTEGER_SHAPE.test(str)) { refuse("Invalid " + label + ". Observation refused."); }
    var n = Number(str);
    if (!Number.isSafeInteger(n) || n < 0) { refuse("Invalid " + label + ". Observation refused."); }
    return n;
  }
  function decimalText(value, label) {
    if (typeof value !== "string" || value.length > 80 || !DECIMAL_SHAPE.test(value)) {
      refuse("Invalid " + label + ". Observation refused.");
    }
    return value;
  }
  function validTrustlineCurrency(value) {
    if (typeof value !== "string" ||
        (value.length !== 3 && value.length !== 40) ||
        (value.length === 3 && !/^[A-Za-z0-9]{3}$/.test(value)) ||
        (value.length === 40 && !/^[0-9A-Fa-f]{40}$/.test(value))) {
      refuse("Invalid trust-line currency. Observation refused.");
    }
    return value.length === 40 ? value.toUpperCase() : value;
  }
  function formatDrops(drops) {
    if (typeof drops !== "string" || drops.length > 40 || !INTEGER_SHAPE.test(drops)) {
      refuse("Invalid XRP drops value; no balance displayed.");
    }
    var n = BigInt(drops);
    var whole = n / 1000000n;
    var frac = (n % 1000000n).toString().padStart(6, "0");
    return whole.toString() + "." + frac;
  }
  function parseAccount(payload, requestedAddress) {
    var account = checkAddressShape(requestedAddress);
    var r = getResult(payload);
    if (r.error === "actNotFound") {
      refuse("Account is not present in this validated ledger. This is not a zero balance.");
    }
    ensureValidated(r);
    if (!isObject(r.account_data) || r.account_data.Account !== account) {
      refuse("Provider account identity mismatch or missing account data.");
    }
    var index = ledgerIndex(r.ledger_index);
    var hash = validHash(r.ledger_hash);
    var balance = formatDrops(r.account_data.Balance);
    var sequence = r.account_data.Sequence === undefined ? null : nonNegativeInteger(r.account_data.Sequence, "account sequence");
    var ownerCount = r.account_data.OwnerCount === undefined ? null : nonNegativeInteger(r.account_data.OwnerCount, "account owner count");
    var flags = r.account_data.Flags === undefined ? null : nonNegativeInteger(r.account_data.Flags, "account flags");
    return Object.freeze({
      network: "XRPL Mainnet", account: account, xrp: balance,
      sequence: sequence, owner_count: ownerCount, flags: flags,
      ledger_index: index, ledger_hash: hash,
      source: ENDPOINT, provider_reports_validated: true,
      scope: "Native XRP balance only; excludes trust-line tokens and MPTs. Optional account metadata is provider-reported and does not prove ownership or spendability."
    });
  }
  function parseAccountLines(payload, requestedAddress) {
    var account = checkAddressShape(requestedAddress);
    var r = getResult(payload);
    if (r.error === "actNotFound") {
      refuse("Account is not present in this validated ledger. This is not an empty wallet.");
    }
    ensureValidated(r);
    if (r.account !== account || !Array.isArray(r.lines)) {
      refuse("Provider trust-line identity or data mismatch. Observation refused.");
    }
    var index = ledgerIndex(r.ledger_index);
    var hash = validHash(r.ledger_hash);
    if (r.marker !== undefined && r.marker !== null) {
      refuse("Provider returned an incomplete trust-line page; full watch-only state is unavailable.");
    }
    if (r.lines.length > MAX_ACCOUNT_LINES) {
      refuse("Trust-line response exceeds the bounded observation limit.");
    }
    var lines = r.lines.map(function (line) {
      if (!isObject(line)) { refuse("Malformed trust-line entry. Observation refused."); }
      var peer = checkAddressShape(line.account);
      var currency = validTrustlineCurrency(line.currency);
      var balance = decimalText(line.balance, "trust-line balance");
      var limit = decimalText(line.limit, "trust-line limit");
      var limitPeer = decimalText(line.limit_peer, "peer trust-line limit");
      return Object.freeze({
        account: peer, currency: currency, balance: balance,
        limit: limit, limit_peer: limitPeer,
        no_ripple: line.no_ripple === true,
        no_ripple_peer: line.no_ripple_peer === true,
        freeze: line.freeze === true,
        freeze_peer: line.freeze_peer === true,
        authorized: line.authorized === true,
        peer_authorized: line.peer_authorized === true
      });
    });
    return Object.freeze({
      network: "XRPL Mainnet", account: account, ledger_index: index,
      ledger_hash: hash, trust_lines: Object.freeze(lines),
      trust_line_count: lines.length, page_complete: true,
      source: ENDPOINT, provider_reports_validated: true
    });
  }
  async function sha256Text(text) {
    if (typeof TextEncoder !== "function" ||
        !root.crypto || !root.crypto.subtle ||
        typeof root.crypto.subtle.digest !== "function") {
      refuse("Web Crypto is unavailable; observation receipt cannot be established.");
    }
    const bytes = new TextEncoder().encode(text);
    const digest = await root.crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest)).map(function (value) {
      return value.toString(16).padStart(2, "0");
    }).join("").toUpperCase();
  }
  async function requestWithReceipt(method, args, fetcher) {
    if (method !== "ledger" && method !== "account_info" && method !== "account_lines") {
      refuse("This public view supports read-only ledger, account_info and account_lines only.");
    }
    var f = fetcher || (typeof root.fetch === "function" ? root.fetch.bind(root) : null);
    if (!f) { refuse("Browser fetch is unavailable."); }
    var controller = typeof AbortController === "function" ? new AbortController() : null;
    var timeout = controller ? setTimeout(function () { controller.abort(); }, 10000) : null;
    try {
      var response = await f(ENDPOINT, {
        method: "POST", mode: "cors", credentials: "omit", cache: "no-store",
        referrerPolicy: "no-referrer",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({method: method, params: [args]}),
        signal: controller ? controller.signal : undefined
      });
      if (!response || response.ok !== true ||
          (typeof response.text !== "function" && typeof response.json !== "function")) {
        refuse("The public XRPL provider did not return HTTP success.");
      }
      var raw, payload;
      if (typeof response.text === "function") {
        raw = await response.text();
        try {
          payload = JSON.parse(raw);
        } catch (error) {
          refuse("Malformed JSON-RPC response. Observation unavailable.");
        }
      } else {
        // Compatibility path for deterministic test doubles; real Fetch Responses
        // use text() so the receipt hashes the provider's raw response bytes.
        payload = await response.json();
        raw = JSON.stringify(payload);
      }
      if (typeof raw !== "string") {
        refuse("Provider response bytes are unavailable. Observation receipt cannot be established.");
      }
      return Object.freeze({
        method: method,
        captured_at_utc: new Date().toISOString(),
        raw_response_sha256: await sha256Text(raw),
        payload: payload
      });
    } finally {
      if (timeout !== null) { clearTimeout(timeout); }
    }
  }
  async function request(method, args, fetcher) {
    return (await requestWithReceipt(method, args, fetcher)).payload;
  }
  function observationReceipt(call, observation, pagination) {
    return Object.freeze({
      source: ENDPOINT,
      source_method: call.method,
      captured_at_utc: call.captured_at_utc,
      raw_response_sha256: call.raw_response_sha256,
      ledger_index: observation.ledger_index,
      ledger_hash: observation.ledger_hash,
      pagination: pagination,
      provider_reports_validated: true
    });
  }
  function requireRecentLedger(ledger) {
    // Device time is a bounded freshness heuristic, not cryptographic proof.
    // Refuse stale or future observations; do not silently label them current.
    var now = Date.now();
    var closed = Date.parse(ledger.ledger_close_time_utc);
    if (!Number.isFinite(now) || !Number.isFinite(closed) ||
        now - closed > 120000 || closed - now > 30000) {
      refuse("Ledger appears stale, in the future, or device time is incorrect. No current observation.");
    }
    return ledger;
  }
  async function readLedger(fetcher) {
    var call = await requestWithReceipt("ledger", {
      ledger_index: "validated", transactions: false, expand: false
    }, fetcher);
    var ledger = requireRecentLedger(parseLedger(call.payload));
    return Object.freeze(Object.assign({}, ledger, {
      observation_receipt: observationReceipt(call, ledger, "NOT_APPLICABLE")
    }));
  }
  async function readAccount(address, fetcher) {
    checkAddressShape(address);
    // Account observation is pinned to one provider-reported validated ledger.
    var ledger = await readLedger(fetcher);
    var call = await requestWithReceipt("account_info", {
      account: address, ledger_hash: ledger.ledger_hash
    }, fetcher);
    var account = parseAccount(call.payload, address);
    if (account.ledger_index !== ledger.ledger_index ||
        account.ledger_hash !== ledger.ledger_hash) {
      refuse("Account response disagrees with the pinned validated ledger.");
    }
    return Object.freeze(Object.assign({}, account, {
      ledger_close_time_utc: ledger.ledger_close_time_utc,
      pinned_to_observed_ledger: true,
      observation_receipts: Object.freeze([
        ledger.observation_receipt,
        observationReceipt(call, account, "NOT_APPLICABLE")
      ])
    }));
  }
  async function readAccountState(address, fetcher) {
    checkAddressShape(address);
    // The complete watch-only state is pinned to one provider-reported validated ledger.
    var ledger = await readLedger(fetcher);
    var accountCall = await requestWithReceipt("account_info", {
      account: address, ledger_hash: ledger.ledger_hash
    }, fetcher);
    var account = parseAccount(accountCall.payload, address);
    if (account.sequence === null || account.owner_count === null) {
      refuse("Provider omitted required account state fields.");
    }
    var linesCall = await requestWithReceipt("account_lines", {
      account: address, ledger_hash: ledger.ledger_hash, limit: MAX_ACCOUNT_LINES
    }, fetcher);
    var lines = parseAccountLines(linesCall.payload, address);
    for (var observation of [account, lines]) {
      if (observation.ledger_index !== ledger.ledger_index ||
          observation.ledger_hash !== ledger.ledger_hash) {
        refuse("Watch-only account data disagrees with the pinned validated ledger.");
      }
    }
    return Object.freeze(Object.assign({}, account, {
      ledger_close_time_utc: ledger.ledger_close_time_utc,
      trust_lines: lines.trust_lines,
      trust_line_count: lines.trust_line_count,
      trust_line_page_complete: lines.page_complete,
      pinned_to_observed_ledger: true,
      observation_receipts: Object.freeze([
        ledger.observation_receipt,
        observationReceipt(accountCall, account, "NOT_APPLICABLE"),
        observationReceipt(linesCall, lines, "COMPLETE")
      ]),
      state_scope: "Provider-reported account_info and complete account_lines at one validated ledger."
    }));
  }
  var api = Object.freeze({
    endpoint: ENDPOINT, checkAddressShape: checkAddressShape, formatDrops: formatDrops,
    parseLedger: parseLedger, parseAccount: parseAccount,
    parseAccountLines: parseAccountLines,
    readLedger: readLedger, readAccount: readAccount,
    readAccountState: readAccountState, request: request,
    requestWithReceipt: requestWithReceipt
  });
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.HyperfabricXRPLReadOnly = api;
  if (typeof document === "undefined") { return; }

  function setText(id, text) {
    var element = document.getElementById(id);
    if (element) { element.textContent = text; }
  }
  function busy(flag) {
    for (var id of ["read-ledger", "read-account", "read-account-state"]) {
      var element = document.getElementById(id);
      if (element) { element.disabled = flag; }
    }
  }
  async function showLedger() {
    busy(true);
    setText("ledger-result", "Querying a public provider (manual read only)...");
    try {
      var ledger = await readLedger();
      setText("ledger-result",
        "Provider reports validated mainnet ledger " + ledger.ledger_index +
        " | Hash: " + ledger.ledger_hash +
        " | Closed (reported UTC): " + ledger.ledger_close_time_utc +
        " | Source: " + ledger.source +
        " | One provider; freshness and consensus not independently cross-checked.");
    } catch (error) {
      setText("ledger-result", "UNAVAILABLE — " + error.message);
    } finally { busy(false); }
  }
  async function showAccount() {
    busy(true);
    setText("account-result", "Preparing public account observation...");
    try {
      var element = document.getElementById("public-address");
      var address = element ? element.value.trim() : "";
      var account = await readAccount(address);
      setText("account-result",
        "Provider reports validated XRPL Mainnet ledger " + account.ledger_index +
        ": " + account.account + " holds " + account.xrp +
        " native XRP. Pinned ledger hash: " + account.ledger_hash +
        " | Reported close: " + account.ledger_close_time_utc +
        ". Excludes issued tokens and MPTs. Source: " +
        account.source + ". One provider; freshness and consensus not independently cross-checked.");
    } catch (error) {
      setText("account-result", "UNAVAILABLE — " + error.message);
    } finally { busy(false); }
  }
  async function showAccountState() {
    busy(true);
    setText("state-result", "Preparing complete watch-only account observation...");
    try {
      var element = document.getElementById("public-address");
      var address = element ? element.value.trim() : "";
      var state = await readAccountState(address);
      var trustlineText = state.trust_line_count === 0
        ? "No reported trust lines."
        : state.trust_line_count + " complete reported trust line(s).";
      setText("state-result",
        "Watch-only state at validated ledger " + state.ledger_index +
        ": " + state.account + " reports " + state.xrp + " native XRP" +
        " | Sequence: " + state.sequence +
        " | Owner count: " + state.owner_count +
        " | " + trustlineText +
        " | Ledger hash: " + state.ledger_hash +
        " | Closed: " + state.ledger_close_time_utc +
        ". This is provider-reported public state, not ownership, spendability, or signing authority." +
        " Source: " + state.source + ".");
      var linesText = state.trust_lines.map(function (line) {
        return line.currency + " | peer " + line.account +
          " | balance " + line.balance +
          " | limit " + line.limit +
          " | peer limit " + line.limit_peer;
      }).join("\\n");
      setText("state-lines", linesText || "No reported trust lines.");
    } catch (error) {
      setText("state-result", "UNAVAILABLE — " + error.message);
    } finally { busy(false); }
  }
  document.addEventListener("DOMContentLoaded", function () {
    var ledger = document.getElementById("read-ledger");
    var account = document.getElementById("read-account");
    var state = document.getElementById("read-account-state");
    if (ledger) { ledger.addEventListener("click", showLedger); }
    if (account) { account.addEventListener("click", showAccount); }
    if (state) { state.addEventListener("click", showAccountState); }
  });
})(typeof globalThis !== "undefined" ? globalThis : this);
