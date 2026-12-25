// Real hook, service and login component. No network or persistent credentials.
const assert = require("node:assert/strict");
const { harness, load, jsx, nodes, tick } = require("../../mobile-app/scripts/ui-harness.cjs");
const read = (file, mocks) => load("admin-panel/src/" + file, mocks);

async function orders() {
  const h = harness(), pending = [];
  const useOrders = read("hooks/useOrders.ts", {
    react: h.react,
    "./useRequestGuard": read("hooks/useRequestGuard.ts", { react: h.react }),
    "../services/orderService": { getOrders: () => new Promise((resolve, reject) => pending.push({ resolve, reject })) },
  }).default;
  let courseId = "one";
  const render = () => h.render(() => useOrders({ courseId }));
  assert.equal(render().loading, true);
  for (const [status, message] of [[500, /server/], [0, /network/], [408, /timed out/], [401, /expired/], [403, /permission/]]) {
    pending.shift().reject({ status });
    await tick();
    const state = render();
    assert.match(state.error, message);
    assert.equal(state.hasLoaded, false);
    assert.equal(state.loading, false);
    void state.reload();
    assert.equal(render().loading, true);
  }
  pending.shift().resolve([]);
  await tick();
  assert.equal(render().hasLoaded, true);
  assert.equal(render().error, null);
  void render().reload();
  pending.shift().resolve([{ id: "a" }]);
  await tick();
  void render().reload();
  pending.shift().reject({ status: 503 });
  await tick();
  assert.equal(render().orders[0].id, "a");
  assert.match(render().error, /server/);
  void render().reload();
  pending.shift().reject({ status: 401 });
  await tick();
  assert.equal(render().orders.length, 0);
  assert.equal(render().hasLoaded, false);
  void render().reload();
  courseId = "two";
  assert.equal(render().orders.length, 0);
  pending.pop().resolve([{ id: "b" }]);
  pending.pop().resolve([{ id: "a" }]);
  await tick();
  assert.equal(render().orders[0].id, "b");
  h.unmount();
  console.log("PASS initial read, network, server, timeout, expiry, denial, retry, empty, stale, scope race");

  let pages = 0, users = 0, grant = true, mode = "rows";
  const rows = Array.from({length: 501}, (_, i) => ({id: String(i), provider:"play", user_id:String(i), products:{title:"Synthetic notes"}}));
  const db = {
    rpc(name) { assert.equal(name, "am_i_admin"); return { abortSignal: async () => ({status:200, data: grant}) }; },
    from(table) {
      return {
        select(){ return this; }, order(){ return this; },
        eq(k,v){ assert.equal(k,"course_id"); assert.equal(v,"one"); return this; },
        in(k,ids){ this.ids = ids; return this; },
        range(i,j){ this.start=i; this.end=j; return this; },
        async abortSignal(signal) {
          assert.ok(signal instanceof AbortSignal);
          if (table === "profiles") {
            users++;
            return { status:200, data:this.ids.map(id => ({ id, name:"Test" })) };
          }
          assert.equal(table, "orders");
          pages++;
          if (mode === "later" && this.start) return {status:403, error:{code:"42501"}};
          return { status:200, data:mode === "empty" ? [] : mode === "malformed" ? null : rows.slice(this.start,this.end+1) };
        }
      };
    }
  };
  const api = read("services/orderService.ts", {
    "../config/supabase":{supabase: db},
    "../utils/filters":read("utils/filters.ts",{}),
    "../utils/caseConvert":read("utils/caseConvert.ts",{}),
  });
  const get = () => api.getOrders({courseId:"one"});
  const result = await get();
  assert.equal(pages,2); assert.equal(users,6); assert.equal(result.length,501);
  assert.equal(result[500].productTitle,"Synthetic notes"); assert.equal(result[500].provider,"play");
  mode="later"; await assert.rejects(get, e=>e.status===403);
  mode="malformed"; await assert.rejects(get,/Invalid order response/);
  mode="empty"; assert.equal((await get()).length,0);
  grant=false; await assert.rejects(get,e=>e.status===403);
  console.log("PASS 501 synthetic Play orders, six profile pages, later denial, invalid response, empty RLS gate");
}

