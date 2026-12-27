"use strict";
/* Offline-only contract tests for the manual XRPL read-only pilot.
 * Every provider response is fabricated in memory. No network request is made.
 */
const test = require("node:test");
const assert = require("node:assert/strict");
const xrpl = require("../docs/xrpl-live.js");

const ACCOUNT = "r" + "A".repeat(25);
const OTHER_ACCOUNT = "r" + "B".repeat(25);
const HASH = "a".repeat(64);
const OTHER_HASH = "b".repeat(64);
const RIPPLE_EPOCH = 946684800;

function recentCloseTime() {
  return Math.floor(Date.now() / 1000) - RIPPLE_EPOCH - 5;
}

function ledgerPayload(overrides = {}) {
  const closeTime = overrides.close_time === undefined
    ? recentCloseTime() : overrides.close_time;
  const hash = overrides.ledger_hash || HASH;
  const index = overrides.ledger_index === undefined ? 100 : overrides.ledger_index;
  const ledger = {
    ledger_index: index,
    ledger_hash: hash,
    close_time: closeTime,
    close_time_iso: new Date((closeTime + RIPPLE_EPOCH) * 1000).toISOString()
  };
  return {
    result: {
      status: "success",
      validated: true,
      ledger_index: index,
      ledger_hash: hash,
      ledger,
      ...overrides.result
    }
  };
}

function accountPayload(overrides = {}) {
  return {
    result: {
      status: "success",
      validated: true,
      ledger_index: 100,
      ledger_hash: HASH,
      account_data: {
        Account: ACCOUNT,
        Balance: "12345678"
      },
      ...overrides
    }
  };
}

function response(payload) {
  return {ok: true, json: async () => payload};
}

test("parseLedger requires a successful validated ledger with consistent anchors", () => {
  const parsed = xrpl.parseLedger(ledgerPayload());
  assert.deepEqual(
    {
      network: parsed.network,
      ledger_index: parsed.ledger_index,
      ledger_hash: parsed.ledger_hash,
      provider_reports_validated: parsed.provider_reports_validated
    },
    {
      network: "XRPL Mainnet",
      ledger_index: 100,
      ledger_hash: HASH.toUpperCase(),
      provider_reports_validated: true
    }
  );

  const mismatchedHash = ledgerPayload();
  mismatchedHash.result.ledger.ledger_hash = OTHER_HASH;
  const mismatchedIndex = ledgerPayload();
  mismatchedIndex.result.ledger.ledger_index = 101;
  for (const payload of [
    ledgerPayload({result: {validated: false}}),
    mismatchedHash,
    mismatchedIndex
  ]) {
    assert.throws(() => xrpl.parseLedger(payload), /refused|inconsistent|validated/i);
  }
});

test("parseAccount distinguishes absent accounts and formats validated drops", () => {
  const parsed = xrpl.parseAccount(accountPayload(), ACCOUNT);
  assert.equal(parsed.account, ACCOUNT);
  assert.equal(parsed.xrp, "12.345678");
  assert.equal(parsed.ledger_index, 100);
  assert.equal(parsed.ledger_hash, HASH.toUpperCase());
  assert.match(parsed.scope, /Native XRP balance only/);

  assert.throws(
    () => xrpl.parseAccount({result: {error: "actNotFound"}}, ACCOUNT),
    /not present.*not a zero balance/i
  );
  assert.throws(
    () => xrpl.parseAccount(accountPayload(), OTHER_ACCOUNT),
    /identity mismatch/i
  );
  assert.throws(
    () => xrpl.parseAccount(accountPayload({account_data: {Account: ACCOUNT, Balance: "12.3"}}), ACCOUNT),
    /invalid XRP drops/i
  );
});

test("request has a strict read-only method allowlist and no credentials", async () => {
  const calls = [];
  const fetcher = async (endpoint, options) => {
    calls.push({endpoint, options});
    return response({result: {status: "success"}});
  };

  await xrpl.request("ledger", {ledger_index: "validated"}, fetcher);
  await xrpl.request("account_info", {account: ACCOUNT}, fetcher);
  assert.equal(calls.length, 2);
  assert.equal(calls[0].endpoint, "https://xrplcluster.com/");
  assert.equal(calls[0].options.credentials, "omit");
  assert.equal(calls[0].options.cache, "no-store");
  assert.equal(calls[0].options.referrerPolicy, "no-referrer");
  assert.equal(JSON.parse(calls[0].options.body).method, "ledger");
  assert.equal(JSON.parse(calls[1].options.body).method, "account_info");
  await assert.rejects(
    () => xrpl.request("submit", {}, fetcher),
    /read-only/i
  );
});

test("readAccount pins the account observation to the exact ledger response", async () => {
  const calls = [];
  const fetcher = async (endpoint, options) => {
    calls.push(JSON.parse(options.body));
    return response(calls.length === 1
      ? ledgerPayload()
      : accountPayload());
  };

  const observed = await xrpl.readAccount(ACCOUNT, fetcher);
  assert.equal(calls.length, 2);
  assert.equal(calls[0].method, "ledger");
  assert.equal(calls[1].method, "account_info");
  assert.deepEqual(calls[1].params[0], {
    account: ACCOUNT,
    ledger_hash: HASH.toUpperCase()
  });
  assert.equal(observed.pinned_to_observed_ledger, true);
  assert.equal(observed.ledger_index, 100);
  assert.equal(observed.ledger_hash, HASH.toUpperCase());
});

test("readAccount refuses account data from a different validated ledger", async () => {
  const fetcher = async (_endpoint, options) => {
    const requestBody = JSON.parse(options.body);
    return response(requestBody.method === "ledger"
      ? ledgerPayload()
      : accountPayload({ledger_hash: OTHER_HASH}));
  };

  await assert.rejects(
    () => xrpl.readAccount(ACCOUNT, fetcher),
    /disagrees with the pinned validated ledger/i
  );
});

test("readLedger refuses stale provider timestamps rather than labeling them current", async () => {
  const stale = ledgerPayload({close_time: recentCloseTime() - 180});
  await assert.rejects(
    () => xrpl.readLedger(async () => response(stale)),
    /stale|future|device time/i
  );
});

test("address validation rejects non-classic or malformed input before a request", async () => {
  const fetcher = async () => {
    throw new Error("fetch must not run");
  };
  for (const value of ["", "sim:account", "r123", null, 17]) {
    assert.throws(() => xrpl.checkAddressShape(value), /classic address/i);
    await assert.rejects(() => xrpl.readAccount(value, fetcher), /classic address/i);
  }
});