async function fixture({admin=true,enrolled=true,allowed=true,verified=false,restored=true}={}) {
  const h=harness(), visits=[], calls=[];
  const user={id:"operator"};
  let event;
  const cfg={allowed,verified,enrolled,error:null};
  const mfa={
    getAuthenticatorAssuranceLevel:async()=>({data:{currentLevel:cfg.verified?"aal2":"aal1",nextLevel:cfg.enrolled?"aal2":"aal1"}}),
    listFactors:async()=>({data:{totp:[{id:"first"},{id:"backup"}]}}),
    enroll:async()=>{ calls.push("enroll"); return {data:{id:"new",totp:{qr_code:"",secret:""}}}; },
    challengeAndVerify:async({factorId})=>{
      calls.push(factorId);
      if (cfg.error) return {error:{code:cfg.error}};
      cfg.verified=true;
      return {};
    },
  };
  const auth={
    getSession:async()=>({data:{session:restored?{user}:null}}),
    signInWithPassword:async()=>{ restored=true; return {data:{user}}; },
    signOut:async({scope})=>{ assert.equal(scope,"local"); calls.push("logout"); return {}; },
    onAuthStateChange(fn){event=fn;return {data:{subscription:{unsubscribe(){}}}};}, mfa,
  };
  const Login=read("pages/Login.tsx",{
    react:h.react,"react/jsx-runtime":jsx,
    "react-router-dom":{useNavigate:()=>path=>visits.push(path),useLocation:()=>({state:{from:"/orders"}})},
    "../config/supabase":{supabase:{auth,rpc:async name=>{
      assert.ok(["am_i_admin","is_admin_account"].includes(name));
      return {data:name==="is_admin_account"?admin:cfg.allowed};
    }}},
  }).default;
  const render=()=>nodes(h.render(Login));
  const tag=type=>render().find(n=>n.type===type);
  const btn=label=>render().find(n=>n.type==="button" && String(n.props.children).includes(label));
  const submit=()=>tag("form").props.onSubmit({preventDefault(){}});
  const type=()=>tag("input").props.onChange({target:{value:"123456"}});
  const alert=()=>render().find(n=>n.props.role==="alert")?.props.children;
  render(); await tick();
  return {cfg,visits,calls,event,tag,btn,submit,type,alert};
}

async function login() {
  let f=await fixture({restored:false});
  await f.submit();
  assert.equal(f.calls.length,0);
  assert.equal(f.btn("Skip"),undefined);
  assert.ok(f.tag("select"),"alternate verified factor can be selected");
  f.tag("select").props.onChange({target:{value:"backup"}});
  for(const [cause,expect] of [["mfa_verification_failed",/didn't work/],["mfa_challenge_expired",/expired/]]) {
    f.cfg.error=cause; f.type(); await f.submit();
    assert.match(f.alert(),expect); assert.equal(f.visits.length,0);
  }
  f.cfg.error=null; f.type(); await Promise.all([f.submit(),f.submit()]);
  assert.deepEqual(f.calls,["backup","backup","backup"]); assert.deepEqual(f.visits,["/orders"]);
  f=await fixture({enrolled:false,allowed:false});
  assert.equal(f.btn("Skip"),undefined); assert.deepEqual(f.calls,[]);
  await Promise.all([f.submit(),f.submit()]); assert.ok(f.tag("img"));
  f.cfg.allowed=true; f.type(); await f.submit();
  assert.deepEqual(f.calls,["enroll","new"]); assert.deepEqual(f.visits,["/orders"]);
  f=await fixture({enrolled:false});
  f.cfg.allowed=false; await f.btn("Skip").props.onClick();
  assert.equal(f.btn("Skip"),undefined); assert.deepEqual(f.visits,[]);
  f=await fixture({enrolled:false});
  await f.btn("Skip").props.onClick();
  assert.deepEqual(f.visits,["/orders"]); assert.deepEqual(f.calls,[]);
  f=await fixture({verified:true,allowed:false});
  assert.deepEqual(f.visits,[]); assert.match(f.alert(),/Access/);
  f=await fixture({admin:false}); assert.deepEqual(f.calls,["logout"]); assert.deepEqual(f.visits,[]);
  f=await fixture(); f.cfg.error="session_expired"; f.type(); await f.submit();
  assert.match(f.alert(),/session expired/); assert.equal(f.tag("input").props.type,"email");
  f=await fixture({enrolled:false}); await f.submit(); f.event("SIGNED_IN",{user:{id:"different"}});
  assert.equal(f.tag("img"),undefined); assert.equal(f.tag("input").props.type,"email");
  f=await fixture(); await f.btn("Sign out").props.onClick(); assert.deepEqual(f.calls,["logout"]);
  console.log("PASS explicit enrollment, AAL2, bad/expired code, retry, dedupe, alternate factor, gate changes, student denial, logout, expiry, account switch");
}
(async()=>{await orders(); await login();})().catch(error=>{console.error(error);process.exitCode=1;});
