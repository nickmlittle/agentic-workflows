var up = Object.create;
var Xf = Object.defineProperty;
var ip = Object.getOwnPropertyDescriptor;
var cp = Object.getOwnPropertyNames;
var fp = Object.getPrototypeOf, op = Object.prototype.hasOwnProperty;
var Gl = (t, l) => () => {
  try {
    return l || t((l = { exports: {} }).exports, l), l.exports;
  } catch (e) {
    throw l = 0, e;
  }
}, sp = (t, l) => {
  for (var e in l)
    Xf(t, e, { get: l[e], enumerable: !0 });
}, dp = (t, l, e, a) => {
  if (l && typeof l == "object" || typeof l == "function")
    for (let n of cp(l))
      !op.call(t, n) && n !== e && Xf(t, n, { get: () => l[n], enumerable: !(a = ip(l, n)) || a.enumerable });
  return t;
};
var A = (t, l, e) => (e = t != null ? up(fp(t)) : {}, dp(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  l || !t || !t.__esModule ? Xf(e, "default", { value: t, enumerable: !0 }) : e,
  t
));

// node_modules/react/cjs/react.production.js
var $r = Gl((Y) => {
  "use strict";
  var Zf = /* @__PURE__ */ Symbol.for("react.transitional.element"), rp = /* @__PURE__ */ Symbol.for("react.portal"), mp = /* @__PURE__ */ Symbol.for("react.fragment"), hp = /* @__PURE__ */ Symbol.for("react.strict_mode"), vp = /* @__PURE__ */ Symbol.for("react.profiler"), yp = /* @__PURE__ */ Symbol.for("react.consumer"), gp = /* @__PURE__ */ Symbol.for("react.context"), pp = /* @__PURE__ */ Symbol.for("react.forward_ref"), bp = /* @__PURE__ */ Symbol.for("react.suspense"), Sp = /* @__PURE__ */ Symbol.for("react.memo"), Gr = /* @__PURE__ */ Symbol.for("react.lazy"), Tp = /* @__PURE__ */ Symbol.for("react.activity"), Np = /* @__PURE__ */ Symbol.for("react.view_transition"), xr = Symbol.iterator;
  function Ep(t) {
    return t === null || typeof t != "object" ? null : (t = xr && t[xr] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var jr = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, Xr = Object.assign, Qr = {};
  function sn(t, l, e) {
    this.props = t, this.context = l, this.refs = Qr, this.updater = e || jr;
  }
  sn.prototype.isReactComponent = {};
  sn.prototype.setState = function(t, l) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, l, "setState");
  };
  sn.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function Vr() {
  }
  Vr.prototype = sn.prototype;
  function Kf(t, l, e) {
    this.props = t, this.context = l, this.refs = Qr, this.updater = e || jr;
  }
  var Jf = Kf.prototype = new Vr();
  Jf.constructor = Kf;
  Xr(Jf, sn.prototype);
  Jf.isPureReactComponent = !0;
  var Yr = Array.isArray;
  function Vf() {
  }
  var it = { H: null, A: null, T: null, S: null }, Zr = Object.prototype.hasOwnProperty;
  function $f(t, l, e) {
    var a = e.ref;
    return {
      $$typeof: Zf,
      type: t,
      key: l,
      ref: a !== void 0 ? a : null,
      props: e
    };
  }
  function zp(t, l) {
    return $f(t.type, l, t.props);
  }
  function Wf(t) {
    return typeof t == "object" && t !== null && t.$$typeof === Zf;
  }
  function wp(t) {
    var l = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(e) {
      return l[e];
    });
  }
  var kr = /\/+/g;
  function Qf(t, l) {
    return typeof t == "object" && t !== null && t.key != null ? wp("" + t.key) : l.toString(36);
  }
  function Op(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(Vf, Vf) : (t.status = "pending", t.then(
          function(l) {
            t.status === "pending" && (t.status = "fulfilled", t.value = l);
          },
          function(l) {
            t.status === "pending" && (t.status = "rejected", t.reason = l);
          }
        )), t.status) {
          case "fulfilled":
            return t.value;
          case "rejected":
            throw t.reason;
        }
    }
    throw t;
  }
  function on(t, l, e, a, n) {
    var u = typeof t;
    (u === "undefined" || u === "boolean") && (t = null);
    var i = !1;
    if (t === null) i = !0;
    else
      switch (u) {
        case "bigint":
        case "string":
        case "number":
          i = !0;
          break;
        case "object":
          switch (t.$$typeof) {
            case Zf:
            case rp:
              i = !0;
              break;
            case Gr:
              return i = t._init, on(
                i(t._payload),
                l,
                e,
                a,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = a === "" ? "." + Qf(t, 0) : a, Yr(n) ? (e = "", i != null && (e = i.replace(kr, "$&/") + "/"), on(n, l, e, "", function(o) {
        return o;
      })) : n != null && (Wf(n) && (n = zp(
        n,
        e + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          kr,
          "$&/"
        ) + "/") + i
      )), l.push(n)), 1;
    i = 0;
    var c = a === "" ? "." : a + ":";
    if (Yr(t))
      for (var f = 0; f < t.length; f++)
        a = t[f], u = c + Qf(a, f), i += on(
          a,
          l,
          e,
          u,
          n
        );
    else if (f = Ep(t), typeof f == "function")
      for (t = f.call(t), f = 0; !(a = t.next()).done; )
        a = a.value, u = c + Qf(a, f++), i += on(
          a,
          l,
          e,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return on(
          Op(t),
          l,
          e,
          a,
          n
        );
      throw l = String(t), Error(
        "Objects are not valid as a React child (found: " + (l === "[object Object]" ? "object with keys {" + Object.keys(t).join(", ") + "}" : l) + "). If you meant to render a collection of children, use an array instead."
      );
    }
    return i;
  }
  function ki(t, l, e) {
    if (t == null) return t;
    var a = [], n = 0;
    return on(t, a, "", "", function(u) {
      return l.call(e, u, n++);
    }), a;
  }
  function _p(t) {
    if (t._status === -1) {
      var l = t._result, e = l();
      e.then(
        function(a) {
          (t._status === 0 || t._status === -1) && (t._status = 1, t._result = a, e.status === void 0 && (e.status = "fulfilled", e.value = a));
        },
        function(a) {
          (t._status === 0 || t._status === -1) && (t._status = 2, t._result = a, e.status === void 0 && (e.status = "rejected", e.reason = a));
        }
      ), t._status === -1 && (t._status = 0, t._result = e);
    }
    if (t._status === 1) return t._result.default;
    throw t._result;
  }
  var Lr = typeof reportError == "function" ? reportError : function(t) {
    if (typeof window == "object" && typeof window.ErrorEvent == "function") {
      var l = new window.ErrorEvent("error", {
        bubbles: !0,
        cancelable: !0,
        message: typeof t == "object" && t !== null && typeof t.message == "string" ? String(t.message) : String(t),
        error: t
      });
      if (!window.dispatchEvent(l)) return;
    } else if (typeof process == "object" && typeof process.emit == "function") {
      process.emit("uncaughtException", t);
      return;
    }
    console.error(t);
  };
  function Kr(t) {
    var l = it.T, e = {};
    e.types = l !== null ? l.types : null, it.T = e;
    try {
      var a = t(), n = it.S;
      n !== null && n(e, a), typeof a == "object" && a !== null && typeof a.then == "function" && a.then(Vf, Lr);
    } catch (u) {
      Lr(u);
    } finally {
      l !== null && e.types !== null && (l.types = e.types), it.T = l;
    }
  }
  function Jr(t) {
    var l = it.T;
    if (l !== null) {
      var e = l.types;
      e === null ? l.types = [t] : e.indexOf(t) === -1 && e.push(t);
    } else Kr(Jr.bind(null, t));
  }
  var Ap = {
    map: ki,
    forEach: function(t, l, e) {
      ki(
        t,
        function() {
          l.apply(this, arguments);
        },
        e
      );
    },
    count: function(t) {
      var l = 0;
      return ki(t, function() {
        l++;
      }), l;
    },
    toArray: function(t) {
      return ki(t, function(l) {
        return l;
      }) || [];
    },
    only: function(t) {
      if (!Wf(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  Y.Activity = Tp;
  Y.Children = Ap;
  Y.Component = sn;
  Y.Fragment = mp;
  Y.Profiler = vp;
  Y.PureComponent = Kf;
  Y.StrictMode = hp;
  Y.Suspense = bp;
  Y.ViewTransition = Np;
  Y.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = it;
  Y.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return it.H.useMemoCache(t);
    }
  };
  Y.addTransitionType = Jr;
  Y.cache = function(t) {
    return function() {
      return t.apply(null, arguments);
    };
  };
  Y.cacheSignal = function() {
    return null;
  };
  Y.cloneElement = function(t, l, e) {
    if (t == null)
      throw Error(
        "The argument must be a React element, but you passed " + t + "."
      );
    var a = Xr({}, t.props), n = t.key;
    if (l != null)
      for (u in l.key !== void 0 && (n = "" + l.key), l)
        !Zr.call(l, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && l.ref === void 0 || (a[u] = l[u]);
    var u = arguments.length - 2;
    if (u === 1) a.children = e;
    else if (1 < u) {
      for (var i = Array(u), c = 0; c < u; c++)
        i[c] = arguments[c + 2];
      a.children = i;
    }
    return $f(t.type, n, a);
  };
  Y.createContext = function(t) {
    return t = {
      $$typeof: gp,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: yp,
      _context: t
    }, t;
  };
  Y.createElement = function(t, l, e) {
    var a, n = {}, u = null;
    if (l != null)
      for (a in l.key !== void 0 && (u = "" + l.key), l)
        Zr.call(l, a) && a !== "key" && a !== "__self" && a !== "__source" && (n[a] = l[a]);
    var i = arguments.length - 2;
    if (i === 1) n.children = e;
    else if (1 < i) {
      for (var c = Array(i), f = 0; f < i; f++)
        c[f] = arguments[f + 2];
      n.children = c;
    }
    if (t && t.defaultProps)
      for (a in i = t.defaultProps, i)
        n[a] === void 0 && (n[a] = i[a]);
    return $f(t, u, n);
  };
  Y.createRef = function() {
    return { current: null };
  };
  Y.forwardRef = function(t) {
    return { $$typeof: pp, render: t };
  };
  Y.isValidElement = Wf;
  Y.lazy = function(t) {
    return {
      $$typeof: Gr,
      _payload: { _status: -1, _result: t },
      _init: _p
    };
  };
  Y.memo = function(t, l) {
    return {
      $$typeof: Sp,
      type: t,
      compare: l === void 0 ? null : l
    };
  };
  Y.startTransition = Kr;
  Y.unstable_useCacheRefresh = function() {
    return it.H.useCacheRefresh();
  };
  Y.use = function(t) {
    return it.H.use(t);
  };
  Y.useActionState = function(t, l, e) {
    return it.H.useActionState(t, l, e);
  };
  Y.useCallback = function(t, l) {
    return it.H.useCallback(t, l);
  };
  Y.useContext = function(t) {
    return it.H.useContext(t);
  };
  Y.useDebugValue = function() {
  };
  Y.useDeferredValue = function(t, l) {
    return it.H.useDeferredValue(t, l);
  };
  Y.useEffect = function(t, l) {
    return it.H.useEffect(t, l);
  };
  Y.useEffectEvent = function(t) {
    return it.H.useEffectEvent(t);
  };
  Y.useId = function() {
    return it.H.useId();
  };
  Y.useImperativeHandle = function(t, l, e) {
    return it.H.useImperativeHandle(t, l, e);
  };
  Y.useInsertionEffect = function(t, l) {
    return it.H.useInsertionEffect(t, l);
  };
  Y.useLayoutEffect = function(t, l) {
    return it.H.useLayoutEffect(t, l);
  };
  Y.useMemo = function(t, l) {
    return it.H.useMemo(t, l);
  };
  Y.useOptimistic = function(t, l) {
    return it.H.useOptimistic(t, l);
  };
  Y.useReducer = function(t, l, e) {
    return it.H.useReducer(t, l, e);
  };
  Y.useRef = function(t) {
    return it.H.useRef(t);
  };
  Y.useState = function(t) {
    return it.H.useState(t);
  };
  Y.useSyncExternalStore = function(t, l, e) {
    return it.H.useSyncExternalStore(
      t,
      l,
      e
    );
  };
  Y.useTransition = function() {
    return it.H.useTransition();
  };
  Y.version = "19.3.1";
});

// node_modules/react/index.js
var Jt = Gl((Q2, Wr) => {
  "use strict";
  Wr.exports = $r();
});

// node_modules/react-dom/cjs/react-dom.production.js
var Pr = Gl((jt) => {
  "use strict";
  var Cp = Jt();
  function Ir(t) {
    var l = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      l += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var e = 2; e < arguments.length; e++)
        l += "&args[]=" + encodeURIComponent(arguments[e]);
    }
    return "Minified React error #" + t + "; visit " + l + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function Be() {
  }
  var $t = {
    d: {
      f: Be,
      r: function() {
        throw Error(Ir(522));
      },
      D: Be,
      C: Be,
      L: Be,
      m: Be,
      X: Be,
      S: Be,
      M: Be
    },
    p: 0,
    findDOMNode: null
  }, Dp = /* @__PURE__ */ Symbol.for("react.portal"), Mp = /* @__PURE__ */ Symbol.for("react.recoverable"), Fr = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function Bp(t, l, e) {
    var a = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: Dp,
      key: a == null ? null : a === Fr ? Fr : "" + a,
      children: t,
      containerInfo: l,
      implementation: e
    };
  }
  var Tu = Cp.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function Li(t, l) {
    if (t === "font") return "";
    if (typeof l == "string")
      return l === "use-credentials" ? l : "";
  }
  jt.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = $t;
  jt.browser = function(t) {
    return { $$typeof: Mp, _reason: t };
  };
  jt.createPortal = function(t, l) {
    var e = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!l || l.nodeType !== 1 && l.nodeType !== 9 && l.nodeType !== 11)
      throw Error(Ir(299));
    return Bp(t, l, null, e);
  };
  jt.flushSync = function(t) {
    var l = Tu.T, e = $t.p;
    try {
      if (Tu.T = null, $t.p = 2, t) return t();
    } finally {
      Tu.T = l, $t.p = e, $t.d.f();
    }
  };
  jt.preconnect = function(t, l) {
    typeof t == "string" && (l ? (l = l.crossOrigin, l = typeof l == "string" ? l === "use-credentials" ? l : "" : void 0) : l = null, $t.d.C(t, l));
  };
  jt.prefetchDNS = function(t) {
    typeof t == "string" && $t.d.D(t);
  };
  jt.preinit = function(t, l) {
    if (typeof t == "string" && l && typeof l.as == "string") {
      var e = l.as, a = Li(e, l.crossOrigin), n = typeof l.integrity == "string" ? l.integrity : void 0, u = typeof l.fetchPriority == "string" ? l.fetchPriority : void 0;
      e === "style" ? $t.d.S(
        t,
        typeof l.precedence == "string" ? l.precedence : void 0,
        {
          crossOrigin: a,
          integrity: n,
          fetchPriority: u
        }
      ) : e === "script" && $t.d.X(t, {
        crossOrigin: a,
        integrity: n,
        fetchPriority: u,
        nonce: typeof l.nonce == "string" ? l.nonce : void 0
      });
    }
  };
  jt.preinitModule = function(t, l) {
    if (typeof t == "string")
      if (typeof l == "object" && l !== null) {
        if (l.as == null || l.as === "script") {
          var e = Li(
            l.as,
            l.crossOrigin
          );
          $t.d.M(t, {
            crossOrigin: e,
            integrity: typeof l.integrity == "string" ? l.integrity : void 0,
            nonce: typeof l.nonce == "string" ? l.nonce : void 0,
            fetchPriority: typeof l.fetchPriority == "string" ? l.fetchPriority : void 0
          });
        }
      } else l == null && $t.d.M(t);
  };
  jt.preload = function(t, l) {
    if (typeof t == "string" && typeof l == "object" && l !== null && typeof l.as == "string") {
      var e = l.as, a = Li(e, l.crossOrigin);
      $t.d.L(t, e, {
        crossOrigin: a,
        integrity: typeof l.integrity == "string" ? l.integrity : void 0,
        nonce: typeof l.nonce == "string" ? l.nonce : void 0,
        type: typeof l.type == "string" ? l.type : void 0,
        fetchPriority: typeof l.fetchPriority == "string" ? l.fetchPriority : void 0,
        referrerPolicy: typeof l.referrerPolicy == "string" ? l.referrerPolicy : void 0,
        imageSrcSet: typeof l.imageSrcSet == "string" ? l.imageSrcSet : void 0,
        imageSizes: typeof l.imageSizes == "string" ? l.imageSizes : void 0,
        media: typeof l.media == "string" ? l.media : void 0
      });
    }
  };
  jt.preloadModule = function(t, l) {
    if (typeof t == "string")
      if (l) {
        var e = Li(l.as, l.crossOrigin);
        $t.d.m(t, {
          as: typeof l.as == "string" && l.as !== "script" ? l.as : void 0,
          crossOrigin: e,
          integrity: typeof l.integrity == "string" ? l.integrity : void 0,
          nonce: typeof l.nonce == "string" ? l.nonce : void 0,
          fetchPriority: typeof l.fetchPriority == "string" ? l.fetchPriority : void 0
        });
      } else $t.d.m(t);
  };
  jt.requestFormReset = function(t) {
    $t.d.r(t);
  };
  jt.unstable_batchedUpdates = function(t, l) {
    return t(l);
  };
  jt.useFormState = function(t, l, e) {
    return Tu.H.useFormState(t, l, e);
  };
  jt.useFormStatus = function() {
    return Tu.H.useHostTransitionStatus();
  };
  jt.version = "19.3.1";
});

// node_modules/react-dom/index.js
var Gi = Gl((Z2, lm) => {
  "use strict";
  function tm() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(tm);
      } catch (t) {
        console.error(t);
      }
  }
  tm(), lm.exports = Pr();
});

// node_modules/scheduler/cjs/scheduler.production.js
var dm = Gl((mt) => {
  "use strict";
  function If(t, l) {
    var e = t.length;
    t.push(l);
    t: for (; 0 < e; ) {
      var a = e - 1 >>> 1, n = t[a];
      if (0 < ji(n, l))
        t[a] = l, t[e] = n, e = a;
      else break t;
    }
  }
  function jl(t) {
    return t.length === 0 ? null : t[0];
  }
  function Qi(t) {
    if (t.length === 0) return null;
    var l = t[0], e = t.pop();
    if (e !== l) {
      t[0] = e;
      t: for (var a = 0, n = t.length, u = n >>> 1; a < u; ) {
        var i = 2 * (a + 1) - 1, c = t[i], f = i + 1, o = t[f];
        if (0 > ji(c, e))
          f < n && 0 > ji(o, c) ? (t[a] = o, t[f] = e, a = f) : (t[a] = c, t[i] = e, a = i);
        else if (f < n && 0 > ji(o, e))
          t[a] = o, t[f] = e, a = f;
        else break t;
      }
    }
    return l;
  }
  function ji(t, l) {
    var e = t.sortIndex - l.sortIndex;
    return e !== 0 ? e : t.id - l.id;
  }
  mt.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? (em = performance, mt.unstable_now = function() {
    return em.now();
  }) : (Ff = Date, am = Ff.now(), mt.unstable_now = function() {
    return Ff.now() - am;
  });
  var em, Ff, am, se = [], Ue = [], Up = 1, bl = null, Xt = 3, Pf = !1, Nu = !1, Eu = !1, to = !1, im = typeof setTimeout == "function" ? setTimeout : null, cm = typeof clearTimeout == "function" ? clearTimeout : null, nm = typeof setImmediate < "u" ? setImmediate : null;
  function Xi(t) {
    for (var l = jl(Ue); l !== null; ) {
      if (l.callback === null) Qi(Ue);
      else if (l.startTime <= t)
        Qi(Ue), l.sortIndex = l.expirationTime, If(se, l);
      else break;
      l = jl(Ue);
    }
  }
  function lo(t) {
    if (Eu = !1, Xi(t), !Nu)
      if (jl(se) !== null)
        Nu = !0, dn || (dn = !0, wu());
      else {
        var l = jl(Ue);
        l !== null && eo(lo, l.startTime - t);
      }
  }
  var dn = !1, zu = -1, fm = 5, om = -1;
  function sm() {
    return to ? !0 : !(mt.unstable_now() - om < fm);
  }
  function um() {
    if (to = !1, dn) {
      var t = mt.unstable_now();
      om = t;
      var l = !0;
      try {
        t: {
          Nu = !1, Eu && (Eu = !1, cm(zu), zu = -1), Pf = !0;
          var e = Xt;
          try {
            l: {
              for (Xi(t), bl = jl(se); bl !== null && !(bl.expirationTime > t && sm()); ) {
                var a = bl.callback;
                if (typeof a == "function") {
                  bl.callback = null, Xt = bl.priorityLevel;
                  var n = a(
                    bl.expirationTime <= t
                  );
                  if (t = mt.unstable_now(), typeof n == "function") {
                    bl.callback = n, Xi(t), l = !0;
                    break l;
                  }
                  bl === jl(se) && Qi(se), Xi(t);
                } else Qi(se);
                bl = jl(se);
              }
              if (bl !== null) l = !0;
              else {
                var u = jl(Ue);
                u !== null && eo(
                  lo,
                  u.startTime - t
                ), l = !1;
              }
            }
            break t;
          } finally {
            bl = null, Xt = e, Pf = !1;
          }
          l = void 0;
        }
      } finally {
        l ? wu() : dn = !1;
      }
    }
  }
  var wu;
  typeof nm == "function" ? wu = function() {
    nm(um);
  } : wu = function() {
    im(um, 0);
  };
  var K2, J2;
  function eo(t, l) {
    zu = im(function() {
      t(mt.unstable_now());
    }, l);
  }
  mt.unstable_IdlePriority = 5;
  mt.unstable_ImmediatePriority = 1;
  mt.unstable_LowPriority = 4;
  mt.unstable_NormalPriority = 3;
  mt.unstable_Profiling = null;
  mt.unstable_UserBlockingPriority = 2;
  mt.unstable_cancelCallback = function(t) {
    t.callback = null;
  };
  mt.unstable_forceFrameRate = function(t) {
    0 > t || 125 < t ? console.error(
      "forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"
    ) : fm = 0 < t ? Math.floor(1e3 / t) : 5;
  };
  mt.unstable_getCurrentPriorityLevel = function() {
    return Xt;
  };
  mt.unstable_next = function(t) {
    switch (Xt) {
      case 1:
      case 2:
      case 3:
        var l = 3;
        break;
      default:
        l = Xt;
    }
    var e = Xt;
    Xt = l;
    try {
      return t();
    } finally {
      Xt = e;
    }
  };
  mt.unstable_requestPaint = function() {
    to = !0;
  };
  mt.unstable_runWithPriority = function(t, l) {
    switch (t) {
      case 1:
      case 2:
      case 3:
      case 4:
      case 5:
        break;
      default:
        t = 3;
    }
    var e = Xt;
    Xt = t;
    try {
      return l();
    } finally {
      Xt = e;
    }
  };
  mt.unstable_scheduleCallback = function(t, l, e) {
    var a = mt.unstable_now();
    switch (typeof e == "object" && e !== null ? (e = e.delay, e = typeof e == "number" && 0 < e ? a + e : a) : e = a, t) {
      case 1:
        var n = -1;
        break;
      case 2:
        n = 250;
        break;
      case 5:
        n = 1073741823;
        break;
      case 4:
        n = 1e4;
        break;
      default:
        n = 5e3;
    }
    return n = e + n, t = {
      id: Up++,
      callback: l,
      priorityLevel: t,
      startTime: e,
      expirationTime: n,
      sortIndex: -1
    }, e > a ? (t.sortIndex = e, If(Ue, t), jl(se) === null && t === jl(Ue) && (Eu ? (cm(zu), zu = -1) : Eu = !0, eo(lo, e - a))) : (t.sortIndex = n, If(se, t), Nu || Pf || (Nu = !0, dn || (dn = !0, wu()))), t;
  };
  mt.unstable_shouldYield = sm;
  mt.unstable_wrapCallback = function(t) {
    var l = Xt;
    return function() {
      var e = Xt;
      Xt = l;
      try {
        return t.apply(this, arguments);
      } finally {
        Xt = e;
      }
    };
  };
});

// node_modules/scheduler/index.js
var mm = Gl((W2, rm) => {
  "use strict";
  rm.exports = dm();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var Py = Gl((Of) => {
  "use strict";
  var _t = mm(), I0 = Jt(), Rp = Gi();
  function S(t) {
    var l = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      l += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var e = 2; e < arguments.length; e++)
        l += "&args[]=" + encodeURIComponent(arguments[e]);
    }
    return "Minified React error #" + t + "; visit " + l + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function P0(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function ri(t) {
    for (var l = t, e = l; e && !e.alternate; )
      l = e, (l.flags & 4098) !== 0 && (t = l.return), e = l.return;
    for (; l.return; ) l = l.return;
    return l.tag === 3 ? t : null;
  }
  function th(t) {
    if (t.tag === 13) {
      var l = t.memoizedState;
      if (l === null && (t = t.alternate, t !== null && (l = t.memoizedState)), l !== null) return l.dehydrated;
    }
    return null;
  }
  function lh(t) {
    if (t.tag === 31) {
      var l = t.memoizedState;
      if (l === null && (t = t.alternate, t !== null && (l = t.memoizedState)), l !== null) return l.dehydrated;
    }
    return null;
  }
  function hm(t) {
    if (ri(t) !== t)
      throw Error(S(188));
  }
  function Hp(t) {
    var l = t.alternate;
    if (!l) {
      if (l = ri(t), l === null) throw Error(S(188));
      return l !== t ? null : t;
    }
    for (var e = t, a = l; ; ) {
      var n = e.return;
      if (n === null) break;
      var u = n.alternate;
      if (u === null) {
        if (a = n.return, a !== null) {
          e = a;
          continue;
        }
        break;
      }
      if (n.child === u.child) {
        for (u = n.child; u; ) {
          if (u === e) return hm(n), t;
          if (u === a) return hm(n), l;
          u = u.sibling;
        }
        throw Error(S(188));
      }
      if (e.return !== a.return) e = n, a = u;
      else {
        for (var i = !1, c = n.child; c; ) {
          if (c === e) {
            i = !0, e = n, a = u;
            break;
          }
          if (c === a) {
            i = !0, a = n, e = u;
            break;
          }
          c = c.sibling;
        }
        if (!i) {
          for (c = u.child; c; ) {
            if (c === e) {
              i = !0, e = u, a = n;
              break;
            }
            if (c === a) {
              i = !0, a = u, e = n;
              break;
            }
            c = c.sibling;
          }
          if (!i) throw Error(S(189));
        }
      }
      if (e.alternate !== a) throw Error(S(190));
    }
    if (e.tag !== 3) throw Error(S(188));
    return e.stateNode.current === e ? t : l;
  }
  function eh(t) {
    var l = t.tag;
    if (l === 5 || l === 26 || l === 27 || l === 6) return t;
    for (t = t.child; t !== null; ) {
      if (l = eh(t), l !== null) return l;
      t = t.sibling;
    }
    return null;
  }
  function ul(t, l, e, a, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && e(t, a, n, u) || (t.tag !== 22 || t.memoizedState === null) && (l || t.tag !== 5 && t.tag !== 27) && ul(
        t.child,
        l,
        e,
        a,
        n,
        u
      ))
        return !0;
      t = t.sibling;
    }
    return !1;
  }
  function Za(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function vm(t) {
    var l = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (l = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return l;
  }
  function ah(t) {
    var l = [null, null], e = Za(t);
    return e === null || nh(
      l,
      t,
      e.child,
      { foundSelf: !1 }
    ), l;
  }
  function nh(t, l, e, a) {
    for (; e !== null; ) {
      if (e === l) a.foundSelf = !0;
      else if (e.tag === 5 || e.tag === 27 || e.tag === 6) {
        if (a.foundSelf) return t[1] = e, !0;
        t[0] = e;
      } else if ((e.tag !== 22 || e.memoizedState === null) && nh(
        t,
        l,
        e.child,
        a
      ))
        return !0;
      e = e.sibling;
    }
    return !1;
  }
  function Ot(t) {
    switch (t.tag) {
      case 5:
      case 27:
      case 6:
        return t.stateNode;
      case 3:
        return t.stateNode.containerInfo;
      default:
        throw Error(S(559));
    }
  }
  var pn = null, Ho = null;
  function qp(t, l, e) {
    return t === e ? !0 : t === l ? (pn = t, !0) : !1;
  }
  function xp(t, l, e) {
    return t === e ? (Ho = t, !1) : t === l ? (Ho !== null && (pn = t), !0) : !1;
  }
  function ym(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function qo(t, l, e) {
    for (var a = 0, n = t; n; n = e(n)) a++;
    n = 0;
    for (var u = l; u; u = e(u)) n++;
    for (; 0 < a - n; ) t = e(t), a--;
    for (; 0 < n - a; ) l = e(l), n--;
    for (; a--; ) {
      if (t === l || l !== null && t === l.alternate)
        return t;
      t = e(t), l = e(l);
    }
    return null;
  }
  var at = Object.assign, Yp = /* @__PURE__ */ Symbol.for("react.element"), Vi = /* @__PURE__ */ Symbol.for("react.transitional.element"), Bu = /* @__PURE__ */ Symbol.for("react.portal"), bn = /* @__PURE__ */ Symbol.for("react.fragment"), uh = /* @__PURE__ */ Symbol.for("react.strict_mode"), xo = /* @__PURE__ */ Symbol.for("react.profiler"), ih = /* @__PURE__ */ Symbol.for("react.consumer"), Jl = /* @__PURE__ */ Symbol.for("react.context"), Zs = /* @__PURE__ */ Symbol.for("react.forward_ref"), Yo = /* @__PURE__ */ Symbol.for("react.suspense"), ko = /* @__PURE__ */ Symbol.for("react.suspense_list"), Ks = /* @__PURE__ */ Symbol.for("react.memo"), xe = /* @__PURE__ */ Symbol.for("react.lazy"), Lo = /* @__PURE__ */ Symbol.for("react.activity"), kp = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), Lp = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Go = /* @__PURE__ */ Symbol.for("react.view_transition"), Gp = /* @__PURE__ */ Symbol.for("react.recoverable"), gm = Symbol.iterator;
  function Ou(t) {
    return t === null || typeof t != "object" ? null : (t = gm && t[gm] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var jp = /* @__PURE__ */ Symbol.for("react.client.reference");
  function jo(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === jp ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case bn:
        return "Fragment";
      case xo:
        return "Profiler";
      case uh:
        return "StrictMode";
      case Yo:
        return "Suspense";
      case ko:
        return "SuspenseList";
      case Lo:
        return "Activity";
      case Go:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case Bu:
          return "Portal";
        case Jl:
          return t.displayName || "Context";
        case ih:
          return (t._context.displayName || "Context") + ".Consumer";
        case Zs:
          var l = t.render;
          return t = t.displayName, t || (t = l.displayName || l.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case Ks:
          return l = t.displayName || null, l !== null ? l : jo(t.type) || "Memo";
        case xe:
          l = t._payload, t = t._init;
          try {
            return jo(t(l));
          } catch {
          }
      }
    return null;
  }
  var Uu = Array.isArray, H = I0.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, W = Rp.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, Ua = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, Xo = [], Sn = -1;
  function le(t) {
    return { current: t };
  }
  function xt(t) {
    0 > Sn || (t.current = Xo[Sn], Xo[Sn] = null, Sn--);
  }
  function ot(t, l) {
    Sn++, Xo[Sn] = t.current, t.current = l;
  }
  var Il = le(null), Wu = le(null), Ze = le(null), Mc = le(null);
  function Bc(t, l) {
    switch (ot(Ze, l), ot(Wu, t), ot(Il, null), l.nodeType) {
      case 9:
      case 11:
        t = (t = l.documentElement) && (t = t.namespaceURI) ? M0(t) : 0;
        break;
      default:
        if (t = l.tagName, l = l.namespaceURI)
          l = M0(l), t = Ay(l, t);
        else
          switch (t) {
            case "svg":
              t = 1;
              break;
            case "math":
              t = 2;
              break;
            default:
              t = 0;
          }
    }
    xt(Il), ot(Il, t);
  }
  function Ln() {
    xt(Il), xt(Wu), xt(Ze);
  }
  function Qo(t) {
    var l = t.memoizedState;
    l !== null && (Wn._currentValue = l.memoizedState, ot(Mc, t)), l = Il.current;
    var e = Ay(l, t.type);
    l !== e && (ot(Wu, t), ot(Il, e));
  }
  function Uc(t) {
    Wu.current === t && (xt(Il), xt(Wu)), Mc.current === t && (xt(Mc), Wn._currentValue = Ua);
  }
  var ao, pm;
  function He(t) {
    if (ao === void 0)
      try {
        throw Error();
      } catch (e) {
        var l = e.stack.trim().match(/\n( *(at )?)/);
        ao = l && l[1] || "", pm = -1 < e.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < e.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + ao + t + pm;
  }
  var no = !1;
  function uo(t, l) {
    if (!t || no) return "";
    no = !0;
    var e = Error.prepareStackTrace;
    Error.prepareStackTrace = void 0;
    try {
      var a = {
        DetermineComponentFrameRoot: function() {
          try {
            if (l) {
              var y = function() {
                throw Error();
              };
              if (Object.defineProperty(y.prototype, "props", {
                set: function() {
                  throw Error();
                }
              }), typeof Reflect == "object" && Reflect.construct) {
                try {
                  Reflect.construct(y, []);
                } catch (p) {
                  var r = p;
                }
                Reflect.construct(t, [], y);
              } else {
                try {
                  y.call();
                } catch (p) {
                  r = p;
                }
                y = !1;
                try {
                  var h = Object.getOwnPropertyDescriptor(
                    t.prototype,
                    "props"
                  );
                  Object.defineProperty(t.prototype, "props", {
                    configurable: !0,
                    set: function() {
                      throw Error();
                    }
                  }), y = !0, new t();
                } finally {
                  y && (h !== void 0 ? Object.defineProperty(t.prototype, "props", h) : delete t.prototype.props);
                }
              }
            } else {
              try {
                throw Error();
              } catch (p) {
                r = p;
              }
              (y = t()) && typeof y.catch == "function" && y.catch(function() {
              });
            }
          } catch (p) {
            if (p && r && typeof p.stack == "string")
              return [p.stack, r.stack];
          }
          return [null, null];
        }
      };
      a.DetermineComponentFrameRoot.displayName = "DetermineComponentFrameRoot";
      var n = Object.getOwnPropertyDescriptor(
        a.DetermineComponentFrameRoot,
        "name"
      );
      n && n.configurable && Object.defineProperty(
        a.DetermineComponentFrameRoot,
        "name",
        { value: "DetermineComponentFrameRoot" }
      );
      var u = a.DetermineComponentFrameRoot(), i = u[0], c = u[1];
      if (i && c) {
        var f = i.split(`
`), o = c.split(`
`);
        for (n = a = 0; a < f.length && !f[a].includes("DetermineComponentFrameRoot"); )
          a++;
        for (; n < o.length && !o[n].includes(
          "DetermineComponentFrameRoot"
        ); )
          n++;
        if (a === f.length || n === o.length)
          for (a = f.length - 1, n = o.length - 1; 1 <= a && 0 <= n && f[a] !== o[n]; )
            n--;
        for (; 1 <= a && 0 <= n; a--, n--)
          if (f[a] !== o[n]) {
            if (a !== 1 || n !== 1)
              do
                if (a--, n--, 0 > n || f[a] !== o[n]) {
                  var d = `
` + f[a].replace(" at new ", " at ");
                  return t.displayName && d.includes("<anonymous>") && (d = d.replace("<anonymous>", t.displayName)), d;
                }
              while (1 <= a && 0 <= n);
            break;
          }
      }
    } finally {
      no = !1, Error.prepareStackTrace = e;
    }
    return (e = t ? t.displayName || t.name : "") ? He(e) : "";
  }
  function Xp(t, l) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return He(t.type);
      case 16:
        return He("Lazy");
      case 13:
        return t.child !== l && l !== null ? He("Suspense Fallback") : He("Suspense");
      case 19:
        return He("SuspenseList");
      case 0:
      case 15:
        return uo(t.type, !1);
      case 11:
        return uo(t.type.render, !1);
      case 1:
        return uo(t.type, !0);
      case 31:
        return He("Activity");
      case 30:
        return He("ViewTransition");
      default:
        return "";
    }
  }
  function bm(t) {
    try {
      var l = "", e = null;
      do
        l += Xp(t, e), e = t, t = t.return;
      while (t);
      return l;
    } catch (a) {
      return `
Error generating stack: ` + a.message + `
` + a.stack;
    }
  }
  var Vo = Object.prototype.hasOwnProperty, Js = _t.unstable_scheduleCallback, io = _t.unstable_cancelCallback, Qp = _t.unstable_shouldYield, Vp = _t.unstable_requestPaint, rl = _t.unstable_now, Zp = _t.unstable_getCurrentPriorityLevel, ch = _t.unstable_ImmediatePriority, fh = _t.unstable_UserBlockingPriority, Rc = _t.unstable_NormalPriority, Kp = _t.unstable_LowPriority, oh = _t.unstable_IdlePriority, Jp = _t.log, $p = _t.unstable_setDisableYieldValue, mi = null, ml = null;
  function Le(t) {
    if (typeof Jp == "function" && $p(t), ml && typeof ml.setStrictMode == "function")
      try {
        ml.setStrictMode(mi, t);
      } catch {
      }
  }
  var hl = Math.clz32 ? Math.clz32 : Ip, Wp = Math.log, Fp = Math.LN2;
  function Ip(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (Wp(t) / Fp | 0) | 0;
  }
  var Zi = 256, Ki = 262144, Ji = 4194304;
  function Aa(t) {
    var l = t & 42;
    if (l !== 0) return l;
    switch (t & -t) {
      case 1:
        return 1;
      case 2:
        return 2;
      case 4:
        return 4;
      case 8:
        return 8;
      case 16:
        return 16;
      case 32:
        return 32;
      case 64:
        return 64;
      case 128:
        return 128;
      case 256:
      case 512:
      case 1024:
      case 2048:
      case 4096:
      case 8192:
      case 16384:
      case 32768:
      case 65536:
      case 131072:
        return t & -t;
      case 262144:
      case 524288:
      case 1048576:
      case 2097152:
        return t & 3932160;
      case 4194304:
      case 8388608:
      case 16777216:
      case 33554432:
        return t & 62914560;
      case 67108864:
        return 67108864;
      case 134217728:
        return 134217728;
      case 268435456:
        return 268435456;
      case 536870912:
        return 536870912;
      case 1073741824:
        return 0;
      default:
        return t;
    }
  }
  function cf(t, l, e) {
    var a = t.pendingLanes;
    if (a === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var c = a & 134217727;
    return c !== 0 ? (a = c & ~u, a !== 0 ? n = Aa(a) : (i &= c, i !== 0 ? n = Aa(i) : e || (e = c & ~t, e !== 0 && (n = Aa(e))))) : (c = a & ~u, c !== 0 ? n = Aa(c) : i !== 0 ? n = Aa(i) : e || (e = a & ~t, e !== 0 && (n = Aa(e)))), n === 0 ? 0 : l !== 0 && l !== n && (l & u) === 0 && (u = n & -n, e = l & -l, u >= e || u === 32 && (e & 4194048) !== 0) ? l : n;
  }
  function hi(t, l) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & l) === 0;
  }
  function sh(t, l) {
    (l & 8) !== 0 && (l |= l & 32);
    var e = t.entangledLanes;
    if (e !== 0)
      for (t = t.entanglements, e &= l; 0 < e; ) {
        var a = 31 - hl(e), n = 1 << a;
        l |= t[a], e &= ~n;
      }
    return l;
  }
  function Pp(t, l) {
    switch (t) {
      case 1:
      case 2:
      case 4:
      case 8:
      case 64:
        return l + 250;
      case 16:
      case 32:
      case 128:
      case 256:
      case 512:
      case 1024:
      case 2048:
      case 4096:
      case 8192:
      case 16384:
      case 32768:
      case 65536:
      case 131072:
      case 262144:
      case 524288:
      case 1048576:
      case 2097152:
        return l + 5e3;
      case 4194304:
      case 8388608:
      case 16777216:
      case 33554432:
        return -1;
      case 67108864:
      case 134217728:
      case 268435456:
      case 536870912:
      case 1073741824:
        return -1;
      default:
        return -1;
    }
  }
  function dh() {
    var t = Ji;
    return Ji <<= 1, (Ji & 62914560) === 0 && (Ji = 4194304), t;
  }
  function co(t) {
    for (var l = [], e = 0; 31 > e; e++) l.push(t);
    return l;
  }
  function vi(t, l) {
    t.pendingLanes |= l, l !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function t1(t, l, e, a, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = e, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= e, t.entangledLanes &= e, t.errorRecoveryDisabledLanes &= e, t.shellSuspendCounter = 0;
    var c = t.entanglements, f = t.expirationTimes, o = t.hiddenUpdates;
    for (e = i & ~e; 0 < e; ) {
      var d = 31 - hl(e), y = 1 << d;
      c[d] = 0, f[d] = -1;
      var r = o[d];
      if (r !== null)
        for (o[d] = null, d = 0; d < r.length; d++) {
          var h = r[d];
          h !== null && (h.lane &= -536870913);
        }
      e &= ~y;
    }
    a !== 0 && rh(t, a, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~l));
  }
  function rh(t, l, e) {
    t.pendingLanes |= l, t.suspendedLanes &= ~l;
    var a = 31 - hl(l);
    t.entangledLanes |= l, t.entanglements[a] = t.entanglements[a] | 1073741824 | e & 261930;
  }
  function mh(t, l) {
    var e = t.entangledLanes |= l;
    for (t = t.entanglements; e; ) {
      var a = 31 - hl(e), n = 1 << a;
      n & l | t[a] & l && (t[a] |= l), e &= ~n;
    }
  }
  function hh(t, l) {
    var e = l & -l;
    return e = (e & 42) !== 0 ? 1 : $s(e), (e & (t.suspendedLanes | l)) !== 0 ? 0 : e;
  }
  function $s(t) {
    switch (t) {
      case 2:
        t = 1;
        break;
      case 8:
        t = 4;
        break;
      case 32:
        t = 16;
        break;
      case 256:
      case 512:
      case 1024:
      case 2048:
      case 4096:
      case 8192:
      case 16384:
      case 32768:
      case 65536:
      case 131072:
      case 262144:
      case 524288:
      case 1048576:
      case 2097152:
      case 4194304:
      case 8388608:
      case 16777216:
      case 33554432:
        t = 128;
        break;
      case 268435456:
        t = 134217728;
        break;
      default:
        t = 0;
    }
    return t;
  }
  function Ws(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function vh() {
    var t = W.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : Wy(t.type));
  }
  function Sm(t, l) {
    var e = W.p;
    try {
      return W.p = t, l();
    } finally {
      W.p = e;
    }
  }
  var Ee = Math.random().toString(36).slice(2), Ht = "__reactFiber$" + Ee, il = "__reactProps$" + Ee, Pn = "__reactContainer$" + Ee, Tm = "__reactEvents$" + Ee, l1 = "__reactListeners$" + Ee, e1 = "__reactHandles$" + Ee, Nm = "__reactResources$" + Ee, yi = "__reactMarker$" + Ee, Hc = "__reactLoad$" + Ee;
  function ff(t) {
    delete t[Ht], delete t[il], delete t[l1], delete t[e1];
  }
  function Ma(t) {
    var l;
    if (l = t[Ht]) return l;
    for (var e = t.parentNode; e; ) {
      if (l = e[Pn] || e[Ht]) {
        if (e = l.alternate, l.child !== null || e !== null && e.child !== null)
          for (t = k0(t); t !== null; ) {
            if (e = t[Ht]) return e;
            t = k0(t);
          }
        return l;
      }
      t = e, e = t.parentNode;
    }
    return null;
  }
  function tu(t) {
    if (t = t[Ht] || t[Pn]) {
      var l = t.tag;
      if (l === 5 || l === 6 || l === 13 || l === 31 || l === 26 || l === 27 || l === 3)
        return t;
    }
    return null;
  }
  function Ru(t) {
    var l = t.tag;
    if (l === 5 || l === 26 || l === 27 || l === 6) return t.stateNode;
    throw Error(S(33));
  }
  function Dn(t) {
    var l = t[Nm];
    return l || (l = t[Nm] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), l;
  }
  function Mt(t) {
    t[yi] = !0;
  }
  function yh(t) {
    t[Hc] = void 0;
  }
  var gh = /* @__PURE__ */ new Set(), ph = {};
  function Ka(t, l) {
    Gn(t, l), Gn(t + "Capture", l);
  }
  function Gn(t, l) {
    for (ph[t] = l, t = 0; t < l.length; t++)
      gh.add(l[t]);
  }
  var a1 = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), Em = {}, zm = {};
  function n1(t) {
    return Vo.call(zm, t) ? !0 : Vo.call(Em, t) ? !1 : a1.test(t) ? zm[t] = !0 : (Em[t] = !0, !1);
  }
  var J = !1;
  function wm() {
    var t = J;
    return J = !1, t;
  }
  function rc(t, l, e) {
    if (n1(l))
      if (e === null) t.removeAttribute(l);
      else {
        switch (typeof e) {
          case "undefined":
          case "function":
          case "symbol":
            t.removeAttribute(l);
            return;
          case "boolean":
            var a = l.toLowerCase().slice(0, 5);
            if (a !== "data-" && a !== "aria-") {
              t.removeAttribute(l);
              return;
            }
        }
        t.setAttribute(l, e);
      }
  }
  function $i(t, l, e) {
    if (e === null) t.removeAttribute(l);
    else {
      switch (typeof e) {
        case "undefined":
        case "function":
        case "symbol":
        case "boolean":
          t.removeAttribute(l);
          return;
      }
      t.setAttribute(l, e);
    }
  }
  function de(t, l, e, a) {
    if (a === null) t.removeAttribute(e);
    else {
      switch (typeof a) {
        case "undefined":
        case "function":
        case "symbol":
        case "boolean":
          t.removeAttribute(e);
          return;
      }
      t.setAttributeNS(l, e, a);
    }
  }
  function fl(t) {
    switch (typeof t) {
      case "bigint":
      case "boolean":
      case "number":
      case "string":
      case "undefined":
        return t;
      case "object":
        return t;
      default:
        return "";
    }
  }
  function bh(t) {
    var l = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (l === "checkbox" || l === "radio");
  }
  function u1(t, l, e) {
    var a = Object.getOwnPropertyDescriptor(
      t.constructor.prototype,
      l
    );
    if (!t.hasOwnProperty(l) && typeof a < "u" && typeof a.get == "function" && typeof a.set == "function") {
      var n = a.get, u = a.set;
      return Object.defineProperty(t, l, {
        configurable: !0,
        get: function() {
          return n.call(this);
        },
        set: function(i) {
          e = "" + i, u.call(this, i);
        }
      }), Object.defineProperty(t, l, {
        enumerable: a.enumerable
      }), {
        getValue: function() {
          return e;
        },
        setValue: function(i) {
          e = "" + i;
        },
        stopTracking: function() {
          t._valueTracker = null, delete t[l];
        }
      };
    }
  }
  function Zo(t) {
    if (!t._valueTracker) {
      var l = bh(t) ? "checked" : "value";
      t._valueTracker = u1(
        t,
        l,
        "" + t[l]
      );
    }
  }
  function Sh(t) {
    if (!t) return !1;
    var l = t._valueTracker;
    if (!l) return !0;
    var e = l.getValue(), a = "";
    return t && (a = bh(t) ? t.checked ? "true" : "false" : t.value), t = a, t !== e ? (l.setValue(t), !0) : !1;
  }
  var i1 = /[\n"\\]/g;
  function zl(t) {
    return t.replace(
      i1,
      function(l) {
        return "\\" + l.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function Ko(t, l, e, a, n, u, i, c) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), l != null ? i === "number" ? (l === 0 && t.value === "" || t.value != l) && (t.value = "" + fl(l)) : t.value !== "" + fl(l) && (t.value = "" + fl(l)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), l != null ? i === "number" && t.value == l ? fo(t, fl(t.value)) : fo(t, fl(l)) : e != null ? fo(t, fl(e)) : a != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), c != null && typeof c != "function" && typeof c != "symbol" && typeof c != "boolean" ? t.name = "" + fl(c) : t.removeAttribute("name");
  }
  function Th(t, l, e, a, n, u, i, c) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), l != null || e != null) {
      if (!(u !== "submit" && u !== "reset" || l != null)) {
        Zo(t);
        return;
      }
      e = e != null ? "" + fl(e) : "", l = l != null ? "" + fl(l) : e, c || l === t.value || (t.value = l), t.defaultValue = l;
    }
    a = a ?? n, a = typeof a != "function" && typeof a != "symbol" && !!a, t.checked = c ? t.checked : !!a, t.defaultChecked = !!a, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), Zo(t);
  }
  function fo(t, l) {
    t.defaultValue !== "" + l && (t.defaultValue = "" + l);
  }
  function Mn(t, l, e, a) {
    if (t = t.options, l) {
      l = {};
      for (var n = 0; n < e.length; n++)
        l["$" + e[n]] = !0;
      for (e = 0; e < t.length; e++)
        n = l.hasOwnProperty("$" + t[e].value), t[e].selected !== n && (t[e].selected = n), n && a && (t[e].defaultSelected = !0);
    } else {
      for (e = "" + fl(e), l = null, n = 0; n < t.length; n++) {
        if (t[n].value === e) {
          t[n].selected = !0, a && (t[n].defaultSelected = !0);
          return;
        }
        l !== null || t[n].disabled || (l = t[n]);
      }
      l !== null && (l.selected = !0);
    }
  }
  function Nh(t, l, e) {
    if (l != null && (l = "" + fl(l), l !== t.value && (t.value = l), e == null)) {
      t.defaultValue !== l && (t.defaultValue = l);
      return;
    }
    t.defaultValue = e != null ? "" + fl(e) : "";
  }
  function Eh(t, l, e, a) {
    if (l == null) {
      if (a != null) {
        if (e != null) throw Error(S(92));
        if (Uu(a)) {
          if (1 < a.length) throw Error(S(93));
          a = a[0];
        }
        e = a;
      }
      e == null && (e = ""), l = e;
    }
    e = fl(l), t.defaultValue = e, a = t.textContent, a === e && a !== "" && a !== null && (t.value = a), Zo(t);
  }
  function jn(t, l) {
    if (l) {
      var e = t.firstChild;
      if (e && e === t.lastChild && e.nodeType === 3) {
        e.nodeValue = l;
        return;
      }
    }
    t.textContent = l;
  }
  var c1 = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function Om(t, l, e) {
    var a = l.indexOf("--") === 0;
    e == null || typeof e == "boolean" || e === "" ? a ? t.setProperty(l, "") : l === "float" ? t.cssFloat = "" : t[l] = "" : a ? t.setProperty(l, e) : typeof e != "number" || e === 0 || c1.has(l) ? l === "float" ? t.cssFloat = e : t[l] = ("" + e).trim() : t[l] = e + "px";
  }
  function zh(t, l, e) {
    if (l != null && typeof l != "object")
      throw Error(S(62));
    if (t = t.style, e != null) {
      for (var a in e)
        !e.hasOwnProperty(a) || l != null && l.hasOwnProperty(a) || (a.indexOf("--") === 0 ? t.setProperty(a, "") : a === "float" ? t.cssFloat = "" : t[a] = "", J = !0);
      for (var n in l)
        a = l[n], l.hasOwnProperty(n) && e[n] !== a && (Om(t, n, a), J = !0);
    } else
      for (var u in l)
        l.hasOwnProperty(u) && Om(t, u, l[u]);
  }
  function Fs(t) {
    if (t.indexOf("-") === -1) return !1;
    switch (t) {
      case "annotation-xml":
      case "color-profile":
      case "font-face":
      case "font-face-src":
      case "font-face-uri":
      case "font-face-format":
      case "font-face-name":
      case "missing-glyph":
        return !1;
      default:
        return !0;
    }
  }
  var f1 = /* @__PURE__ */ new Map([
    ["acceptCharset", "accept-charset"],
    ["htmlFor", "for"],
    ["httpEquiv", "http-equiv"],
    ["crossOrigin", "crossorigin"],
    ["accentHeight", "accent-height"],
    ["alignmentBaseline", "alignment-baseline"],
    ["arabicForm", "arabic-form"],
    ["baselineShift", "baseline-shift"],
    ["capHeight", "cap-height"],
    ["clipPath", "clip-path"],
    ["clipRule", "clip-rule"],
    ["colorInterpolation", "color-interpolation"],
    ["colorInterpolationFilters", "color-interpolation-filters"],
    ["colorProfile", "color-profile"],
    ["colorRendering", "color-rendering"],
    ["dominantBaseline", "dominant-baseline"],
    ["enableBackground", "enable-background"],
    ["fillOpacity", "fill-opacity"],
    ["fillRule", "fill-rule"],
    ["floodColor", "flood-color"],
    ["floodOpacity", "flood-opacity"],
    ["fontFamily", "font-family"],
    ["fontSize", "font-size"],
    ["fontSizeAdjust", "font-size-adjust"],
    ["fontStretch", "font-stretch"],
    ["fontStyle", "font-style"],
    ["fontVariant", "font-variant"],
    ["fontWeight", "font-weight"],
    ["glyphName", "glyph-name"],
    ["glyphOrientationHorizontal", "glyph-orientation-horizontal"],
    ["glyphOrientationVertical", "glyph-orientation-vertical"],
    ["horizAdvX", "horiz-adv-x"],
    ["horizOriginX", "horiz-origin-x"],
    ["imageRendering", "image-rendering"],
    ["letterSpacing", "letter-spacing"],
    ["lightingColor", "lighting-color"],
    ["markerEnd", "marker-end"],
    ["markerMid", "marker-mid"],
    ["markerStart", "marker-start"],
    ["maskType", "mask-type"],
    ["overlinePosition", "overline-position"],
    ["overlineThickness", "overline-thickness"],
    ["paintOrder", "paint-order"],
    ["panose-1", "panose-1"],
    ["pointerEvents", "pointer-events"],
    ["renderingIntent", "rendering-intent"],
    ["shapeRendering", "shape-rendering"],
    ["stopColor", "stop-color"],
    ["stopOpacity", "stop-opacity"],
    ["strikethroughPosition", "strikethrough-position"],
    ["strikethroughThickness", "strikethrough-thickness"],
    ["strokeDasharray", "stroke-dasharray"],
    ["strokeDashoffset", "stroke-dashoffset"],
    ["strokeLinecap", "stroke-linecap"],
    ["strokeLinejoin", "stroke-linejoin"],
    ["strokeMiterlimit", "stroke-miterlimit"],
    ["strokeOpacity", "stroke-opacity"],
    ["strokeWidth", "stroke-width"],
    ["textAnchor", "text-anchor"],
    ["textDecoration", "text-decoration"],
    ["textRendering", "text-rendering"],
    ["transformOrigin", "transform-origin"],
    ["underlinePosition", "underline-position"],
    ["underlineThickness", "underline-thickness"],
    ["unicodeBidi", "unicode-bidi"],
    ["unicodeRange", "unicode-range"],
    ["unitsPerEm", "units-per-em"],
    ["vAlphabetic", "v-alphabetic"],
    ["vHanging", "v-hanging"],
    ["vIdeographic", "v-ideographic"],
    ["vMathematical", "v-mathematical"],
    ["vectorEffect", "vector-effect"],
    ["vertAdvY", "vert-adv-y"],
    ["vertOriginX", "vert-origin-x"],
    ["vertOriginY", "vert-origin-y"],
    ["wordSpacing", "word-spacing"],
    ["writingMode", "writing-mode"],
    ["xmlnsXlink", "xmlns:xlink"],
    ["xHeight", "x-height"]
  ]), o1 = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function mc(t) {
    return o1.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function $l() {
  }
  var Jo = null;
  function Is(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var Tn = null, Bn = null;
  function _m(t) {
    var l = tu(t);
    if (l && (t = l.stateNode)) {
      var e = t[il] || null;
      t: switch (t = l.stateNode, l.type) {
        case "input":
          if (Ko(
            t,
            e.value,
            e.defaultValue,
            e.defaultValue,
            e.checked,
            e.defaultChecked,
            e.type,
            e.name
          ), l = e.name, e.type === "radio" && l != null) {
            for (e = t; e.parentNode; ) e = e.parentNode;
            for (e = e.querySelectorAll(
              'input[name="' + zl(
                "" + l
              ) + '"][type="radio"]'
            ), l = 0; l < e.length; l++) {
              var a = e[l];
              if (a !== t && a.form === t.form) {
                var n = a[il] || null;
                if (!n) throw Error(S(90));
                Ko(
                  a,
                  n.value,
                  n.defaultValue,
                  n.defaultValue,
                  n.checked,
                  n.defaultChecked,
                  n.type,
                  n.name
                );
              }
            }
            for (l = 0; l < e.length; l++)
              a = e[l], a.form === t.form && Sh(a);
          }
          break t;
        case "textarea":
          Nh(t, e.value, e.defaultValue);
          break t;
        case "select":
          l = e.value, l != null && Mn(t, !!e.multiple, l, !1);
      }
    }
  }
  var oo = !1;
  function wh(t, l, e) {
    if (oo) return t(l, e);
    oo = !0;
    try {
      var a = t(l);
      return a;
    } finally {
      if (oo = !1, (Tn !== null || Bn !== null) && (Nf(), Tn && (l = Tn, t = Bn, Bn = Tn = null, _m(l), t)))
        for (l = 0; l < t.length; l++) _m(t[l]);
    }
  }
  function Fu(t, l) {
    var e = t.stateNode;
    if (e === null) return null;
    var a = e[il] || null;
    if (a === null) return null;
    e = a[l];
    t: switch (l) {
      case "onClick":
      case "onClickCapture":
      case "onDoubleClick":
      case "onDoubleClickCapture":
      case "onMouseDown":
      case "onMouseDownCapture":
      case "onMouseMove":
      case "onMouseMoveCapture":
      case "onMouseUp":
      case "onMouseUpCapture":
      case "onMouseEnter":
        (a = !a.disabled) || (t = t.type, a = !(t === "button" || t === "input" || t === "select" || t === "textarea")), t = !a;
        break t;
      default:
        t = !1;
    }
    if (t) return null;
    if (e && typeof e != "function")
      throw Error(
        S(231, l, typeof e)
      );
    return e;
  }
  var ge = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), $o = !1;
  if (ge)
    try {
      rn = {}, Object.defineProperty(rn, "passive", {
        get: function() {
          $o = !0;
        }
      }), window.addEventListener("test", rn, rn), window.removeEventListener("test", rn, rn);
    } catch {
      $o = !1;
    }
  var rn, Ge = null, Ps = null, hc = null;
  function Oh() {
    if (hc) return hc;
    var t, l = Ps, e = l.length, a, n = "value" in Ge ? Ge.value : Ge.textContent, u = n.length;
    for (t = 0; t < e && l[t] === n[t]; t++) ;
    var i = e - t;
    for (a = 1; a <= i && l[e - a] === n[u - a]; a++) ;
    return hc = n.slice(t, 1 < a ? 1 - a : void 0);
  }
  function vc(t) {
    var l = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && l === 13 && (t = 13)) : t = l, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function Wi() {
    return !0;
  }
  function Am() {
    return !1;
  }
  function Pt(t) {
    function l(e, a, n, u, i) {
      this._reactName = e, this._targetInst = n, this.type = a, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var c in t)
        t.hasOwnProperty(c) && (e = t[c], this[c] = e ? e(u) : u[c]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? Wi : Am, this.isPropagationStopped = Am, this;
    }
    return at(l.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var e = this.nativeEvent;
        e && (e.preventDefault ? e.preventDefault() : typeof e.returnValue != "unknown" && (e.returnValue = !1), this.isDefaultPrevented = Wi);
      },
      stopPropagation: function() {
        var e = this.nativeEvent;
        e && (e.stopPropagation ? e.stopPropagation() : typeof e.cancelBubble != "unknown" && (e.cancelBubble = !0), this.isPropagationStopped = Wi);
      },
      persist: function() {
      },
      isPersistent: Wi
    }), l;
  }
  var ca = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, of = Pt(ca), gi = at({}, ca, { view: 0, detail: 0 }), s1 = Pt(gi), so, ro, _u, sf = at({}, gi, {
    screenX: 0,
    screenY: 0,
    clientX: 0,
    clientY: 0,
    pageX: 0,
    pageY: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    getModifierState: td,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== _u && (_u && t.type === "mousemove" ? (so = t.screenX - _u.screenX, ro = t.screenY - _u.screenY) : ro = so = 0, _u = t), so);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : ro;
    }
  }), Cm = Pt(sf), d1 = at({}, sf, { dataTransfer: 0 }), r1 = Pt(d1), m1 = at({}, gi, { relatedTarget: 0 }), mo = Pt(m1), h1 = at({}, ca, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), v1 = Pt(h1), y1 = at({}, ca, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), g1 = Pt(y1), p1 = at({}, ca, { data: 0 }), Dm = Pt(p1), b1 = {
    Esc: "Escape",
    Spacebar: " ",
    Left: "ArrowLeft",
    Up: "ArrowUp",
    Right: "ArrowRight",
    Down: "ArrowDown",
    Del: "Delete",
    Win: "OS",
    Menu: "ContextMenu",
    Apps: "ContextMenu",
    Scroll: "ScrollLock",
    MozPrintableKey: "Unidentified"
  }, S1 = {
    8: "Backspace",
    9: "Tab",
    12: "Clear",
    13: "Enter",
    16: "Shift",
    17: "Control",
    18: "Alt",
    19: "Pause",
    20: "CapsLock",
    27: "Escape",
    32: " ",
    33: "PageUp",
    34: "PageDown",
    35: "End",
    36: "Home",
    37: "ArrowLeft",
    38: "ArrowUp",
    39: "ArrowRight",
    40: "ArrowDown",
    45: "Insert",
    46: "Delete",
    112: "F1",
    113: "F2",
    114: "F3",
    115: "F4",
    116: "F5",
    117: "F6",
    118: "F7",
    119: "F8",
    120: "F9",
    121: "F10",
    122: "F11",
    123: "F12",
    144: "NumLock",
    145: "ScrollLock",
    224: "Meta"
  }, T1 = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function N1(t) {
    var l = this.nativeEvent;
    return l.getModifierState ? l.getModifierState(t) : (t = T1[t]) ? !!l[t] : !1;
  }
  function td() {
    return N1;
  }
  var E1 = at({}, gi, {
    key: function(t) {
      if (t.key) {
        var l = b1[t.key] || t.key;
        if (l !== "Unidentified") return l;
      }
      return t.type === "keypress" ? (t = vc(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? S1[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: td,
    charCode: function(t) {
      return t.type === "keypress" ? vc(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? vc(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), z1 = Pt(E1), w1 = at({}, sf, {
    pointerId: 0,
    width: 0,
    height: 0,
    pressure: 0,
    tangentialPressure: 0,
    tiltX: 0,
    tiltY: 0,
    twist: 0,
    pointerType: 0,
    isPrimary: 0
  }), Mm = Pt(w1), O1 = at({}, ca, { submitter: 0 }), _1 = Pt(O1), A1 = at({}, gi, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: td
  }), C1 = Pt(A1), D1 = at({}, ca, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), M1 = Pt(D1), B1 = at({}, sf, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), U1 = Pt(B1), R1 = at({}, ca, {
    newState: 0,
    oldState: 0,
    source: 0
  }), H1 = Pt(R1), q1 = [9, 13, 27, 32], ld = ge && "CompositionEvent" in window, xu = null;
  ge && "documentMode" in document && (xu = document.documentMode);
  var x1 = ge && "TextEvent" in window && !xu, _h = ge && (!ld || xu && 8 < xu && 11 >= xu), Bm = " ", Um = !1;
  function Ah(t, l) {
    switch (t) {
      case "keyup":
        return q1.indexOf(l.keyCode) !== -1;
      case "keydown":
        return l.keyCode !== 229;
      case "keypress":
      case "mousedown":
      case "focusout":
        return !0;
      default:
        return !1;
    }
  }
  function Ch(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var Nn = !1;
  function Y1(t, l) {
    switch (t) {
      case "compositionend":
        return Ch(l);
      case "keypress":
        return l.which !== 32 ? null : (Um = !0, Bm);
      case "textInput":
        return t = l.data, t === Bm && Um ? null : t;
      default:
        return null;
    }
  }
  function k1(t, l) {
    if (Nn)
      return t === "compositionend" || !ld && Ah(t, l) ? (t = Oh(), hc = Ps = Ge = null, Nn = !1, t) : null;
    switch (t) {
      case "paste":
        return null;
      case "keypress":
        if (!(l.ctrlKey || l.altKey || l.metaKey) || l.ctrlKey && l.altKey) {
          if (l.char && 1 < l.char.length)
            return l.char;
          if (l.which) return String.fromCharCode(l.which);
        }
        return null;
      case "compositionend":
        return _h && l.locale !== "ko" ? null : l.data;
      default:
        return null;
    }
  }
  var L1 = {
    color: !0,
    date: !0,
    datetime: !0,
    "datetime-local": !0,
    email: !0,
    month: !0,
    number: !0,
    password: !0,
    range: !0,
    search: !0,
    tel: !0,
    text: !0,
    time: !0,
    url: !0,
    week: !0
  };
  function Rm(t) {
    var l = t && t.nodeName && t.nodeName.toLowerCase();
    return l === "input" ? !!L1[t.type] : l === "textarea";
  }
  function Dh(t, l, e, a) {
    Tn ? Bn ? Bn.push(a) : Bn = [a] : Tn = a, l = af(l, "onChange"), 0 < l.length && (e = new of(
      "onChange",
      "change",
      null,
      e,
      a
    ), t.push({ event: e, listeners: l }));
  }
  var Yu = null, Iu = null;
  function G1(t) {
    wy(t, 0);
  }
  function df(t) {
    var l = Ru(t);
    if (Sh(l)) return t;
  }
  function Hm(t, l) {
    if (t === "change") return l;
  }
  var Mh = !1;
  ge && (ge ? (Ii = "oninput" in document, Ii || (ho = document.createElement("div"), ho.setAttribute("oninput", "return;"), Ii = typeof ho.oninput == "function"), Fi = Ii) : Fi = !1, Mh = Fi && (!document.documentMode || 9 < document.documentMode));
  var Fi, Ii, ho;
  function qm() {
    Yu && (Yu.detachEvent("onpropertychange", Bh), Iu = Yu = null);
  }
  function Bh(t) {
    if (t.propertyName === "value" && df(Iu)) {
      var l = [];
      Dh(
        l,
        Iu,
        t,
        Is(t)
      ), wh(G1, l);
    }
  }
  function j1(t, l, e) {
    t === "focusin" ? (qm(), Yu = l, Iu = e, Yu.attachEvent("onpropertychange", Bh)) : t === "focusout" && qm();
  }
  function X1(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return df(Iu);
  }
  function Q1(t, l) {
    if (t === "click") return df(l);
  }
  function V1(t, l) {
    if (t === "input" || t === "change")
      return df(l);
  }
  function Z1(t, l) {
    return t === l && (t !== 0 || 1 / t === 1 / l) || t !== t && l !== l;
  }
  var yl = typeof Object.is == "function" ? Object.is : Z1;
  function Pu(t, l) {
    if (yl(t, l)) return !0;
    if (typeof t != "object" || t === null || typeof l != "object" || l === null)
      return !1;
    var e = Object.keys(t), a = Object.keys(l);
    if (e.length !== a.length) return !1;
    for (a = 0; a < e.length; a++) {
      var n = e[a];
      if (!Vo.call(l, n) || !yl(t[n], l[n]))
        return !1;
    }
    return !0;
  }
  function Wo(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function xm(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function Ym(t, l) {
    var e = xm(t);
    t = 0;
    for (var a; e; ) {
      if (e.nodeType === 3) {
        if (a = t + e.textContent.length, t <= l && a >= l)
          return { node: e, offset: l - t };
        t = a;
      }
      t: {
        for (; e; ) {
          if (e.nextSibling) {
            e = e.nextSibling;
            break t;
          }
          e = e.parentNode;
        }
        e = void 0;
      }
      e = xm(e);
    }
  }
  function Uh(t, l) {
    return t && l ? t === l ? !0 : t && t.nodeType === 3 ? !1 : l && l.nodeType === 3 ? Uh(t, l.parentNode) : "contains" in t ? t.contains(l) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(l) & 16) : !1 : !1;
  }
  function Rh(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var l = Wo(t.document); l instanceof t.HTMLIFrameElement; ) {
      try {
        var e = typeof l.contentWindow.location.href == "string";
      } catch {
        e = !1;
      }
      if (e) t = l.contentWindow;
      else break;
      l = Wo(t.document);
    }
    return l;
  }
  function ed(t) {
    var l = t && t.nodeName && t.nodeName.toLowerCase();
    return l && (l === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || l === "textarea" || t.contentEditable === "true");
  }
  var K1 = ge && "documentMode" in document && 11 >= document.documentMode, En = null, Fo = null, ku = null, Io = !1;
  function km(t, l, e) {
    var a = e.window === e ? e.document : e.nodeType === 9 ? e : e.ownerDocument;
    Io || En == null || En !== Wo(a) || (a = En, "selectionStart" in a && ed(a) ? a = { start: a.selectionStart, end: a.selectionEnd } : (a = (a.ownerDocument && a.ownerDocument.defaultView || window).getSelection(), a = {
      anchorNode: a.anchorNode,
      anchorOffset: a.anchorOffset,
      focusNode: a.focusNode,
      focusOffset: a.focusOffset
    }), ku && Pu(ku, a) || (ku = a, a = af(Fo, "onSelect"), 0 < a.length && (l = new of(
      "onSelect",
      "select",
      null,
      l,
      e
    ), t.push({ event: l, listeners: a }), l.target = En)));
  }
  function Oa(t, l) {
    var e = {};
    return e[t.toLowerCase()] = l.toLowerCase(), e["Webkit" + t] = "webkit" + l, e["Moz" + t] = "moz" + l, e;
  }
  var zn = {
    animationend: Oa("Animation", "AnimationEnd"),
    animationiteration: Oa("Animation", "AnimationIteration"),
    animationstart: Oa("Animation", "AnimationStart"),
    transitionrun: Oa("Transition", "TransitionRun"),
    transitionstart: Oa("Transition", "TransitionStart"),
    transitioncancel: Oa("Transition", "TransitionCancel"),
    transitionend: Oa("Transition", "TransitionEnd")
  }, vo = {}, Hh = {};
  ge && (Hh = document.createElement("div").style, "AnimationEvent" in window || (delete zn.animationend.animation, delete zn.animationiteration.animation, delete zn.animationstart.animation), "TransitionEvent" in window || delete zn.transitionend.transition);
  function Ja(t) {
    if (vo[t]) return vo[t];
    if (!zn[t]) return t;
    var l = zn[t], e;
    for (e in l)
      if (l.hasOwnProperty(e) && e in Hh)
        return vo[t] = l[e];
    return t;
  }
  var qh = Ja("animationend"), xh = Ja("animationiteration"), Yh = Ja("animationstart"), J1 = Ja("transitionrun"), $1 = Ja("transitionstart"), W1 = Ja("transitioncancel"), kh = Ja("transitionend"), Lh = /* @__PURE__ */ new Map(), Po = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  Po.push("scrollEnd");
  function Hl(t, l) {
    Lh.set(t, l), Ka(l, [t]);
  }
  var F1 = 0;
  function pe(t, l) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (l.autoName !== null) return l.autoName;
    t = Rl.identifierPrefix;
    var e = F1++;
    return t = "_" + t + "t_" + e.toString(32) + "_", l.autoName = t;
  }
  function Lm(t) {
    if (t == null || typeof t == "string")
      return t;
    var l = null, e = kn;
    if (e !== null)
      for (var a = 0; a < e.length; a++) {
        var n = t[e[a]];
        if (n != null) {
          if (n === "none") return "none";
          l = l == null ? n : l + (" " + n);
        }
      }
    return l ?? t.default;
  }
  function ze(t, l) {
    return t = Lm(t), l = Lm(l), l == null ? t === "auto" ? null : t : l === "auto" ? null : l;
  }
  var qc = typeof reportError == "function" ? reportError : function(t) {
    if (typeof window == "object" && typeof window.ErrorEvent == "function") {
      var l = new window.ErrorEvent("error", {
        bubbles: !0,
        cancelable: !0,
        message: typeof t == "object" && t !== null && typeof t.message == "string" ? String(t.message) : String(t),
        error: t
      });
      if (!window.dispatchEvent(l)) return;
    } else if (typeof process == "object" && typeof process.emit == "function") {
      process.emit("uncaughtException", t);
      return;
    }
    console.error(t);
  }, Tl = [], wn = 0, ad = 0;
  function rf() {
    for (var t = wn, l = ad = wn = 0; l < t; ) {
      var e = Tl[l];
      Tl[l++] = null;
      var a = Tl[l];
      Tl[l++] = null;
      var n = Tl[l];
      Tl[l++] = null;
      var u = Tl[l];
      if (Tl[l++] = null, a !== null && n !== null) {
        var i = a.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), a.pending = n;
      }
      u !== 0 && Gh(e, n, u);
    }
  }
  function mf(t, l, e, a) {
    Tl[wn++] = t, Tl[wn++] = l, Tl[wn++] = e, Tl[wn++] = a, ad |= a, t.lanes |= a, t = t.alternate, t !== null && (t.lanes |= a);
  }
  function nd(t, l, e, a) {
    return mf(t, l, e, a), xc(t);
  }
  function $a(t, l) {
    return mf(t, null, null, l), xc(t);
  }
  function Gh(t, l, e) {
    t.lanes |= e;
    var a = t.alternate;
    a !== null && (a.lanes |= e);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= e, a = u.alternate, a !== null && (a.childLanes |= e), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && l !== null && (n = 31 - hl(e), t = u.hiddenUpdates, a = t[n], a === null ? t[n] = [l] : a.push(l), l.lane = e | 536870912), u) : null;
  }
  function xc(t) {
    if (50 < $u)
      throw $u = 0, wc = null, Error(S(185));
    for (var l = t.return; l !== null; )
      t = l, l = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var On = {};
  function I1(t, l, e, a) {
    this.tag = t, this.key = e, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = l, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = a, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function al(t, l, e, a) {
    return new I1(t, l, e, a);
  }
  function ud(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function ve(t, l) {
    var e = t.alternate;
    return e === null ? (e = al(
      t.tag,
      l,
      t.key,
      t.mode
    ), e.elementType = t.elementType, e.type = t.type, e.stateNode = t.stateNode, e.alternate = t, t.alternate = e) : (e.pendingProps = l, e.type = t.type, e.flags = 0, e.subtreeFlags = 0, e.deletions = null), e.flags = t.flags & 1206910976, e.childLanes = t.childLanes, e.lanes = t.lanes, e.child = t.child, e.memoizedProps = t.memoizedProps, e.memoizedState = t.memoizedState, e.updateQueue = t.updateQueue, l = t.dependencies, e.dependencies = l === null ? null : { lanes: l.lanes, firstContext: l.firstContext }, e.sibling = t.sibling, e.index = t.index, e.ref = t.ref, e.refCleanup = t.refCleanup, e;
  }
  function jh(t, l) {
    t.flags &= 1206910978;
    var e = t.alternate;
    return e === null ? (t.childLanes = 0, t.lanes = l, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = e.childLanes, t.lanes = e.lanes, t.child = e.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = e.memoizedProps, t.memoizedState = e.memoizedState, t.updateQueue = e.updateQueue, t.type = e.type, l = e.dependencies, t.dependencies = l === null ? null : {
      lanes: l.lanes,
      firstContext: l.firstContext
    }), t;
  }
  function yc(t, l, e, a, n, u) {
    var i = 0;
    if (a = t, typeof a == "function") ud(a) && (i = 1);
    else if (typeof a == "string")
      i = zS(
        t,
        e,
        Il.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (a) {
        case Lo:
          return t = al(31, e, l, n), t.elementType = Lo, t.lanes = u, t;
        case bn:
          return Ra(e.children, n, u, l);
        case uh:
          i = 8, n |= 24;
          break;
        case xo:
          return t = al(12, e, l, n | 2), t.elementType = xo, t.lanes = u, t;
        case Yo:
          return t = al(13, e, l, n), t.elementType = Yo, t.lanes = u, t;
        case ko:
          return t = al(19, e, l, n), t.elementType = ko, t.lanes = u, t;
        case kp:
        case Go:
          return t = n | 32, t = al(30, e, l, t), t.elementType = Go, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof a == "object" && a !== null)
            switch (a.$$typeof) {
              case Jl:
                i = 10;
                break t;
              case ih:
                i = 9;
                break t;
              case Zs:
                i = 11;
                break t;
              case Ks:
                i = 14;
                break t;
              case xe:
                i = 16, a = null;
                break t;
            }
          i = 29, e = Error(
            S(130, t === null ? "null" : typeof t, "")
          ), a = null;
      }
    return l = al(i, e, l, n), l.elementType = t, l.type = a, l.lanes = u, l;
  }
  function Ra(t, l, e, a) {
    return t = al(7, t, a, l), t.lanes = e, t;
  }
  function yo(t, l, e) {
    return t = al(6, t, null, l), t.lanes = e, t;
  }
  function Xh(t) {
    var l = al(18, null, null, 0);
    return l.stateNode = t, l;
  }
  function go(t, l, e) {
    return l = al(
      4,
      t.children !== null ? t.children : [],
      t.key,
      l
    ), l.lanes = e, l.stateNode = {
      containerInfo: t.containerInfo,
      pendingChildren: null,
      implementation: t.implementation
    }, l;
  }
  var Gm = /* @__PURE__ */ new WeakMap();
  function wl(t, l) {
    if (typeof t == "object" && t !== null) {
      var e = Gm.get(t);
      return e !== void 0 ? e : (l = {
        value: t,
        source: l,
        stack: bm(l)
      }, Gm.set(t, l), l);
    }
    return {
      value: t,
      source: l,
      stack: bm(l)
    };
  }
  var _n = [], An = 0, Yc = null, ti = 0, Nl = [], El = 0, ea = null, Wl = 1, Fl = "";
  function me(t, l) {
    _n[An++] = ti, _n[An++] = Yc, Yc = t, ti = l;
  }
  function Qh(t, l, e) {
    Nl[El++] = Wl, Nl[El++] = Fl, Nl[El++] = ea, ea = t;
    var a = Wl;
    t = Fl;
    var n = 32 - hl(a) - 1;
    a &= ~(1 << n), e += 1;
    var u = 32 - hl(l) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (a & (1 << i) - 1).toString(32), a >>= i, n -= i, Wl = 1 << 32 - hl(l) + n | e << n | a, Fl = u + t;
    } else
      Wl = 1 << u | e << n | a, Fl = t;
  }
  function hf(t) {
    t.return !== null && (me(t, 1), Qh(t, 1, 0));
  }
  function id(t) {
    for (; t === Yc; )
      Yc = _n[--An], _n[An] = null, ti = _n[--An], _n[An] = null;
    for (; t === ea; )
      ea = Nl[--El], Nl[El] = null, Fl = Nl[--El], Nl[El] = null, Wl = Nl[--El], Nl[El] = null;
  }
  function Vh(t, l) {
    Nl[El++] = Wl, Nl[El++] = Fl, Nl[El++] = ea, Wl = l.id, Fl = l.overflow, ea = t;
  }
  var Bt = null, ft = null, j = !1, Ke = null, Ol = !1, ts = Error(S(519));
  function aa(t) {
    var l = Error(
      S(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw li(wl(l, t)), ts;
  }
  function jm(t) {
    var l = t.stateNode, e = t.type, a = t.memoizedProps;
    switch (l[Ht] = t, l[il] = a, e) {
      case "dialog":
        V("cancel", l), V("close", l);
        break;
      case "iframe":
      case "object":
      case "embed":
        V("load", l);
        break;
      case "video":
      case "audio":
        for (e = 0; e < ui.length; e++)
          V(ui[e], l);
        break;
      case "source":
        V("error", l);
        break;
      case "img":
      case "image":
      case "link":
        V("error", l), V("load", l);
        break;
      case "details":
        V("toggle", l);
        break;
      case "input":
        V("invalid", l), Th(
          l,
          a.value,
          a.defaultValue,
          a.checked,
          a.defaultChecked,
          a.type,
          a.name,
          !0
        );
        break;
      case "select":
        V("invalid", l);
        break;
      case "textarea":
        V("invalid", l), Eh(l, a.value, a.defaultValue, a.children);
    }
    e = a.children, typeof e != "string" && typeof e != "number" && typeof e != "bigint" || l.textContent === "" + e || a.suppressHydrationWarning === !0 || _y(l.textContent, e) ? (a.popover != null && (V("beforetoggle", l), V("toggle", l)), a.onScroll != null && V("scroll", l), a.onScrollEnd != null && V("scrollend", l), a.onClick != null && (l.onclick = $l), l = !0) : l = !1, l || aa(t, !0);
  }
  function kc(t) {
    for (Bt = t.return; Bt; )
      switch (Bt.tag) {
        case 5:
        case 31:
        case 13:
          Ol = !1;
          return;
        case 27:
        case 3:
          Ol = !0;
          return;
        default:
          Bt = Bt.return;
      }
  }
  function mn(t) {
    if (t !== Bt) return !1;
    if (!j) return kc(t), j = !0, !1;
    var l = t.tag, e;
    if ((e = l !== 3 && l !== 27) && ((e = l === 5) && (e = t.type, e = !(e !== "form" && e !== "button") || Ys(t.type, t.memoizedProps)), e = !e), e && ft && aa(t), kc(t), l === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(317));
      ft = Y0(t);
    } else if (l === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(317));
      ft = Y0(t);
    } else
      l === 27 ? (l = ft, fa(t.type) ? (t = js, js = null, ft = t) : ft = l) : ft = Bt ? _l(t.stateNode.nextSibling) : null;
    return !0;
  }
  function Ya() {
    ft = Bt = null, j = !1;
  }
  function po() {
    var t = Ke;
    return t !== null && (ll === null ? ll = t : ll.push.apply(
      ll,
      t
    ), Ke = null), t;
  }
  function li(t) {
    Ke === null ? Ke = [t] : Ke.push(t);
  }
  var ls = le(null), Wa = null, he = null;
  function je(t, l, e) {
    ot(ls, l._currentValue), l._currentValue = e;
  }
  function ye(t) {
    t._currentValue = ls.current, xt(ls);
  }
  function gc(t, l, e) {
    for (; t !== null; ) {
      var a = t.alternate;
      if ((t.childLanes & l) !== l ? (t.childLanes |= l, a !== null && (a.childLanes |= l)) : a !== null && (a.childLanes & l) !== l && (a.childLanes |= l), t === e) break;
      t = t.return;
    }
  }
  function es(t, l, e, a) {
    var n = t.child;
    for (n !== null && (n.return = t); n !== null; ) {
      var u = n.dependencies;
      if (u !== null) {
        var i = n.child;
        u = u.firstContext;
        t: for (; u !== null; ) {
          var c = u;
          u = n;
          for (var f = 0; f < l.length; f++)
            if (c.context === l[f]) {
              u.lanes |= e, c = u.alternate, c !== null && (c.lanes |= e), gc(
                u.return,
                e,
                t
              ), a || (i = null);
              break t;
            }
          u = c.next;
        }
      } else if (n.tag === 18) {
        if (i = n.return, i === null) throw Error(S(341));
        i.lanes |= e, u = i.alternate, u !== null && (u.lanes |= e), gc(i, e, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= e, i = n.alternate, i !== null && (i.lanes |= e), gc(
          n.return,
          e,
          t
        ), i = n.child, i = i !== null ? i.sibling : null) : i = n.child;
      if (i !== null) i.return = n;
      else
        for (i = n; i !== null; ) {
          if (i === t) {
            i = null;
            break;
          }
          if (n = i.sibling, n !== null) {
            n.return = i.return, i = n;
            break;
          }
          i = i.return;
        }
      n = i;
    }
  }
  function ka(t, l, e, a) {
    t = null;
    for (var n = l, u = !1; n !== null; ) {
      if (!u) {
        if ((n.flags & 524288) !== 0) u = !0;
        else if ((n.flags & 262144) !== 0) break;
      }
      if (n.tag === 10) {
        var i = n.alternate;
        if (i === null) throw Error(S(387));
        if (i = i.memoizedProps, i !== null) {
          var c = n.type;
          yl(n.pendingProps.value, i.value) || (t !== null ? t.push(c) : t = [c]);
        }
      } else if (n === Mc.current) {
        if (i = n.alternate, i === null) throw Error(S(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(Wn) : t = [Wn]);
      }
      n = n.return;
    }
    return t !== null && es(
      l,
      t,
      e,
      a
    ), l.flags |= 262144, t !== null;
  }
  function Lc(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!yl(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function La(t) {
    Wa = t, he = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function qt(t) {
    return Zh(Wa, t);
  }
  function Pi(t, l) {
    return Wa === null && La(t), Zh(t, l);
  }
  function Zh(t, l) {
    var e = l._currentValue;
    if (l = { context: l, memoizedValue: e, next: null }, he === null) {
      if (t === null) throw Error(S(308));
      he = l, t.dependencies = { lanes: 0, firstContext: l }, t.flags |= 524288;
    } else he = he.next = l;
    return e;
  }
  var P1 = typeof AbortController < "u" ? AbortController : function() {
    var t = [], l = this.signal = {
      aborted: !1,
      addEventListener: function(e, a) {
        t.push(a);
      }
    };
    this.abort = function() {
      l.aborted = !0, t.forEach(function(e) {
        return e();
      });
    };
  }, tb = _t.unstable_scheduleCallback, lb = _t.unstable_NormalPriority, Et = {
    $$typeof: Jl,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function cd() {
    return {
      controller: new P1(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function pi(t) {
    t.refCount--, t.refCount === 0 && tb(lb, function() {
      t.controller.abort();
    });
  }
  function Xm(t, l) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var e = t.transitionTypes;
      for (e === null && (e = t.transitionTypes = []), t = 0; t < l.length; t++) {
        var a = l[t];
        e.indexOf(a) === -1 && e.push(a);
      }
    }
  }
  var Hu = null;
  function eb(t) {
    var l = t.transitionTypes;
    return t.transitionTypes = null, l;
  }
  var Lu = null, as = 0, Ga = 0, Un = null;
  function ab(t, l) {
    if (Lu === null) {
      var e = Lu = [];
      as = 0, Ga = Hd(), Un = {
        status: "pending",
        value: void 0,
        then: function(a) {
          e.push(a);
        }
      };
    }
    return as++, l.then(Qm, Qm), l;
  }
  function Qm() {
    if (--as === 0 && (Hu = null, Lu !== null)) {
      Un !== null && (Un.status = "fulfilled");
      var t = Lu;
      Lu = null, Ga = 0, Un = null;
      for (var l = 0; l < t.length; l++) (0, t[l])();
    }
  }
  function nb(t, l) {
    var e = [], a = {
      status: "pending",
      value: null,
      reason: null,
      then: function(n) {
        e.push(n);
      }
    };
    return t.then(
      function() {
        a.status = "fulfilled", a.value = l;
        for (var n = 0; n < e.length; n++) (0, e[n])(l);
      },
      function(n) {
        for (a.status = "rejected", a.reason = n, n = 0; n < e.length; n++)
          (0, e[n])(void 0);
      }
    ), a;
  }
  var Vm = H.S;
  H.S = function(t, l) {
    if (sy = rl(), typeof l == "object" && l !== null && typeof l.then == "function" && ab(t, l), Hu !== null)
      for (var e = Kn; e !== null; )
        Xm(e, Hu), e = e.next;
    if (e = t.types, e !== null) {
      for (var a = Kn; a !== null; )
        Xm(a, e), a = a.next;
      if (Ga !== 0) {
        a = Hu, a === null && (a = Hu = []);
        for (var n = 0; n < e.length; n++) {
          var u = e[n];
          a.indexOf(u) === -1 && a.push(u);
        }
      }
    }
    Vm !== null && Vm(t, l);
  };
  var Ha = le(null);
  function fd() {
    var t = Ha.current;
    return t !== null ? t : et.pooledCache;
  }
  function pc(t, l) {
    l === null ? ot(Ha, Ha.current) : ot(Ha, l.pool);
  }
  function Kh() {
    var t = fd();
    return t === null ? null : { parent: Et._currentValue, pool: t };
  }
  var lu = Error(S(460)), od = Error(S(474)), vf = Error(S(542)), Gc = { then: function() {
  } };
  function Zm(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function Jh(t, l, e) {
    switch (e = t[e], e === void 0 ? t.push(l) : e !== l && (l.then($l, $l), l = e), l.status) {
      case "fulfilled":
        return l.value;
      case "rejected":
        throw t = l.reason, Jm(t), t === void 0 && !("reason" in l) ? Error(S(600)) : t;
      default:
        if (typeof l.status == "string") l.then($l, $l);
        else {
          if (t = et, t !== null && 100 < t.shellSuspendCounter)
            throw Error(S(482));
          t = l, t.status = "pending", t.then(
            function(a) {
              if (l.status === "pending") {
                var n = l;
                n.status = "fulfilled", n.value = a;
              }
            },
            function(a) {
              if (l.status === "pending") {
                var n = l;
                n.status = "rejected", n.reason = a;
              }
            }
          );
        }
        switch (l.status) {
          case "fulfilled":
            return l.value;
          case "rejected":
            throw t = l.reason, Jm(t), t;
        }
        throw qa = l, lu;
    }
  }
  function Ca(t) {
    try {
      var l = t._init;
      return l(t._payload);
    } catch (e) {
      throw e !== null && typeof e == "object" && typeof e.then == "function" ? (qa = e, lu) : e;
    }
  }
  var qa = null;
  function Km() {
    if (qa === null) throw Error(S(459));
    var t = qa;
    return qa = null, t;
  }
  function Jm(t) {
    if (t === lu || t === vf)
      throw Error(S(483));
  }
  var Rn = null, ei = 0;
  function tc(t) {
    var l = ei;
    return ei += 1, Rn === null && (Rn = []), Jh(Rn, t, l);
  }
  function Re(t, l) {
    l = l.props.ref, t.ref = l !== void 0 ? l : null;
  }
  function lc(t, l) {
    throw l.$$typeof === Yp ? Error(S(525)) : (t = Object.prototype.toString.call(l), Error(
      S(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(l).join(", ") + "}" : t
      )
    ));
  }
  function $h(t) {
    function l(m, s) {
      if (t) {
        var v = m.deletions;
        v === null ? (m.deletions = [s], m.flags |= 16) : v.push(s);
      }
    }
    function e(m, s) {
      if (!t) return null;
      for (; s !== null; )
        l(m, s), s = s.sibling;
      return null;
    }
    function a(m) {
      for (var s = /* @__PURE__ */ new Map(); m !== null; )
        m.key === null ? s.set(m.index, m) : s.set(m.key, m), m = m.sibling;
      return s;
    }
    function n(m, s) {
      return m = ve(m, s), m.index = 0, m.sibling = null, m;
    }
    function u(m, s, v) {
      return m.index = v, t ? (v = m.alternate, v !== null ? (v = v.index, v < s ? (m.flags |= 2, s) : v) : (m.flags |= 134217730, s)) : (m.flags |= 1048576, s);
    }
    function i(m) {
      return t && m.alternate === null && (m.flags |= 134217730), m;
    }
    function c(m, s, v, g) {
      return s === null || s.tag !== 6 ? (s = yo(v, m.mode, g), s.return = m, s) : (s = n(s, v), s.return = m, s);
    }
    function f(m, s, v, g) {
      var z = v.type;
      return z === bn ? (m = d(
        m,
        s,
        v.props.children,
        g,
        v.key
      ), Re(m, v), m) : s !== null && (s.elementType === z || typeof z == "object" && z !== null && z.$$typeof === xe && Ca(z) === s.type) ? (s = n(s, v.props), Re(s, v), s.return = m, s) : (s = yc(
        v.type,
        v.key,
        v.props,
        null,
        m.mode,
        g
      ), Re(s, v), s.return = m, s);
    }
    function o(m, s, v, g) {
      return s === null || s.tag !== 4 || s.stateNode.containerInfo !== v.containerInfo || s.stateNode.implementation !== v.implementation ? (s = go(v, m.mode, g), s.return = m, s) : (s = n(s, v.children || []), s.return = m, s);
    }
    function d(m, s, v, g, z) {
      return s === null || s.tag !== 7 ? (s = Ra(
        v,
        m.mode,
        g,
        z
      ), s.return = m, s) : (s = n(s, v), s.return = m, s);
    }
    function y(m, s, v) {
      if (typeof s == "string" && s !== "" || typeof s == "number" || typeof s == "bigint")
        return s = yo(
          "" + s,
          m.mode,
          v
        ), s.return = m, s;
      if (typeof s == "object" && s !== null) {
        switch (s.$$typeof) {
          case Vi:
            return v = yc(
              s.type,
              s.key,
              s.props,
              null,
              m.mode,
              v
            ), Re(v, s), v.return = m, v;
          case Bu:
            return s = go(
              s,
              m.mode,
              v
            ), s.return = m, s;
          case xe:
            return s = Ca(s), y(m, s, v);
        }
        if (Uu(s) || Ou(s))
          return s = Ra(
            s,
            m.mode,
            v,
            null
          ), s.return = m, s;
        if (typeof s.then == "function")
          return y(m, tc(s), v);
        if (s.$$typeof === Jl)
          return y(
            m,
            Pi(m, s),
            v
          );
        lc(m, s);
      }
      return null;
    }
    function r(m, s, v, g) {
      var z = s !== null ? s.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return z !== null ? null : c(m, s, "" + v, g);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Vi:
            return v.key === z ? f(m, s, v, g) : null;
          case Bu:
            return v.key === z ? o(m, s, v, g) : null;
          case xe:
            return v = Ca(v), r(m, s, v, g);
        }
        if (Uu(v) || Ou(v))
          return z !== null ? null : d(m, s, v, g, null);
        if (typeof v.then == "function")
          return r(
            m,
            s,
            tc(v),
            g
          );
        if (v.$$typeof === Jl)
          return r(
            m,
            s,
            Pi(m, v),
            g
          );
        lc(m, v);
      }
      return null;
    }
    function h(m, s, v, g, z) {
      if (typeof g == "string" && g !== "" || typeof g == "number" || typeof g == "bigint")
        return m = m.get(v) || null, c(s, m, "" + g, z);
      if (typeof g == "object" && g !== null) {
        switch (g.$$typeof) {
          case Vi:
            return m = m.get(
              g.key === null ? v : g.key
            ) || null, f(s, m, g, z);
          case Bu:
            return m = m.get(
              g.key === null ? v : g.key
            ) || null, o(s, m, g, z);
          case xe:
            return g = Ca(g), h(
              m,
              s,
              v,
              g,
              z
            );
        }
        if (Uu(g) || Ou(g))
          return m = m.get(v) || null, d(s, m, g, z, null);
        if (typeof g.then == "function")
          return h(
            m,
            s,
            v,
            tc(g),
            z
          );
        if (g.$$typeof === Jl)
          return h(
            m,
            s,
            v,
            Pi(s, g),
            z
          );
        lc(s, g);
      }
      return null;
    }
    function p(m, s, v, g) {
      for (var z = null, U = null, _ = s, N = s = 0, q = null; _ !== null && N < v.length; N++) {
        _.index > N ? (q = _, _ = null) : q = _.sibling;
        var R = r(
          m,
          _,
          v[N],
          g
        );
        if (R === null) {
          _ === null && (_ = q);
          break;
        }
        t && _ && R.alternate === null && l(m, _), s = u(R, s, N), U === null ? z = R : U.sibling = R, U = R, _ = q;
      }
      if (N === v.length)
        return e(m, _), j && me(m, N), z;
      if (_ === null) {
        for (; N < v.length; N++)
          _ = y(m, v[N], g), _ !== null && (s = u(
            _,
            s,
            N
          ), U === null ? z = _ : U.sibling = _, U = _);
        return j && me(m, N), z;
      }
      for (_ = a(_); N < v.length; N++)
        q = h(
          _,
          m,
          N,
          v[N],
          g
        ), q !== null && (t && (R = q.alternate, R !== null && _.delete(R.key === null ? N : R.key)), s = u(
          q,
          s,
          N
        ), U === null ? z = q : U.sibling = q, U = q);
      return t && _.forEach(function(rt) {
        return l(m, rt);
      }), j && me(m, N), z;
    }
    function w(m, s, v, g) {
      if (v == null) throw Error(S(151));
      for (var z = null, U = null, _ = s, N = s = 0, q = null, R = v.next(); _ !== null && !R.done; N++, R = v.next()) {
        _.index > N ? (q = _, _ = null) : q = _.sibling;
        var rt = r(m, _, R.value, g);
        if (rt === null) {
          _ === null && (_ = q);
          break;
        }
        t && _ && rt.alternate === null && l(m, _), s = u(rt, s, N), U === null ? z = rt : U.sibling = rt, U = rt, _ = q;
      }
      if (R.done)
        return e(m, _), j && me(m, N), z;
      if (_ === null) {
        for (; !R.done; N++, R = v.next())
          R = y(m, R.value, g), R !== null && (s = u(R, s, N), U === null ? z = R : U.sibling = R, U = R);
        return j && me(m, N), z;
      }
      for (_ = a(_); !R.done; N++, R = v.next())
        R = h(_, m, N, R.value, g), R !== null && (t && (q = R.alternate, q !== null && _.delete(
          q.key === null ? N : q.key
        )), s = u(R, s, N), U === null ? z = R : U.sibling = R, U = R);
      return t && _.forEach(function(Kt) {
        return l(m, Kt);
      }), j && me(m, N), z;
    }
    function D(m, s, v, g) {
      if (typeof v == "object" && v !== null && v.type === bn && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Vi:
            t: {
              for (var z = v.key; s !== null; ) {
                if (s.key === z) {
                  if (z = v.type, z === bn) {
                    if (s.tag === 7) {
                      e(
                        m,
                        s.sibling
                      ), g = n(
                        s,
                        v.props.children
                      ), Re(g, v), g.return = m, m = g;
                      break t;
                    }
                  } else if (s.elementType === z || typeof z == "object" && z !== null && z.$$typeof === xe && Ca(z) === s.type) {
                    e(
                      m,
                      s.sibling
                    ), g = n(s, v.props), Re(g, v), g.return = m, m = g;
                    break t;
                  }
                  e(m, s);
                  break;
                } else l(m, s);
                s = s.sibling;
              }
              v.type === bn ? (g = Ra(
                v.props.children,
                m.mode,
                g,
                v.key
              ), Re(g, v), g.return = m, m = g) : (g = yc(
                v.type,
                v.key,
                v.props,
                null,
                m.mode,
                g
              ), Re(g, v), g.return = m, m = g);
            }
            return i(m);
          case Bu:
            t: {
              for (z = v.key; s !== null; ) {
                if (s.key === z)
                  if (s.tag === 4 && s.stateNode.containerInfo === v.containerInfo && s.stateNode.implementation === v.implementation) {
                    e(
                      m,
                      s.sibling
                    ), g = n(s, v.children || []), g.return = m, m = g;
                    break t;
                  } else {
                    e(m, s);
                    break;
                  }
                else l(m, s);
                s = s.sibling;
              }
              g = go(v, m.mode, g), g.return = m, m = g;
            }
            return i(m);
          case xe:
            return v = Ca(v), D(
              m,
              s,
              v,
              g
            );
        }
        if (Uu(v))
          return p(
            m,
            s,
            v,
            g
          );
        if (Ou(v)) {
          if (z = Ou(v), typeof z != "function") throw Error(S(150));
          return v = z.call(v), w(
            m,
            s,
            v,
            g
          );
        }
        if (typeof v.then == "function")
          return D(
            m,
            s,
            tc(v),
            g
          );
        if (v.$$typeof === Jl)
          return D(
            m,
            s,
            Pi(m, v),
            g
          );
        lc(m, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, s !== null && s.tag === 6 ? (e(m, s.sibling), g = n(s, v), g.return = m, m = g) : (e(m, s), g = yo(v, m.mode, g), g.return = m, m = g), i(m)) : e(m, s);
    }
    return function(m, s, v, g) {
      try {
        ei = 0;
        var z = D(
          m,
          s,
          v,
          g
        );
        return Rn = null, z;
      } catch (_) {
        if (_ === lu || _ === vf) throw _;
        var U = al(29, _, null, m.mode);
        return U.lanes = g, U.return = m, U;
      }
    };
  }
  var ja = $h(!0), Wh = $h(!1), Ye = !1;
  function sd(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function ns(t, l) {
    t = t.updateQueue, l.updateQueue === t && (l.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function Je(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function $e(t, l, e) {
    var a = t.updateQueue;
    if (a === null) return null;
    if (a = a.shared, ($ & 2) !== 0) {
      var n = a.pending;
      return n === null ? l.next = l : (l.next = n.next, n.next = l), a.pending = l, l = xc(t), Gh(t, null, e), l;
    }
    return mf(t, a, l, e), xc(t);
  }
  function Gu(t, l, e) {
    if (l = l.updateQueue, l !== null && (l = l.shared, (e & 4194048) !== 0)) {
      var a = l.lanes;
      a &= t.pendingLanes, e |= a, l.lanes = e, mh(t, e);
    }
  }
  function bo(t, l) {
    var e = t.updateQueue, a = t.alternate;
    if (a !== null && (a = a.updateQueue, e === a)) {
      var n = null, u = null;
      if (e = e.firstBaseUpdate, e !== null) {
        do {
          var i = {
            lane: e.lane,
            tag: e.tag,
            payload: e.payload,
            callback: null,
            next: null
          };
          u === null ? n = u = i : u = u.next = i, e = e.next;
        } while (e !== null);
        u === null ? n = u = l : u = u.next = l;
      } else n = u = l;
      e = {
        baseState: a.baseState,
        firstBaseUpdate: n,
        lastBaseUpdate: u,
        shared: a.shared,
        callbacks: a.callbacks
      }, t.updateQueue = e;
      return;
    }
    t = e.lastBaseUpdate, t === null ? e.firstBaseUpdate = l : t.next = l, e.lastBaseUpdate = l;
  }
  var us = !1;
  function ju() {
    if (us) {
      var t = Un;
      if (t !== null) throw t;
    }
  }
  function Xu(t, l, e, a) {
    us = !1;
    var n = t.updateQueue;
    Ye = !1;
    var u = n.firstBaseUpdate, i = n.lastBaseUpdate, c = n.shared.pending;
    if (c !== null) {
      n.shared.pending = null;
      var f = c, o = f.next;
      f.next = null, i === null ? u = o : i.next = o, i = f;
      var d = t.alternate;
      d !== null && (d = d.updateQueue, c = d.lastBaseUpdate, c !== i && (c === null ? d.firstBaseUpdate = o : c.next = o, d.lastBaseUpdate = f));
    }
    if (u !== null) {
      var y = n.baseState;
      i = 0, d = o = f = null, c = u;
      do {
        var r = c.lane & -536870913, h = r !== c.lane;
        if (h ? (K & r) === r : (a & r) === r) {
          r !== 0 && r === Ga && (us = !0), d !== null && (d = d.next = {
            lane: 0,
            tag: c.tag,
            payload: c.payload,
            callback: null,
            next: null
          });
          t: {
            var p = t, w = c;
            r = l;
            var D = e;
            switch (w.tag) {
              case 1:
                if (p = w.payload, typeof p == "function") {
                  y = p.call(D, y, r);
                  break t;
                }
                y = p;
                break t;
              case 3:
                p.flags = p.flags & -65537 | 128;
              case 0:
                if (p = w.payload, r = typeof p == "function" ? p.call(D, y, r) : p, r == null) break t;
                y = at({}, y, r);
                break t;
              case 2:
                Ye = !0;
            }
          }
          r = c.callback, r !== null && (t.flags |= 64, h && (t.flags |= 8192), h = n.callbacks, h === null ? n.callbacks = [r] : h.push(r));
        } else
          h = {
            lane: r,
            tag: c.tag,
            payload: c.payload,
            callback: c.callback,
            next: null
          }, d === null ? (o = d = h, f = y) : d = d.next = h, i |= r;
        if (c = c.next, c === null) {
          if (c = n.shared.pending, c === null)
            break;
          h = c, c = h.next, h.next = null, n.lastBaseUpdate = h, n.shared.pending = null;
        }
      } while (!0);
      d === null && (f = y), n.baseState = f, n.firstBaseUpdate = o, n.lastBaseUpdate = d, u === null && (n.shared.lanes = 0), ia |= i, t.lanes = i, t.memoizedState = y;
    }
  }
  function Fh(t, l) {
    if (typeof t != "function")
      throw Error(S(191, t));
    t.call(l);
  }
  function Ih(t, l) {
    var e = t.callbacks;
    if (e !== null)
      for (t.callbacks = null, t = 0; t < e.length; t++)
        Fh(e[t], l);
  }
  var na = le(null), jc = le(0);
  function $m(t, l) {
    t = Ne, ot(jc, t), ot(na, l), Ne = t | l.baseLanes;
  }
  function is() {
    ot(jc, Ne), ot(na, na.current);
  }
  function dd() {
    Ne = jc.current, xt(na), xt(jc);
  }
  var Lt = le(null), Qt = null;
  function We(t) {
    var l = t.alternate;
    ot(Yt, Yt.current & 1), ot(Lt, t), Qt === null && (l === null || na.current !== null || l.memoizedState !== null) && (Qt = t);
  }
  function cs(t) {
    ot(Yt, Yt.current), ot(Lt, t), Qt === null && (Qt = t);
  }
  function Ph(t) {
    t.tag === 22 ? (ot(Yt, Yt.current), ot(Lt, t), Qt === null && (Qt = t)) : Fe();
  }
  function Fe() {
    ot(Yt, Yt.current), ot(Lt, Lt.current);
  }
  function ol(t) {
    xt(Lt), Qt === t && (Qt = null), xt(Yt);
  }
  var Yt = le(0);
  function ai(t, l) {
    ot(Lt, Lt.current), ot(Yt, l);
  }
  function rd(t) {
    xt(Yt), xt(Lt), Qt === t && (Qt = null);
  }
  function Xc(t) {
    for (var l = t; l !== null; ) {
      if (l.tag === 13) {
        var e = l.memoizedState;
        if (e !== null && (e = e.dehydrated, e === null || Gs(e) || kd(e)))
          return l;
      } else if (l.tag === 19 && l.memoizedProps.revealOrder !== "independent") {
        if ((l.flags & 128) !== 0) return l;
      } else if (l.child !== null) {
        l.child.return = l, l = l.child;
        continue;
      }
      if (l === t) break;
      for (; l.sibling === null; ) {
        if (l.return === null || l.return === t) return null;
        l = l.return;
      }
      l.sibling.return = l.return, l = l.sibling;
    }
    return null;
  }
  var be = 0, L = null, lt = null, Nt = null, Qc = !1, Hn = !1, Xa = !1, Vc = 0, ni = 0, qn = null, ub = 0;
  function gt() {
    throw Error(S(321));
  }
  function md(t, l) {
    if (l === null) return !1;
    for (var e = 0; e < l.length && e < t.length; e++)
      if (!yl(t[e], l[e])) return !1;
    return !0;
  }
  function hd(t, l, e, a, n, u) {
    return be = u, L = l, l.memoizedState = null, l.updateQueue = null, l.lanes = 0, H.H = t === null || t.memoizedState === null ? Dv : Mv, Xa = !1, u = e(a, n), Xa = !1, Hn && (u = lv(
      l,
      e,
      a,
      n
    )), tv(t), u;
  }
  function tv(t) {
    H.H = Zc;
    var l = lt !== null && lt.next !== null;
    if (be = 0, Nt = lt = L = null, Qc = !1, ni = 0, qn = null, l) throw Error(S(300));
    t === null || zt || (t = t.dependencies, t !== null && Lc(t) && (zt = !0));
  }
  function lv(t, l, e, a) {
    L = t;
    var n = 0;
    do {
      if (Hn && (qn = null), ni = 0, Hn = !1, 25 <= n) throw Error(S(301));
      if (n += 1, Nt = lt = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      H.H = mb, u = l(e, a);
    } while (Hn);
    return u;
  }
  function ib() {
    var t = H.H, l = t.useState()[0];
    return l = typeof l.then == "function" ? bi(l) : l, t = t.useState()[0], (lt !== null ? lt.memoizedState : null) !== t && (L.flags |= 1024), l;
  }
  function vd() {
    var t = Vc !== 0;
    return Vc = 0, t;
  }
  function yd(t, l, e) {
    l.updateQueue = t.updateQueue, l.flags &= -2053, t.lanes &= ~e;
  }
  function gd(t) {
    if (Qc) {
      for (t = t.memoizedState; t !== null; ) {
        var l = t.queue;
        l !== null && (l.pending = null), t = t.next;
      }
      Qc = !1;
    }
    be = 0, Nt = lt = L = null, Hn = !1, ni = Vc = 0, qn = null;
  }
  function It() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Nt === null ? L.memoizedState = Nt = t : Nt = Nt.next = t, Nt;
  }
  function St() {
    if (lt === null) {
      var t = L.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = lt.next;
    var l = Nt === null ? L.memoizedState : Nt.next;
    if (l !== null)
      Nt = l, lt = t;
    else {
      if (t === null)
        throw L.alternate === null ? Error(S(467)) : Error(S(310));
      lt = t, t = {
        memoizedState: lt.memoizedState,
        baseState: lt.baseState,
        baseQueue: lt.baseQueue,
        queue: lt.queue,
        next: null
      }, Nt === null ? L.memoizedState = Nt = t : Nt = Nt.next = t;
    }
    return Nt;
  }
  function yf() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function bi(t) {
    var l = ni;
    return ni += 1, qn === null && (qn = []), t = Jh(qn, t, l), l = L, (Nt === null ? l.memoizedState : Nt.next) === null && (l = l.alternate, H.H = l === null || l.memoizedState === null ? Dv : Mv), t;
  }
  function gf(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return bi(t);
      if (t.$$typeof === Gp) return;
      if (t.$$typeof === Jl) return qt(t);
    }
    throw Error(S(438, String(t)));
  }
  function pd(t) {
    var l = null, e = L.updateQueue;
    if (e !== null && (l = e.memoCache), l == null) {
      var a = L.alternate;
      a !== null && (a = a.updateQueue, a !== null && (a = a.memoCache, a != null && (l = {
        data: a.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (l == null && (l = { data: [], index: 0 }), e === null && (e = yf(), L.updateQueue = e), e.memoCache = l, e = l.data[l.index], e === void 0)
      for (e = l.data[l.index] = Array(t), a = 0; a < t; a++)
        e[a] = Lp;
    return l.index++, e;
  }
  function Se(t, l) {
    return typeof l == "function" ? l(t) : l;
  }
  function bc(t) {
    var l = St();
    return bd(l, lt, t);
  }
  function bd(t, l, e) {
    var a = t.queue;
    if (a === null) throw Error(S(311));
    a.lastRenderedReducer = e;
    var n = t.baseQueue, u = a.pending;
    if (u !== null) {
      if (n !== null) {
        var i = n.next;
        n.next = u.next, u.next = i;
      }
      l.baseQueue = n = u, a.pending = null;
    }
    if (u = t.baseState, n === null) t.memoizedState = u;
    else {
      l = n.next;
      var c = i = null, f = null, o = l, d = !1;
      do {
        var y = o.lane & -536870913;
        if (y !== o.lane ? (K & y) === y : (be & y) === y) {
          var r = o.revertLane;
          if (r === 0)
            f !== null && (f = f.next = {
              lane: 0,
              revertLane: 0,
              gesture: null,
              action: o.action,
              hasEagerState: o.hasEagerState,
              eagerState: o.eagerState,
              next: null
            }), y === Ga && (d = !0);
          else if ((be & r) === r) {
            o = o.next, r === Ga && (d = !0);
            continue;
          } else
            y = {
              lane: 0,
              revertLane: o.revertLane,
              gesture: null,
              action: o.action,
              hasEagerState: o.hasEagerState,
              eagerState: o.eagerState,
              next: null
            }, f === null ? (c = f = y, i = u) : f = f.next = y, L.lanes |= r, ia |= r;
          y = o.action, Xa && e(u, y), u = o.hasEagerState ? o.eagerState : e(u, y);
        } else
          r = {
            lane: y,
            revertLane: o.revertLane,
            gesture: o.gesture,
            action: o.action,
            hasEagerState: o.hasEagerState,
            eagerState: o.eagerState,
            next: null
          }, f === null ? (c = f = r, i = u) : f = f.next = r, L.lanes |= y, ia |= y;
        o = o.next;
      } while (o !== null && o !== l);
      if (f === null ? i = u : f.next = c, !yl(u, t.memoizedState) && (zt = !0, d && (e = Un, e !== null)))
        throw e;
      t.memoizedState = u, t.baseState = i, t.baseQueue = f, a.lastRenderedState = u;
    }
    return n === null && (a.lanes = 0), [t.memoizedState, a.dispatch];
  }
  function So(t) {
    var l = St(), e = l.queue;
    if (e === null) throw Error(S(311));
    e.lastRenderedReducer = t;
    var a = e.dispatch, n = e.pending, u = l.memoizedState;
    if (n !== null) {
      e.pending = null;
      var i = n = n.next;
      do
        u = t(u, i.action), i = i.next;
      while (i !== n);
      yl(u, l.memoizedState) || (zt = !0), l.memoizedState = u, l.baseQueue === null && (l.baseState = u), e.lastRenderedState = u;
    }
    return [u, a];
  }
  function ev(t, l, e) {
    var a = L, n = St(), u = j;
    if (u) {
      if (e === void 0) throw Error(S(407));
      e = e();
    } else e = l();
    var i = !yl(
      (lt || n).memoizedState,
      e
    );
    if (i && (n.memoizedState = e, zt = !0), n = n.queue, Sd(uv.bind(null, a, n, t), [
      t
    ]), t = n.getSnapshot !== l || i || Nt !== null && (Nt.memoizedState.tag & 1) !== 0, Xn(
      t ? 9 : 8,
      { destroy: void 0 },
      nv.bind(null, a, n, e, l),
      null
    ), t) {
      if (a.flags |= 2048, et === null) throw Error(S(349));
      u || (be & 127) !== 0 || av(a, l, e);
    }
    return e;
  }
  function av(t, l, e) {
    t.flags |= 16384, t = { getSnapshot: l, value: e }, l = L.updateQueue, l === null ? (l = yf(), L.updateQueue = l, l.stores = [t]) : (e = l.stores, e === null ? l.stores = [t] : e.push(t));
  }
  function nv(t, l, e, a) {
    l.value = e, l.getSnapshot = a, iv(l) && cv(t);
  }
  function uv(t, l, e) {
    return e(function() {
      iv(l) && cv(t);
    });
  }
  function iv(t) {
    var l = t.getSnapshot;
    t = t.value;
    try {
      var e = l();
      return !yl(t, e);
    } catch {
      return !0;
    }
  }
  function cv(t) {
    var l = $a(t, 2);
    l !== null && nl(l, t, 2);
  }
  function fs(t) {
    var l = It();
    if (typeof t == "function") {
      var e = t;
      if (t = e(), Xa) {
        Le(!0);
        try {
          e();
        } finally {
          Le(!1);
        }
      }
    }
    return l.memoizedState = l.baseState = t, l.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: Se,
      lastRenderedState: t
    }, l;
  }
  function fv(t, l, e, a) {
    return t.baseState = e, bd(
      t,
      lt,
      typeof a == "function" ? a : Se
    );
  }
  function cb(t, l, e, a, n) {
    if (bf(t)) throw Error(S(485));
    if (t = l.action, t !== null) {
      var u = {
        payload: n,
        action: t,
        next: null,
        isTransition: !0,
        status: "pending",
        value: null,
        reason: null,
        listeners: [],
        then: function(i) {
          u.listeners.push(i);
        }
      };
      H.T !== null ? e(!0) : u.isTransition = !1, a(u), e = l.pending, e === null ? (u.next = l.pending = u, ov(l, u)) : (u.next = e.next, l.pending = e.next = u);
    }
  }
  function ov(t, l) {
    var e = l.action, a = l.payload, n = t.state;
    if (l.isTransition) {
      var u = H.T, i = {};
      i.types = u !== null ? u.types : null, H.T = i;
      try {
        var c = e(n, a), f = H.S;
        f !== null && f(i, c), Wm(t, l, c);
      } catch (o) {
        os(t, l, o);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), H.T = u;
      }
    } else
      try {
        u = e(n, a), Wm(t, l, u);
      } catch (o) {
        os(t, l, o);
      }
  }
  function Wm(t, l, e) {
    e !== null && typeof e == "object" && typeof e.then == "function" ? e.then(
      function(a) {
        Fm(t, l, a);
      },
      function(a) {
        return os(t, l, a);
      }
    ) : Fm(t, l, e);
  }
  function Fm(t, l, e) {
    l.status = "fulfilled", l.value = e, sv(l), t.state = e, l = t.pending, l !== null && (e = l.next, e === l ? t.pending = null : (e = e.next, l.next = e, ov(t, e)));
  }
  function os(t, l, e) {
    var a = t.pending;
    if (t.pending = null, a !== null) {
      a = a.next;
      do
        l.status = "rejected", l.reason = e, sv(l), l = l.next;
      while (l !== a);
    }
    t.action = null;
  }
  function sv(t) {
    t = t.listeners;
    for (var l = 0; l < t.length; l++) (0, t[l])();
  }
  function dv(t, l) {
    return l;
  }
  function Im(t, l) {
    if (j) {
      var e = et.formState;
      if (e !== null) {
        t: {
          var a = L;
          if (j) {
            if (ft) {
              l: {
                for (var n = ft, u = Ol; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break l;
                  }
                  if (n = _l(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break l;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                ft = _l(
                  n.nextSibling
                ), a = n.data === "F!";
                break t;
              }
            }
            aa(a);
          }
          a = !1;
        }
        a && (l = e[0]);
      }
    }
    return e = It(), e.memoizedState = e.baseState = l, a = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: dv,
      lastRenderedState: l
    }, e.queue = a, e = _v.bind(
      null,
      L,
      a
    ), a.dispatch = e, a = fs(!1), u = zd.bind(
      null,
      L,
      !1,
      a.queue
    ), a = It(), n = {
      state: l,
      dispatch: null,
      action: t,
      pending: null
    }, a.queue = n, e = cb.bind(
      null,
      L,
      n,
      u,
      e
    ), n.dispatch = e, a.memoizedState = t, [l, e, !1];
  }
  function Pm(t) {
    var l = St();
    return rv(l, lt, t);
  }
  function rv(t, l, e) {
    if (l = bd(
      t,
      l,
      dv
    )[0], t = bc(Se)[0], typeof l == "object" && l !== null && typeof l.then == "function")
      try {
        var a = bi(l);
      } catch (i) {
        throw i === lu ? vf : i;
      }
    else a = l;
    l = St();
    var n = l.queue, u = n.dispatch;
    return e !== l.memoizedState && (L.flags |= 2048, Xn(
      9,
      { destroy: void 0 },
      fb.bind(null, n, e),
      null
    )), [a, u, t];
  }
  function fb(t, l) {
    t.action = l;
  }
  function t0(t) {
    var l = St(), e = lt;
    if (e !== null)
      return rv(l, e, t);
    St(), l = l.memoizedState, e = St();
    var a = e.queue.dispatch;
    return e.memoizedState = t, [l, a, !1];
  }
  function Xn(t, l, e, a) {
    return t = { tag: t, create: e, deps: a, inst: l, next: null }, l = L.updateQueue, l === null && (l = yf(), L.updateQueue = l), e = l.lastEffect, e === null ? l.lastEffect = t.next = t : (a = e.next, e.next = t, t.next = a, l.lastEffect = t), t;
  }
  function mv() {
    return St().memoizedState;
  }
  function Sc(t, l, e, a) {
    var n = It();
    L.flags |= t, n.memoizedState = Xn(
      1 | l,
      { destroy: void 0 },
      e,
      a === void 0 ? null : a
    );
  }
  function pf(t, l, e, a) {
    var n = St();
    a = a === void 0 ? null : a;
    var u = n.memoizedState.inst;
    lt !== null && a !== null && md(a, lt.memoizedState.deps) ? n.memoizedState = Xn(l, u, e, a) : (L.flags |= t, n.memoizedState = Xn(
      1 | l,
      u,
      e,
      a
    ));
  }
  function l0(t, l) {
    Sc(8390656, 8, t, l);
  }
  function Sd(t, l) {
    pf(2048, 8, t, l);
  }
  function ob(t) {
    L.flags |= 4;
    var l = L.updateQueue;
    if (l === null)
      l = yf(), L.updateQueue = l, l.events = [t];
    else {
      var e = l.events;
      e === null ? l.events = [t] : e.push(t);
    }
  }
  function hv(t) {
    var l = St().memoizedState;
    return ob({ ref: l, nextImpl: t }), function() {
      if (($ & 2) !== 0) throw Error(S(440));
      return l.impl.apply(void 0, arguments);
    };
  }
  function vv(t, l) {
    return pf(4, 2, t, l);
  }
  function yv(t, l) {
    return pf(4, 4, t, l);
  }
  function gv(t, l) {
    if (typeof l == "function") {
      t = t();
      var e = l(t);
      return function() {
        typeof e == "function" ? e() : l(null);
      };
    }
    if (l != null)
      return t = t(), l.current = t, function() {
        l.current = null;
      };
  }
  function pv(t, l, e) {
    e = e != null ? e.concat([t]) : null, pf(4, 4, gv.bind(null, l, t), e);
  }
  function Td() {
  }
  function bv(t, l) {
    var e = St();
    l = l === void 0 ? null : l;
    var a = e.memoizedState;
    return l !== null && md(l, a[1]) ? a[0] : (e.memoizedState = [t, l], t);
  }
  function Sv(t, l) {
    var e = St();
    l = l === void 0 ? null : l;
    var a = e.memoizedState;
    if (l !== null && md(l, a[1]))
      return a[0];
    if (a = t(), Xa) {
      Le(!0);
      try {
        t();
      } finally {
        Le(!1);
      }
    }
    return e.memoizedState = [a, l], a;
  }
  function Nd(t, l, e) {
    return e === void 0 || (be & 1073741824) !== 0 && (K & 261930) === 0 ? t.memoizedState = l : (t.memoizedState = e, t = ry(), L.lanes |= t, ia |= t, e);
  }
  function Tv(t, l, e, a) {
    return yl(e, l) ? e : na.current !== null ? (t = Nd(t, e, a), yl(t, l) || (zt = !0), t) : (be & 106) === 0 || (be & 1073741824) !== 0 && (K & 261930) === 0 ? (zt = !0, t.memoizedState = e) : (t = ry(), L.lanes |= t, ia |= t, l);
  }
  function Nv(t, l, e, a, n) {
    var u = W.p;
    W.p = u !== 0 && 8 > u ? u : 8;
    var i = H.T, c = {};
    c.types = i !== null ? i.types : null, H.T = c, zd(t, !1, l, e);
    try {
      var f = n(), o = H.S;
      if (o !== null && o(c, f), f !== null && typeof f == "object" && typeof f.then == "function") {
        var d = nb(
          f,
          a
        );
        Qu(
          t,
          l,
          d,
          vl(t)
        );
      } else
        Qu(
          t,
          l,
          a,
          vl(t)
        );
    } catch (y) {
      Qu(
        t,
        l,
        { then: function() {
        }, status: "rejected", reason: y },
        vl()
      );
    } finally {
      W.p = u, i !== null && c.types !== null && (i.types = c.types), H.T = i;
    }
  }
  function sb() {
  }
  function ss(t, l, e, a) {
    if (t.tag !== 5) throw Error(S(476));
    var n = Ev(t).queue;
    Nv(
      t,
      n,
      l,
      Ua,
      e === null ? sb : function() {
        return zv(t), e(a);
      }
    );
  }
  function Ev(t) {
    var l = t.memoizedState;
    if (l !== null) return l;
    l = {
      memoizedState: Ua,
      baseState: Ua,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: Se,
        lastRenderedState: Ua
      },
      next: null
    };
    var e = {};
    return l.next = {
      memoizedState: e,
      baseState: e,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: Se,
        lastRenderedState: e
      },
      next: null
    }, t.memoizedState = l, t = t.alternate, t !== null && (t.memoizedState = l), l;
  }
  function zv(t) {
    var l = Ev(t);
    l.next === null && (l = t.alternate.memoizedState), Qu(
      t,
      l.next.queue,
      {},
      vl()
    );
  }
  function Ed() {
    return qt(Wn);
  }
  function wv() {
    return St().memoizedState;
  }
  function Ov() {
    return St().memoizedState;
  }
  function db(t) {
    for (var l = t.return; l !== null; ) {
      switch (l.tag) {
        case 24:
        case 3:
          var e = vl();
          t = Je(e);
          var a = $e(l, t, e);
          a !== null && (nl(a, l, e), Gu(a, l, e)), l = { cache: cd() }, t.payload = l;
          return;
      }
      l = l.return;
    }
  }
  function rb(t, l, e) {
    var a = vl();
    e = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: e,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, bf(t) ? Av(l, e) : (e = nd(t, l, e, a), e !== null && (nl(e, t, a), Cv(e, l, a)));
  }
  function _v(t, l, e) {
    var a = vl();
    Qu(t, l, e, a);
  }
  function Qu(t, l, e, a) {
    var n = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: e,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (bf(t)) Av(l, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = l.lastRenderedReducer, u !== null))
        try {
          var i = l.lastRenderedState, c = u(i, e);
          if (n.hasEagerState = !0, n.eagerState = c, yl(c, i))
            return mf(t, l, n, 0), et === null && rf(), !1;
        } catch {
        }
      if (e = nd(t, l, n, a), e !== null)
        return nl(e, t, a), Cv(e, l, a), !0;
    }
    return !1;
  }
  function zd(t, l, e, a) {
    if (a = {
      lane: 2,
      revertLane: Hd(),
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, bf(t)) {
      if (l) throw Error(S(479));
    } else
      l = nd(
        t,
        e,
        a,
        2
      ), l !== null && nl(l, t, 2);
  }
  function bf(t) {
    var l = t.alternate;
    return t === L || l !== null && l === L;
  }
  function Av(t, l) {
    Hn = Qc = !0;
    var e = t.pending;
    e === null ? l.next = l : (l.next = e.next, e.next = l), t.pending = l;
  }
  function Cv(t, l, e) {
    if ((e & 4194048) !== 0) {
      var a = l.lanes;
      a &= t.pendingLanes, e |= a, l.lanes = e, mh(t, e);
    }
  }
  var Zc = {
    readContext: qt,
    use: gf,
    useCallback: gt,
    useContext: gt,
    useEffect: gt,
    useImperativeHandle: gt,
    useLayoutEffect: gt,
    useInsertionEffect: gt,
    useMemo: gt,
    useReducer: gt,
    useRef: gt,
    useState: gt,
    useDebugValue: gt,
    useDeferredValue: gt,
    useTransition: gt,
    useSyncExternalStore: gt,
    useId: gt,
    useHostTransitionStatus: gt,
    useFormState: gt,
    useActionState: gt,
    useOptimistic: gt,
    useMemoCache: gt,
    useCacheRefresh: gt,
    useEffectEvent: gt
  }, Dv = {
    readContext: qt,
    use: gf,
    useCallback: function(t, l) {
      return It().memoizedState = [
        t,
        l === void 0 ? null : l
      ], t;
    },
    useContext: qt,
    useEffect: l0,
    useImperativeHandle: function(t, l, e) {
      e = e != null ? e.concat([t]) : null, Sc(
        4194308,
        4,
        gv.bind(null, l, t),
        e
      );
    },
    useLayoutEffect: function(t, l) {
      return Sc(4194308, 4, t, l);
    },
    useInsertionEffect: function(t, l) {
      Sc(4, 2, t, l);
    },
    useMemo: function(t, l) {
      var e = It();
      l = l === void 0 ? null : l;
      var a = t();
      if (Xa) {
        Le(!0);
        try {
          t();
        } finally {
          Le(!1);
        }
      }
      return e.memoizedState = [a, l], a;
    },
    useReducer: function(t, l, e) {
      var a = It();
      if (e !== void 0) {
        var n = e(l);
        if (Xa) {
          Le(!0);
          try {
            e(l);
          } finally {
            Le(!1);
          }
        }
      } else n = l;
      return a.memoizedState = a.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, a.queue = t, t = t.dispatch = rb.bind(
        null,
        L,
        t
      ), [a.memoizedState, t];
    },
    useRef: function(t) {
      var l = It();
      return t = { current: t }, l.memoizedState = t;
    },
    useState: function(t) {
      t = fs(t);
      var l = t.queue, e = _v.bind(null, L, l);
      return l.dispatch = e, [t.memoizedState, e];
    },
    useDebugValue: Td,
    useDeferredValue: function(t, l) {
      var e = It();
      return Nd(e, t, l);
    },
    useTransition: function() {
      var t = fs(!1);
      return t = Nv.bind(
        null,
        L,
        t.queue,
        !0,
        !1
      ), It().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, l, e) {
      var a = L, n = It();
      if (j) {
        if (e === void 0)
          throw Error(S(407));
        e = e();
      } else {
        if (e = l(), et === null)
          throw Error(S(349));
        (K & 127) !== 0 || av(a, l, e);
      }
      n.memoizedState = e;
      var u = { value: e, getSnapshot: l };
      return n.queue = u, l0(uv.bind(null, a, u, t), [
        t
      ]), a.flags |= 2048, Xn(
        9,
        { destroy: void 0 },
        nv.bind(
          null,
          a,
          u,
          e,
          l
        ),
        null
      ), e;
    },
    useId: function() {
      var t = It(), l = et.identifierPrefix;
      if (j) {
        var e = Fl, a = Wl;
        e = (a & ~(1 << 32 - hl(a) - 1)).toString(32) + e, l = "_" + l + "R_" + e, e = Vc++, 0 < e && (l += "H" + e.toString(32)), l += "_";
      } else
        e = ub++, l = "_" + l + "r_" + e.toString(32) + "_";
      return t.memoizedState = l;
    },
    useHostTransitionStatus: Ed,
    useFormState: Im,
    useActionState: Im,
    useOptimistic: function(t) {
      var l = It();
      l.memoizedState = l.baseState = t;
      var e = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: null,
        lastRenderedState: null
      };
      return l.queue = e, l = zd.bind(
        null,
        L,
        !0,
        e
      ), e.dispatch = l, [t, l];
    },
    useMemoCache: pd,
    useCacheRefresh: function() {
      return It().memoizedState = db.bind(
        null,
        L
      );
    },
    useEffectEvent: function(t) {
      var l = It(), e = { impl: t };
      return l.memoizedState = e, function() {
        if (($ & 2) !== 0)
          throw Error(S(440));
        return e.impl.apply(void 0, arguments);
      };
    }
  }, Mv = {
    readContext: qt,
    use: gf,
    useCallback: bv,
    useContext: qt,
    useEffect: Sd,
    useImperativeHandle: pv,
    useInsertionEffect: vv,
    useLayoutEffect: yv,
    useMemo: Sv,
    useReducer: bc,
    useRef: mv,
    useState: function() {
      return bc(Se);
    },
    useDebugValue: Td,
    useDeferredValue: function(t, l) {
      var e = St();
      return Tv(
        e,
        lt.memoizedState,
        t,
        l
      );
    },
    useTransition: function() {
      var t = bc(Se)[0], l = St().memoizedState;
      return [
        typeof t == "boolean" ? t : bi(t),
        l
      ];
    },
    useSyncExternalStore: ev,
    useId: wv,
    useHostTransitionStatus: Ed,
    useFormState: Pm,
    useActionState: Pm,
    useOptimistic: function(t, l) {
      var e = St();
      return fv(e, lt, t, l);
    },
    useMemoCache: pd,
    useCacheRefresh: Ov,
    useEffectEvent: hv
  }, mb = {
    readContext: qt,
    use: gf,
    useCallback: bv,
    useContext: qt,
    useEffect: Sd,
    useImperativeHandle: pv,
    useInsertionEffect: vv,
    useLayoutEffect: yv,
    useMemo: Sv,
    useReducer: So,
    useRef: mv,
    useState: function() {
      return So(Se);
    },
    useDebugValue: Td,
    useDeferredValue: function(t, l) {
      var e = St();
      return lt === null ? Nd(e, t, l) : Tv(
        e,
        lt.memoizedState,
        t,
        l
      );
    },
    useTransition: function() {
      var t = So(Se)[0], l = St().memoizedState;
      return [
        typeof t == "boolean" ? t : bi(t),
        l
      ];
    },
    useSyncExternalStore: ev,
    useId: wv,
    useHostTransitionStatus: Ed,
    useFormState: t0,
    useActionState: t0,
    useOptimistic: function(t, l) {
      var e = St();
      return lt !== null ? fv(e, lt, t, l) : (e.baseState = t, [t, e.queue.dispatch]);
    },
    useMemoCache: pd,
    useCacheRefresh: Ov,
    useEffectEvent: hv
  };
  function To(t, l, e, a) {
    l = t.memoizedState, e = e(a, l), e = e == null ? l : at({}, l, e), t.memoizedState = e, t.lanes === 0 && (t.updateQueue.baseState = e);
  }
  var ds = {
    enqueueSetState: function(t, l, e) {
      t = t._reactInternals;
      var a = vl(), n = Je(a);
      n.payload = l, e != null && (n.callback = e), l = $e(t, n, a), l !== null && (nl(l, t, a), Gu(l, t, a));
    },
    enqueueReplaceState: function(t, l, e) {
      t = t._reactInternals;
      var a = vl(), n = Je(a);
      n.tag = 1, n.payload = l, e != null && (n.callback = e), l = $e(t, n, a), l !== null && (nl(l, t, a), Gu(l, t, a));
    },
    enqueueForceUpdate: function(t, l) {
      t = t._reactInternals;
      var e = vl(), a = Je(e);
      a.tag = 2, l != null && (a.callback = l), l = $e(t, a, e), l !== null && (nl(l, t, e), Gu(l, t, e));
    }
  };
  function e0(t, l, e, a, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(a, u, i) : l.prototype && l.prototype.isPureReactComponent ? !Pu(e, a) || !Pu(n, u) : !0;
  }
  function a0(t, l, e, a) {
    t = l.state, typeof l.componentWillReceiveProps == "function" && l.componentWillReceiveProps(e, a), typeof l.UNSAFE_componentWillReceiveProps == "function" && l.UNSAFE_componentWillReceiveProps(e, a), l.state !== t && ds.enqueueReplaceState(l, l.state, null);
  }
  function Qa(t, l) {
    var e = l;
    if ("ref" in l) {
      e = {};
      for (var a in l)
        a !== "ref" && (e[a] = l[a]);
    }
    if (t = t.defaultProps) {
      e === l && (e = at({}, e));
      for (var n in t)
        e[n] === void 0 && (e[n] = t[n]);
    }
    return e;
  }
  function Bv(t) {
    qc(t);
  }
  function Uv(t) {
    console.error(t);
  }
  function Rv(t) {
    qc(t);
  }
  function Kc(t, l) {
    try {
      var e = t.onUncaughtError;
      e(l.value, { componentStack: l.stack });
    } catch (a) {
      setTimeout(function() {
        throw a;
      });
    }
  }
  function n0(t, l, e) {
    try {
      var a = t.onCaughtError;
      a(e.value, {
        componentStack: e.stack,
        errorBoundary: l.tag === 1 ? l.stateNode : null
      });
    } catch (n) {
      setTimeout(function() {
        throw n;
      });
    }
  }
  function rs(t, l, e) {
    return e = Je(e), e.tag = 3, e.payload = { element: null }, e.callback = function() {
      Kc(t, l);
    }, e;
  }
  function Hv(t) {
    return t = Je(t), t.tag = 3, t;
  }
  function qv(t, l, e, a) {
    var n = e.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = a.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        n0(l, e, a);
      };
    }
    var i = e.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      n0(l, e, a), typeof n != "function" && (Ie === null ? Ie = /* @__PURE__ */ new Set([this]) : Ie.add(this));
      var c = a.stack;
      this.componentDidCatch(a.value, {
        componentStack: c !== null ? c : ""
      });
    });
  }
  function hb(t, l, e, a, n) {
    if (e.flags |= 32768, a !== null && typeof a == "object" && typeof a.then == "function") {
      if (l = e.alternate, l !== null && ka(
        l,
        e,
        n,
        !0
      ), e = Lt.current, e !== null) {
        switch (e.tag) {
          case 31:
          case 13:
          case 19:
            return Qt === null ? lf() : e.alternate === null && pt === 0 && (pt = 3), e.flags &= -257, e.flags |= 65536, e.lanes = n, a === Gc ? e.flags |= 16384 : (l = e.updateQueue, l === null ? e.updateQueue = /* @__PURE__ */ new Set([a]) : l.add(a), Ao(t, a, n)), !1;
          case 22:
            return e.flags |= 65536, a === Gc ? e.flags |= 16384 : (l = e.updateQueue, l === null ? (l = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([a])
            }, e.updateQueue = l) : (e = l.retryQueue, e === null ? l.retryQueue = /* @__PURE__ */ new Set([a]) : e.add(a)), Ao(t, a, n)), !1;
        }
        throw Error(S(435, e.tag));
      }
      return Ao(t, a, n), lf(), !1;
    }
    if (j)
      return l = Lt.current, l !== null ? ((l.flags & 65536) === 0 && (l.flags |= 256), l.flags |= 65536, l.lanes = n, a !== ts && (t = Error(S(422), { cause: a }), li(wl(t, e)))) : (a !== ts && (l = Error(S(423), {
        cause: a
      }), li(
        wl(l, e)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, a = wl(a, e), n = rs(
        t.stateNode,
        a,
        n
      ), bo(t, n), pt !== 4 && (pt = 2)), !1;
    var u = Error(S(520), { cause: a });
    if (u = wl(u, e), Ju === null ? Ju = [u] : Ju.push(u), pt !== 4 && (pt = 2), l === null) return !0;
    a = wl(a, e), e = l;
    do {
      switch (e.tag) {
        case 3:
          return e.flags |= 65536, t = n & -n, e.lanes |= t, t = rs(e.stateNode, a, t), bo(e, t), !1;
        case 1:
          if (l = e.type, u = e.stateNode, (e.flags & 128) === 0 && (typeof l.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (Ie === null || !Ie.has(u))))
            return e.flags |= 65536, n &= -n, e.lanes |= n, n = Hv(n), qv(
              n,
              t,
              e,
              a
            ), bo(e, n), !1;
          break;
        case 22:
          if (e.memoizedState !== null)
            return e.flags |= 65536, !1;
      }
      e = e.return;
    } while (e !== null);
    return !1;
  }
  var wd = Error(S(461)), zt = !1;
  function wt(t, l, e, a) {
    l.child = t === null ? Wh(l, null, e, a) : ja(
      l,
      t.child,
      e,
      a
    );
  }
  function u0(t, l, e, a, n) {
    e = e.render;
    var u = l.ref;
    if ("ref" in a) {
      var i = {};
      for (var c in a)
        c !== "ref" && (i[c] = a[c]);
    } else i = a;
    return La(l), a = hd(
      t,
      l,
      e,
      i,
      u,
      n
    ), c = vd(), t !== null && !zt ? (yd(t, l, n), Te(t, l, n)) : (j && c && hf(l), l.flags |= 1, wt(t, l, a, n), l.child);
  }
  function i0(t, l, e, a, n) {
    if (t === null) {
      var u = e.type;
      return typeof u == "function" && !ud(u) && u.defaultProps === void 0 && e.compare === null ? (l.tag = 15, l.type = u, xv(
        t,
        l,
        u,
        a,
        n
      )) : (t = yc(
        e.type,
        null,
        a,
        l,
        l.mode,
        n
      ), t.ref = l.ref, t.return = l, l.child = t);
    }
    if (u = t.child, !_d(t, n)) {
      var i = u.memoizedProps;
      if (e = e.compare, e = e !== null ? e : Pu, e(i, a) && t.ref === l.ref)
        return Te(t, l, n);
    }
    return l.flags |= 1, t = ve(u, a), t.ref = l.ref, t.return = l, l.child = t;
  }
  function xv(t, l, e, a, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (Pu(u, a) && t.ref === l.ref)
        if (zt = !1, l.pendingProps = a = u, _d(t, n))
          (t.flags & 131072) !== 0 && (zt = !0);
        else
          return l.lanes = t.lanes, Te(t, l, n);
    }
    return ms(
      t,
      l,
      e,
      a,
      n
    );
  }
  function Yv(t, l, e, a) {
    var n = a.children, u = t !== null ? t.memoizedState : null;
    if (t === null && l.stateNode === null && (l.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), a.mode === "hidden") {
      if ((l.flags & 128) !== 0) {
        if (u = u !== null ? u.baseLanes | e : e, t !== null) {
          for (a = l.child = t.child, n = 0; a !== null; )
            n = n | a.lanes | a.childLanes, a = a.sibling;
          a = n & ~u;
        } else a = 0, l.child = null;
        return c0(
          t,
          l,
          u,
          e,
          a
        );
      }
      if ((e & 536870912) !== 0)
        l.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && pc(
          l,
          u !== null ? u.cachePool : null
        ), u !== null ? $m(l, u) : is(), Ph(l);
      else
        return a = l.lanes = 536870912, c0(
          t,
          l,
          u !== null ? u.baseLanes | e : e,
          e,
          a
        );
    } else
      u !== null ? (pc(l, u.cachePool), $m(l, u), Fe(), l.memoizedState = null) : (t !== null && pc(l, null), is(), Fe());
    return wt(t, l, n, e), l.child;
  }
  function Vu(t, l) {
    return t !== null && t.tag === 22 || l.stateNode !== null || (l.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), l.sibling;
  }
  function c0(t, l, e, a, n) {
    var u = fd();
    return u = u === null ? null : { parent: Et._currentValue, pool: u }, l.memoizedState = {
      baseLanes: e,
      cachePool: u
    }, t !== null && pc(l, null), is(), Ph(l), t !== null && ka(t, l, a, !0), l.childLanes = n, null;
  }
  function Tc(t, l) {
    return l = Sf(
      { mode: l.mode, children: l.children },
      t.mode
    ), l.ref = t.ref, t.child = l, l.return = t, l;
  }
  function f0(t, l, e) {
    return ja(l, t.child, null, e), t = Tc(l, l.pendingProps), t.flags |= 2, ol(l), l.memoizedState = null, t;
  }
  function vb(t, l, e) {
    var a = l.pendingProps, n = (l.flags & 128) !== 0;
    if (l.flags &= -129, t === null) {
      if (j) {
        if (a.mode === "hidden")
          return t = Tc(l, a), l.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, Vu(null, t);
        if (cs(l), (t = ft) ? (t = Yy(
          t,
          Ol
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (l.memoizedState = {
          dehydrated: t,
          treeContext: ea !== null ? { id: Wl, overflow: Fl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, e = Xh(t), e.return = l, l.child = e, Bt = l, ft = null)) : t = null, t === null) throw aa(l);
        return l.lanes = 536870912, null;
      }
      return Tc(l, a);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (cs(l), n)
        if (l.flags & 256)
          l.flags &= -257, l = f0(
            t,
            l,
            e
          );
        else if (l.memoizedState !== null)
          l.child = t.child, l.flags |= 128, l = null;
        else throw Error(S(558));
      else if (zt || ka(t, l, e, !1), n = (e & t.childLanes) !== 0, zt || n) {
        if (na.current === null) {
          if (a = et, a !== null && (i = hh(a, e), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, $a(t, i), nl(a, t, i), wd;
          lf();
        }
        l = f0(
          t,
          l,
          e
        );
      } else
        t = u.treeContext, ft = _l(i.nextSibling), Bt = l, j = !0, Ke = null, Ol = !1, t !== null && Vh(l, t), l = Tc(l, a), l.flags |= 134221824;
      return l;
    }
    return t = ve(t.child, {
      mode: a.mode,
      children: a.children
    }), t.ref = l.ref, l.child = t, t.return = l, t;
  }
  function vn(t, l) {
    var e = l.ref;
    if (e === null)
      t !== null && t.ref !== null && (l.flags |= 4194816);
    else {
      if (typeof e != "function" && typeof e != "object")
        throw Error(S(284));
      (t === null || t.ref !== e) && (l.flags |= 4194816);
    }
  }
  function ms(t, l, e, a, n) {
    return La(l), e = hd(
      t,
      l,
      e,
      a,
      void 0,
      n
    ), a = vd(), t !== null && !zt ? (yd(t, l, n), Te(t, l, n)) : (j && a && hf(l), l.flags |= 1, wt(t, l, e, n), l.child);
  }
  function o0(t, l, e, a, n, u) {
    return La(l), l.updateQueue = null, e = lv(
      l,
      a,
      e,
      n
    ), tv(t), a = vd(), t !== null && !zt ? (yd(t, l, u), Te(t, l, u)) : (j && a && hf(l), l.flags |= 1, wt(t, l, e, u), l.child);
  }
  function s0(t, l, e, a, n) {
    if (La(l), l.stateNode === null) {
      var u = On, i = e.contextType;
      typeof i == "object" && i !== null && (u = qt(i)), u = new e(a, u), l.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = ds, l.stateNode = u, u._reactInternals = l, u = l.stateNode, u.props = a, u.state = l.memoizedState, u.refs = {}, sd(l), i = e.contextType, u.context = typeof i == "object" && i !== null ? qt(i) : On, u.state = l.memoizedState, i = e.getDerivedStateFromProps, typeof i == "function" && (To(
        l,
        e,
        i,
        a
      ), u.state = l.memoizedState), typeof e.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && ds.enqueueReplaceState(u, u.state, null), Xu(l, a, u, n), ju(), u.state = l.memoizedState), typeof u.componentDidMount == "function" && (l.flags |= 4194308), a = !0;
    } else if (t === null) {
      u = l.stateNode;
      var c = l.memoizedProps, f = Qa(e, c);
      u.props = f;
      var o = u.context, d = e.contextType;
      i = On, typeof d == "object" && d !== null && (i = qt(d));
      var y = e.getDerivedStateFromProps;
      d = typeof y == "function" || typeof u.getSnapshotBeforeUpdate == "function", c = l.pendingProps !== c, d || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (c || o !== i) && a0(
        l,
        u,
        a,
        i
      ), Ye = !1;
      var r = l.memoizedState;
      u.state = r, Xu(l, a, u, n), ju(), o = l.memoizedState, c || r !== o || Ye ? (typeof y == "function" && (To(
        l,
        e,
        y,
        a
      ), o = l.memoizedState), (f = Ye || e0(
        l,
        e,
        f,
        a,
        r,
        o,
        i
      )) ? (d || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (l.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (l.flags |= 4194308), l.memoizedProps = a, l.memoizedState = o), u.props = a, u.state = o, u.context = i, a = f) : (typeof u.componentDidMount == "function" && (l.flags |= 4194308), a = !1);
    } else {
      u = l.stateNode, ns(t, l), i = l.memoizedProps, d = Qa(e, i), u.props = d, y = l.pendingProps, r = u.context, o = e.contextType, f = On, typeof o == "object" && o !== null && (f = qt(o)), c = e.getDerivedStateFromProps, (o = typeof c == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== y || r !== f) && a0(
        l,
        u,
        a,
        f
      ), Ye = !1, r = l.memoizedState, u.state = r, Xu(l, a, u, n), ju();
      var h = l.memoizedState;
      i !== y || r !== h || Ye || t !== null && t.dependencies !== null && Lc(t.dependencies) ? (typeof c == "function" && (To(
        l,
        e,
        c,
        a
      ), h = l.memoizedState), (d = Ye || e0(
        l,
        e,
        d,
        a,
        r,
        h,
        f
      ) || t !== null && t.dependencies !== null && Lc(t.dependencies)) ? (o || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(a, h, f), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        a,
        h,
        f
      )), typeof u.componentDidUpdate == "function" && (l.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (l.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && r === t.memoizedState || (l.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && r === t.memoizedState || (l.flags |= 1024), l.memoizedProps = a, l.memoizedState = h), u.props = a, u.state = h, u.context = f, a = d) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && r === t.memoizedState || (l.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && r === t.memoizedState || (l.flags |= 1024), a = !1);
    }
    return u = a, vn(t, l), a = (l.flags & 128) !== 0, u || a ? (u = l.stateNode, e = a && typeof e.getDerivedStateFromError != "function" ? null : u.render(), l.flags |= 1, t !== null && a ? (l.child = ja(
      l,
      t.child,
      null,
      n
    ), l.child = ja(
      l,
      null,
      e,
      n
    )) : wt(t, l, e, n), l.memoizedState = u.state, t = l.child) : t = Te(
      t,
      l,
      n
    ), t;
  }
  function d0(t, l, e, a) {
    return Ya(), l.flags |= 256, wt(t, l, e, a), l.child;
  }
  var hs = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function vs(t) {
    return { baseLanes: t, cachePool: Kh() };
  }
  function ys(t, l, e) {
    return t = t !== null ? t.childLanes & ~e : 0, l && (t |= dl), t;
  }
  function kv(t, l, e) {
    var a = l.pendingProps, n = !1, u = (l.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (Yt.current & 2) !== 0), i && (n = !0, l.flags &= -129), i = (l.flags & 32) !== 0, l.flags &= -33, t === null) {
      if (j) {
        if (n ? We(l) : Fe(), (t = ft) ? (t = Yy(
          t,
          Ol
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (l.memoizedState = {
          dehydrated: t,
          treeContext: ea !== null ? { id: Wl, overflow: Fl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, e = Xh(t), e.return = l, l.child = e, Bt = l, ft = null)) : t = null, t === null) throw aa(l);
        return kd(t) ? l.lanes = 32 : l.lanes = 536870912, null;
      }
      return u = a.children, a = a.fallback, n ? (Fe(), n = l.mode, u = Sf(
        { mode: "hidden", children: u },
        n
      ), a = Ra(
        a,
        n,
        e,
        null
      ), u.return = l, a.return = l, u.sibling = a, l.child = u, a = l.child, a.memoizedState = vs(e), a.childLanes = ys(
        t,
        i,
        e
      ), l.memoizedState = hs, Vu(null, a)) : (We(l), Od(l, u));
    }
    var c = t.memoizedState;
    if (c !== null) {
      var f = c.dehydrated;
      if (f !== null)
        return yb(
          t,
          l,
          u,
          i,
          a,
          f,
          c,
          e
        );
    }
    return n ? (Fe(), n = a.fallback, u = l.mode, c = t.child, f = c.sibling, a = ve(c, {
      mode: "hidden",
      children: a.children
    }), a.subtreeFlags = c.subtreeFlags & 1206910976, f !== null ? n = ve(f, n) : (n = Ra(
      n,
      u,
      e,
      null
    ), n.flags |= 2), n.return = l, a.return = l, a.sibling = n, l.child = a, Vu(null, a), a = l.child, n = t.child.memoizedState, n === null ? n = vs(e) : (u = n.cachePool, u !== null ? (c = Et._currentValue, u = u.parent !== c ? { parent: c, pool: c } : u) : u = Kh(), n = {
      baseLanes: n.baseLanes | e,
      cachePool: u
    }), a.memoizedState = n, a.childLanes = ys(
      t,
      i,
      e
    ), l.memoizedState = hs, Vu(t.child, a)) : (We(l), e = t.child, t = e.sibling, e = ve(e, {
      mode: "visible",
      children: a.children
    }), e.return = l, e.sibling = null, t !== null && (i = l.deletions, i === null ? (l.deletions = [t], l.flags |= 16) : i.push(t)), l.child = e, l.memoizedState = null, e);
  }
  function Od(t, l) {
    return l = Sf(
      { mode: "visible", children: l },
      t.mode
    ), l.return = t, t.child = l;
  }
  function Sf(t, l) {
    return t = al(22, t, null, l), t.lanes = 0, t;
  }
  function ec(t, l, e) {
    return ja(l, t.child, null, e), t = Od(
      l,
      l.pendingProps.children
    ), t.flags |= 2, l.memoizedState = null, t;
  }
  function yb(t, l, e, a, n, u, i, c) {
    if (e)
      return l.flags & 256 ? (We(l), l.flags &= -257, ec(
        t,
        l,
        c
      )) : l.memoizedState !== null ? (Fe(), l.child = t.child, l.flags |= 128, null) : (Fe(), u = n.fallback, i = l.mode, n = Sf(
        { mode: "visible", children: n.children },
        i
      ), u = Ra(
        u,
        i,
        c,
        null
      ), u.flags |= 2, n.return = l, u.return = l, n.sibling = u, l.child = n, ja(l, t.child, null, c), n = l.child, n.memoizedState = vs(c), n.childLanes = ys(
        t,
        a,
        c
      ), l.memoizedState = hs, Vu(null, n));
    if (We(l), kd(u)) {
      if (a = u.nextSibling && u.nextSibling.dataset, a) var f = a.dgst;
      return a = f, a !== "" && (n = Error(S(419)), n.stack = "", n.digest = a, li({ value: n, source: null, stack: null })), ec(
        t,
        l,
        c
      );
    }
    if (zt || ka(t, l, c, !1), a = (c & t.childLanes) !== 0, zt || a) {
      if (na.current !== null)
        return ec(
          t,
          l,
          c
        );
      if (a = et, a !== null && (n = hh(
        a,
        c
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, $a(t, n), nl(a, t, n), wd;
      return Gs(u) || lf(), ec(
        t,
        l,
        c
      );
    }
    return Gs(u) ? (l.flags |= 192, l.child = t.child, null) : (t = i.treeContext, ft = _l(u.nextSibling), Bt = l, j = !0, Ke = null, Ol = !1, t !== null && Vh(l, t), l = Od(
      l,
      n.children
    ), l.flags |= 134221824, l);
  }
  function r0(t, l, e) {
    t.lanes |= l;
    var a = t.alternate;
    a !== null && (a.lanes |= l), gc(t.return, l, e);
  }
  function m0(t) {
    for (var l = null; t !== null; ) {
      var e = t.alternate;
      e !== null && Xc(e) === null && (l = t), t = t.sibling;
    }
    return l;
  }
  function ac(t, l, e, a, n, u) {
    var i = t.memoizedState;
    i === null ? t.memoizedState = {
      isBackwards: l,
      rendering: null,
      renderingStartTime: 0,
      last: a,
      tail: e,
      tailMode: n,
      treeForkCount: u
    } : (i.isBackwards = l, i.rendering = null, i.renderingStartTime = 0, i.last = a, i.tail = e, i.tailMode = n, i.treeForkCount = u);
  }
  function No(t) {
    var l = t.child;
    for (t.child = null; l !== null; ) {
      var e = l.sibling;
      l.sibling = t.child, t.child = l, l = e;
    }
  }
  function gs(t, l, e) {
    var a = l.pendingProps, n = a.revealOrder, u = a.tail;
    a = a.children;
    var i = Yt.current;
    if (l.flags & 128)
      return ai(l, i), null;
    var c = (i & 2) !== 0;
    if (c ? (i = i & 1 | 2, l.flags |= 128) : i &= 1, ai(l, i), n === "backwards" && t !== null ? (No(t), wt(t, l, a, e), No(t)) : wt(t, l, a, e), a = j ? ti : 0, !c && t !== null && (t.flags & 128) !== 0)
      t: for (t = l.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && r0(t, e, l);
        else if (t.tag === 19)
          r0(t, e, l);
        else if (t.child !== null) {
          t.child.return = t, t = t.child;
          continue;
        }
        if (t === l) break t;
        for (; t.sibling === null; ) {
          if (t.return === null || t.return === l)
            break t;
          t = t.return;
        }
        t.sibling.return = t.return, t = t.sibling;
      }
    switch (n) {
      case "backwards":
        e = m0(l.child), e === null ? (n = l.child, l.child = null) : (n = e.sibling, e.sibling = null, No(l)), ac(
          l,
          !0,
          n,
          null,
          u,
          a
        );
        break;
      case "unstable_legacy-backwards":
        for (e = null, n = l.child, l.child = null; n !== null; ) {
          if (t = n.alternate, t !== null && Xc(t) === null) {
            l.child = n;
            break;
          }
          t = n.sibling, n.sibling = e, e = n, n = t;
        }
        ac(
          l,
          !0,
          e,
          null,
          u,
          a
        );
        break;
      case "together":
        ac(
          l,
          !1,
          null,
          null,
          void 0,
          a
        );
        break;
      case "independent":
        l.memoizedState = null;
        break;
      default:
        e = m0(l.child), e === null ? (n = l.child, l.child = null) : (n = e.sibling, e.sibling = null), ac(
          l,
          !1,
          n,
          e,
          u,
          a
        );
    }
    return l.child;
  }
  function h0(t, l, e) {
    var a = l.pendingProps;
    return je(l, l.type, a.value), wt(t, l, a.children, e), l.child;
  }
  function Te(t, l, e) {
    if (t !== null && (l.dependencies = t.dependencies), ia |= l.lanes, (e & l.childLanes) === 0)
      if (t !== null) {
        if (ka(
          t,
          l,
          e,
          !1
        ), (e & l.childLanes) === 0)
          return null;
      } else return null;
    if (t !== null && l.child !== t.child)
      throw Error(S(153));
    if (l.child !== null) {
      for (t = l.child, e = ve(t, t.pendingProps), l.child = e, e.return = l; t.sibling !== null; )
        t = t.sibling, e = e.sibling = ve(t, t.pendingProps), e.return = l;
      e.sibling = null;
    }
    return l.child;
  }
  function _d(t, l) {
    return (t.lanes & l) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && Lc(t)));
  }
  function gb(t, l, e) {
    switch (l.tag) {
      case 3:
        Bc(l, l.stateNode.containerInfo), je(l, Et, t.memoizedState.cache), Ya();
        break;
      case 27:
      case 5:
        Qo(l);
        break;
      case 4:
        Bc(l, l.stateNode.containerInfo);
        break;
      case 10:
        je(
          l,
          l.type,
          l.memoizedProps.value
        );
        break;
      case 31:
        if (l.memoizedState !== null)
          return l.flags |= 128, cs(l), null;
        break;
      case 13:
        var a = l.memoizedState;
        if (a !== null) {
          if (a.dehydrated !== null)
            return We(l), l.flags |= 128, null;
          a = ka(
            t,
            l,
            e,
            !1
          );
          var n = l.child.childLanes;
          return a || (e & n) !== 0 ? kv(t, l, e) : (We(l), t = Te(
            t,
            l,
            e
          ), t !== null ? t.sibling : null);
        }
        We(l);
        break;
      case 19:
        if (l.flags & 128)
          return gs(
            t,
            l,
            e
          );
        if (n = (t.flags & 128) !== 0, a = (e & l.childLanes) !== 0, a || (ka(
          t,
          l,
          e,
          !1
        ), a = (e & l.childLanes) !== 0), n) {
          if (a)
            return gs(
              t,
              l,
              e
            );
          l.flags |= 128;
        }
        if (n = l.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), ai(l, Yt.current), a) break;
        return null;
      case 22:
        return l.lanes = 0, Yv(
          t,
          l,
          e,
          l.pendingProps
        );
      case 24:
        je(l, Et, t.memoizedState.cache);
    }
    return Te(t, l, e);
  }
  function Lv(t, l, e) {
    if (t !== null)
      if (t.memoizedProps !== l.pendingProps)
        zt = !0;
      else {
        if (!_d(t, e) && (l.flags & 128) === 0)
          return zt = !1, gb(
            t,
            l,
            e
          );
        zt = (t.flags & 131072) !== 0;
      }
    else
      zt = !1, j && (l.flags & 1048576) !== 0 && Qh(l, ti, l.index);
    switch (l.lanes = 0, l.tag) {
      case 16:
        t: {
          var a = l.pendingProps;
          if (t = Ca(l.elementType), l.type = t, typeof t == "function")
            ud(t) ? (a = Qa(t, a), l.tag = 1, l = s0(
              null,
              l,
              t,
              a,
              e
            )) : (l.tag = 0, l = ms(
              null,
              l,
              t,
              a,
              e
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === Zs) {
                l.tag = 11, l = u0(
                  null,
                  l,
                  t,
                  a,
                  e
                );
                break t;
              } else if (n === Ks) {
                l.tag = 14, l = i0(
                  null,
                  l,
                  t,
                  a,
                  e
                );
                break t;
              } else if (n === Jl) {
                l.tag = 10, l.type = t, l = h0(
                  null,
                  l,
                  e
                );
                break t;
              }
            }
            throw l = jo(t) || t, Error(S(306, l, ""));
          }
        }
        return l;
      case 0:
        return ms(
          t,
          l,
          l.type,
          l.pendingProps,
          e
        );
      case 1:
        return a = l.type, n = Qa(
          a,
          l.pendingProps
        ), s0(
          t,
          l,
          a,
          n,
          e
        );
      case 3:
        t: {
          if (Bc(
            l,
            l.stateNode.containerInfo
          ), t === null) throw Error(S(387));
          a = l.pendingProps;
          var u = l.memoizedState;
          n = u.element, ns(t, l), Xu(l, a, null, e);
          var i = l.memoizedState;
          if (a = i.cache, je(l, Et, a), a !== u.cache && es(
            l,
            [Et],
            e,
            !0
          ), ju(), a = i.element, u.isDehydrated)
            if (u = {
              element: a,
              isDehydrated: !1,
              cache: i.cache
            }, l.updateQueue.baseState = u, l.memoizedState = u, l.flags & 256) {
              l = d0(
                t,
                l,
                a,
                e
              );
              break t;
            } else if (a !== n) {
              n = wl(
                Error(S(424)),
                l
              ), li(n), l = d0(
                t,
                l,
                a,
                e
              );
              break t;
            } else
              for (t = l.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, ft = _l(t.firstChild), Bt = l, j = !0, Ke = null, Ol = !0, e = Wh(
                l,
                null,
                a,
                e
              ), l.child = e; e; )
                e.flags = e.flags & -3 | 134221824, e = e.sibling;
          else {
            if (Ya(), a === n) {
              l = Te(
                t,
                l,
                e
              );
              break t;
            }
            wt(t, l, a, e);
          }
          l = l.child;
        }
        return l;
      case 26:
        return vn(t, l), t === null ? (e = G0(
          l.type,
          null,
          l.pendingProps,
          null
        )) ? l.memoizedState = e : j || (l.stateNode = Cy(
          l.type,
          l.pendingProps,
          Ze.current,
          l
        )) : l.memoizedState = G0(
          l.type,
          t.memoizedProps,
          l.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return Qo(l), t === null && j && (a = l.stateNode = ky(
          l.type,
          l.pendingProps,
          Ze.current
        ), Bt = l, Ol = !0, n = ft, fa(l.type) ? (js = n, ft = _l(a.firstChild)) : ft = n), wt(
          t,
          l,
          l.pendingProps.children,
          e
        ), vn(t, l), t === null && (l.flags |= 4194304), l.child;
      case 5:
        return t === null && j && ((n = a = ft) && (a = oS(
          a,
          l.type,
          l.pendingProps,
          Ol
        ), a !== null ? (l.stateNode = a, Bt = l, ft = _l(a.firstChild), Ol = !1, n = !0) : n = !1), n || aa(l)), Qo(l), n = l.type, u = l.pendingProps, i = t !== null ? t.memoizedProps : null, a = u.children, Ys(n, u) ? a = null : i !== null && Ys(n, i) && (l.flags |= 32), l.memoizedState !== null && (n = hd(
          t,
          l,
          ib,
          null,
          null,
          e
        ), Wn._currentValue = n), vn(t, l), wt(t, l, a, e), l.child;
      case 6:
        return t === null && j && ((t = e = ft) && (e = sS(
          e,
          l.pendingProps,
          Ol
        ), e !== null ? (l.stateNode = e, Bt = l, ft = null, t = !0) : t = !1), t || aa(l)), null;
      case 13:
        return kv(t, l, e);
      case 4:
        return Bc(
          l,
          l.stateNode.containerInfo
        ), a = l.pendingProps, t === null ? l.child = ja(
          l,
          null,
          a,
          e
        ) : wt(t, l, a, e), l.child;
      case 11:
        return u0(
          t,
          l,
          l.type,
          l.pendingProps,
          e
        );
      case 7:
        return a = l.pendingProps, vn(t, l), wt(t, l, a, e), l.child;
      case 8:
        return wt(
          t,
          l,
          l.pendingProps.children,
          e
        ), l.child;
      case 12:
        return wt(
          t,
          l,
          l.pendingProps.children,
          e
        ), l.child;
      case 10:
        return h0(t, l, e);
      case 9:
        return n = l.type._context, a = l.pendingProps.children, La(l), n = qt(n), a = a(n), l.flags |= 1, wt(t, l, a, e), l.child;
      case 14:
        return i0(
          t,
          l,
          l.type,
          l.pendingProps,
          e
        );
      case 15:
        return xv(
          t,
          l,
          l.type,
          l.pendingProps,
          e
        );
      case 19:
        return gs(t, l, e);
      case 31:
        return vb(t, l, e);
      case 22:
        return Yv(
          t,
          l,
          e,
          l.pendingProps
        );
      case 24:
        return La(l), a = qt(Et), t === null ? (n = fd(), n === null && (n = et, u = cd(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= e), n = u), l.memoizedState = { parent: a, cache: n }, sd(l), je(l, Et, n)) : ((t.lanes & e) !== 0 && (ns(t, l), Xu(l, null, null, e), ju()), n = t.memoizedState, u = l.memoizedState, n.parent !== a ? (n = { parent: a, cache: a }, l.memoizedState = n, l.lanes === 0 && (l.memoizedState = l.updateQueue.baseState = n), je(l, Et, a)) : (a = u.cache, je(l, Et, a), a !== n.cache && es(
          l,
          [Et],
          e,
          !0
        ))), wt(
          t,
          l,
          l.pendingProps.children,
          e
        ), l.child;
      case 30:
        return l.stateNode === null && (l.stateNode = {
          autoName: null,
          paired: null,
          clones: null,
          ref: null
        }), a = l.pendingProps, a.name != null && a.name !== "auto" ? l.flags |= t === null ? 18882560 : 18874368 : j && hf(l), t !== null && t.memoizedProps.name !== a.name ? l.flags |= 4194816 : vn(t, l), wt(t, l, a.children, e), l.child;
      case 29:
        throw l.pendingProps;
    }
    throw Error(S(156, l.tag));
  }
  function re(t) {
    t.flags |= 4;
  }
  function Eo(t, l, e, a, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = e === null ? Q0(l, a) : Q0(l, a) && (a.src !== e.src || a.srcSet !== e.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (vy()) t.flags |= 8192;
        else
          throw qa = Gc, od;
    } else t.flags &= -16777217;
  }
  function v0(t, l) {
    if (l.type !== "stylesheet" || (l.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !Xy(l))
      if (vy()) t.flags |= 8192;
      else
        throw qa = Gc, od;
  }
  function nc(t, l) {
    l !== null && (t.flags |= 4), t.flags & 16384 && (l = t.tag !== 22 ? dh() : 536870912, t.lanes |= l, Qn |= l);
  }
  function Au(t, l) {
    if (!j)
      switch (t.tailMode) {
        case "visible":
          break;
        case "collapsed":
          for (var e = t.tail, a = null; e !== null; )
            e.alternate !== null && (a = e), e = e.sibling;
          a === null ? l || t.tail === null ? t.tail = null : t.tail.sibling = null : a.sibling = null;
          break;
        default:
          for (l = t.tail, e = null; l !== null; )
            l.alternate !== null && (e = l), l = l.sibling;
          e === null ? t.tail = null : e.sibling = null;
      }
  }
  function ct(t) {
    var l = t.alternate !== null && t.alternate.child === t.child, e = 0, a = 0;
    if (l)
      for (var n = t.child; n !== null; )
        e |= n.lanes | n.childLanes, a |= n.subtreeFlags & 1206910976, a |= n.flags & 1206910976, n.return = t, n = n.sibling;
    else
      for (n = t.child; n !== null; )
        e |= n.lanes | n.childLanes, a |= n.subtreeFlags, a |= n.flags, n.return = t, n = n.sibling;
    return t.subtreeFlags |= a, t.childLanes = e, l;
  }
  function pb(t, l, e) {
    var a = l.pendingProps;
    switch (id(l), l.tag) {
      case 16:
      case 15:
      case 0:
      case 11:
      case 7:
      case 8:
      case 12:
      case 9:
      case 14:
        return ct(l), null;
      case 1:
        return ct(l), null;
      case 3:
        return e = l.stateNode, a = null, t !== null && (a = t.memoizedState.cache), l.memoizedState.cache !== a && (l.flags |= 2048), ye(Et), Ln(), e.pendingContext && (e.context = e.pendingContext, e.pendingContext = null), (t === null || t.child === null) && (mn(l) ? re(l) : t === null || t.memoizedState.isDehydrated && (l.flags & 256) === 0 || (l.flags |= 1024, po())), ct(l), null;
      case 26:
        var n = l.type, u = l.memoizedState;
        return t === null ? (re(l), u !== null ? (ct(l), v0(l, u)) : (ct(l), Eo(
          l,
          n,
          null,
          a,
          e
        ))) : u ? u !== t.memoizedState ? (re(l), ct(l), v0(l, u)) : (ct(l), l.flags &= -16777217) : (t = t.memoizedProps, t !== a && re(l), ct(l), Eo(
          l,
          n,
          t,
          a,
          e
        )), null;
      case 27:
        if (Uc(l), e = Ze.current, n = l.type, t !== null && l.stateNode != null)
          t.memoizedProps !== a && re(l);
        else {
          if (!a) {
            if (l.stateNode === null)
              throw Error(S(166));
            return ct(l), l.subtreeFlags &= -33554433, null;
          }
          t = Il.current, mn(l) ? jm(l, t) : (t = ky(n, a, e), l.stateNode = t, re(l));
        }
        return ct(l), l.subtreeFlags &= -33554433, null;
      case 5:
        if (Uc(l), n = l.type, t !== null && l.stateNode != null)
          t.memoizedProps !== a && re(l);
        else {
          if (!a) {
            if (l.stateNode === null)
              throw Error(S(166));
            return ct(l), l.subtreeFlags &= -33554433, null;
          }
          if (u = Il.current, mn(l))
            jm(l, u);
          else {
            var i = ci(
              Ze.current
            );
            switch (u) {
              case 1:
                u = i.createElementNS(
                  "http://www.w3.org/2000/svg",
                  n
                );
                break;
              case 2:
                u = i.createElementNS(
                  "http://www.w3.org/1998/Math/MathML",
                  n
                );
                break;
              default:
                switch (n) {
                  case "svg":
                    u = i.createElementNS(
                      "http://www.w3.org/2000/svg",
                      n
                    );
                    break;
                  case "math":
                    u = i.createElementNS(
                      "http://www.w3.org/1998/Math/MathML",
                      n
                    );
                    break;
                  case "script":
                    u = i.createElement("div"), (() => {
                      throw Error("This page makes no HTML from text.");
                    })();
                    break;
                  case "select":
                    u = typeof a.is == "string" ? i.createElement("select", {
                      is: a.is
                    }) : i.createElement("select"), a.multiple ? u.multiple = !0 : a.size && (u.size = a.size);
                    break;
                  default:
                    u = typeof a.is == "string" ? i.createElement(n, { is: a.is }) : i.createElement(n);
                }
            }
            u[Ht] = l, u[il] = a;
            t: for (i = l.child; i !== null; ) {
              if (i.tag === 5 || i.tag === 6)
                u.appendChild(i.stateNode);
              else if (i.tag !== 4 && i.tag !== 27 && i.child !== null) {
                i.child.return = i, i = i.child;
                continue;
              }
              if (i === l) break t;
              for (; i.sibling === null; ) {
                if (i.return === null || i.return === l)
                  break t;
                i = i.return;
              }
              i.sibling.return = i.return, i = i.sibling;
            }
            l.stateNode = u;
            t: switch (kt(u, n, a), n) {
              case "button":
              case "input":
              case "select":
              case "textarea":
                a = !!a.autoFocus;
                break t;
              case "img":
                a = !0;
                break t;
              default:
                a = !1;
            }
            a && re(l);
          }
        }
        return ct(l), l.subtreeFlags &= -33554433, Eo(
          l,
          l.type,
          t === null ? null : t.memoizedProps,
          l.pendingProps,
          e
        ), null;
      case 6:
        if (t && l.stateNode != null)
          t.memoizedProps !== a && re(l);
        else {
          if (typeof a != "string" && l.stateNode === null)
            throw Error(S(166));
          if (t = Ze.current, mn(l)) {
            if (t = l.stateNode, e = l.memoizedProps, a = null, n = Bt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  a = n.memoizedProps;
              }
            t[Ht] = l, t = !!(t.nodeValue === e || a !== null && a.suppressHydrationWarning === !0 || _y(t.nodeValue, e)), t || aa(l, !0);
          } else
            t = ci(t).createTextNode(
              a
            ), t[Ht] = l, l.stateNode = t;
        }
        return ct(l), null;
      case 31:
        if (e = l.memoizedState, t === null || t.memoizedState !== null) {
          if (a = mn(l), e !== null) {
            if (t === null) {
              if (!a) throw Error(S(318));
              if (t = l.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(557));
              t[Ht] = l;
            } else
              Ya(), (l.flags & 128) === 0 && (l.memoizedState = null), l.flags |= 4;
            ct(l), t = !1;
          } else
            e = po(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = e), t = !0;
          if (!t)
            return l.flags & 256 ? (ol(l), l) : (ol(l), null);
          if ((l.flags & 128) !== 0)
            throw Error(S(558));
        }
        return ct(l), null;
      case 13:
        if (a = l.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = mn(l), a !== null && a.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(S(318));
              if (n = l.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(S(317));
              n[Ht] = l;
            } else
              Ya(), (l.flags & 128) === 0 && (l.memoizedState = null), l.flags |= 4;
            ct(l), n = !1;
          } else
            n = po(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return l.flags & 256 ? (ol(l), l) : (ol(l), null);
        }
        return ol(l), (l.flags & 128) !== 0 ? (l.lanes = e, l) : (e = a !== null, t = t !== null && t.memoizedState !== null, e && (a = l.child, n = null, a.alternate !== null && a.alternate.memoizedState !== null && a.alternate.memoizedState.cachePool !== null && (n = a.alternate.memoizedState.cachePool.pool), u = null, a.memoizedState !== null && a.memoizedState.cachePool !== null && (u = a.memoizedState.cachePool.pool), u !== n && (a.flags |= 2048)), e !== t && e && (l.child.flags |= 8192), nc(l, l.updateQueue), ct(l), null);
      case 4:
        return Ln(), t === null && qd(l.stateNode.containerInfo), l.flags |= 67108864, ct(l), null;
      case 10:
        return ye(l.type), ct(l), null;
      case 19:
        if (rd(l), a = l.memoizedState, a === null) return ct(l), null;
        if (n = (l.flags & 128) !== 0, u = a.rendering, u === null)
          if (n) Au(a, !1);
          else {
            if (pt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = l.child; t !== null; ) {
                if (u = Xc(t), u !== null) {
                  for (l.flags |= 128, Au(a, !1), t = u.updateQueue, l.updateQueue = t, nc(l, t), l.subtreeFlags = 0, t = e, e = l.child; e !== null; )
                    jh(e, t), e = e.sibling;
                  return ai(
                    l,
                    Yt.current & 1 | 2
                  ), j && me(l, a.treeForkCount), l.child;
                }
                t = t.sibling;
              }
            a.tail !== null && rl() > Pc && (l.flags |= 128, n = !0, Au(a, !1), l.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = Xc(u), t !== null) {
              if (l.flags |= 128, n = !0, t = t.updateQueue, l.updateQueue = t, nc(l, t), Au(a, !0), a.tail === null && a.tailMode !== "collapsed" && a.tailMode !== "visible" && !u.alternate && !j)
                return ct(l), null;
            } else
              2 * rl() - a.renderingStartTime > Pc && e !== 536870912 && (l.flags |= 128, n = !0, Au(a, !1), l.lanes = 4194304);
          a.isBackwards ? (u.sibling = l.child, l.child = u) : (t = a.last, t !== null ? t.sibling = u : l.child = u, a.last = u);
        }
        if (a.tail !== null) {
          t = a.tail;
          t: {
            for (e = t; e !== null; ) {
              if (e.alternate !== null) {
                e = !1;
                break t;
              }
              e = e.sibling;
            }
            e = !0;
          }
          return a.rendering = t, a.tail = t.sibling, a.renderingStartTime = rl(), t.sibling = null, u = Yt.current, u = n ? u & 1 | 2 : u & 1, a.tailMode === "visible" || a.tailMode === "collapsed" || !e || j ? ai(l, u) : (e = u, ot(Lt, l), ot(Yt, e), Qt === null && (Qt = l)), j && me(l, a.treeForkCount), t;
        }
        return ct(l), null;
      case 22:
      case 23:
        return ol(l), dd(), a = l.memoizedState !== null, t !== null ? t.memoizedState !== null !== a && (l.flags |= 8192) : a && (l.flags |= 8192), a ? (e & 536870912) !== 0 && (l.flags & 128) === 0 && (ct(l), l.subtreeFlags & 6 && (l.flags |= 8192)) : ct(l), e = l.updateQueue, e !== null && nc(l, e.retryQueue), e = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (e = t.memoizedState.cachePool.pool), a = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (a = l.memoizedState.cachePool.pool), a !== e && (l.flags |= 2048), t !== null && xt(Ha), null;
      case 24:
        return e = null, t !== null && (e = t.memoizedState.cache), l.memoizedState.cache !== e && (l.flags |= 2048), ye(Et), ct(l), null;
      case 25:
        return null;
      case 30:
        return l.flags |= 33554432, ct(l), null;
    }
    throw Error(S(156, l.tag));
  }
  function bb(t, l) {
    switch (id(l), l.tag) {
      case 1:
        return t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, l) : null;
      case 3:
        return ye(Et), Ln(), t = l.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (l.flags = t & -65537 | 128, l) : null;
      case 26:
      case 27:
      case 5:
        return Uc(l), null;
      case 31:
        if (l.memoizedState !== null) {
          if (ol(l), l.alternate === null)
            throw Error(S(340));
          Ya();
        }
        return t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, l) : null;
      case 13:
        if (ol(l), t = l.memoizedState, t !== null && t.dehydrated !== null) {
          if (l.alternate === null)
            throw Error(S(340));
          Ya();
        }
        return t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, l) : null;
      case 19:
        return rd(l), t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, t = l.memoizedState, t !== null && (t.rendering = null, t.tail = null), l.flags |= 4, l) : null;
      case 4:
        return Ln(), null;
      case 10:
        return ye(l.type), null;
      case 22:
      case 23:
        return ol(l), dd(), t !== null && xt(Ha), t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, l) : null;
      case 24:
        return ye(Et), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function Gv(t, l) {
    switch (id(l), l.tag) {
      case 3:
        ye(Et), Ln();
        break;
      case 26:
      case 27:
      case 5:
        Uc(l);
        break;
      case 4:
        Ln();
        break;
      case 31:
        l.memoizedState !== null && ol(l);
        break;
      case 13:
        ol(l);
        break;
      case 19:
        rd(l);
        break;
      case 10:
        ye(l.type);
        break;
      case 22:
      case 23:
        ol(l), dd(), t !== null && xt(Ha);
        break;
      case 24:
        ye(Et);
    }
  }
  function Si(t, l) {
    try {
      var e = l.updateQueue, a = e !== null ? e.lastEffect : null;
      if (a !== null) {
        var n = a.next;
        e = n;
        do {
          if ((e.tag & t) === t) {
            a = void 0;
            var u = e.create, i = e.inst;
            a = u(), i.destroy = a;
          }
          e = e.next;
        } while (e !== n);
      }
    } catch (c) {
      tt(l, l.return, c);
    }
  }
  function ua(t, l, e) {
    try {
      var a = l.updateQueue, n = a !== null ? a.lastEffect : null;
      if (n !== null) {
        var u = n.next;
        a = u;
        do {
          if ((a.tag & t) === t) {
            var i = a.inst, c = i.destroy;
            if (c !== void 0) {
              i.destroy = void 0, n = l;
              var f = e, o = c;
              try {
                o();
              } catch (d) {
                tt(
                  n,
                  f,
                  d
                );
              }
            }
          }
          a = a.next;
        } while (a !== u);
      }
    } catch (d) {
      tt(l, l.return, d);
    }
  }
  function jv(t) {
    var l = t.updateQueue;
    if (l !== null) {
      var e = t.stateNode;
      try {
        Ih(l, e);
      } catch (a) {
        tt(t, t.return, a);
      }
    }
  }
  function Xv(t, l, e) {
    e.props = Qa(
      t.type,
      t.memoizedProps
    ), e.state = t.memoizedState;
    try {
      e.componentWillUnmount();
    } catch (a) {
      tt(t, l, a);
    }
  }
  function Zl(t, l) {
    try {
      var e = t.ref;
      if (e !== null) {
        switch (t.tag) {
          case 26:
          case 27:
          case 5:
            var a = t.stateNode;
            break;
          case 30:
            var n = t.stateNode, u = pe(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = Uy(u)), a = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new gl(t);
              ul(
                t.child,
                !1,
                cS,
                i,
                void 0,
                void 0
              ), t.stateNode = i;
            }
            a = t.stateNode;
            break;
          default:
            a = t.stateNode;
        }
        typeof e == "function" ? t.refCleanup = e(a) : e.current = a;
      }
    } catch (c) {
      tt(t, l, c);
    }
  }
  function Rt(t, l) {
    var e = t.ref, a = t.refCleanup;
    if (e !== null)
      if (typeof a == "function")
        try {
          a();
        } catch (n) {
          tt(t, l, n);
        } finally {
          t.refCleanup = null, t = t.alternate, t != null && (t.refCleanup = null);
        }
      else if (typeof e == "function")
        try {
          e(null);
        } catch (n) {
          tt(t, l, n);
        }
      else e.current = null;
  }
  function Jc(t, l) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && l !== null)
      for (var e = 0; e < l.length; e++)
        xy(
          t.stateNode,
          l[e]
        );
  }
  function y0(t) {
    for (var l = t.return; l !== null && (Cd(l) && xy(t.stateNode, l.stateNode), !Ad(l)); )
      l = l.return;
  }
  function Zu(t) {
    for (var l = t.return; l !== null && (Cd(l) && fS(t.stateNode, l.stateNode), !Ad(l)); )
      l = l.return;
  }
  function Ad(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function Cd(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function ps(t) {
    var l = t.type, e = t.memoizedProps, a = t.stateNode;
    try {
      t: switch (l) {
        case "button":
        case "input":
        case "select":
        case "textarea":
          e.autoFocus && a.focus();
          break t;
        case "img":
          e.src ? a.src = e.src : e.srcSet && (a.srcset = e.srcSet);
      }
    } catch (n) {
      tt(t, t.return, n);
    }
  }
  function zo(t, l, e) {
    try {
      var a = t.stateNode;
      Xb(a, t.type, e, l), a[il] = l;
    } catch (n) {
      tt(t, t.return, n);
    }
  }
  function Qv(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && fa(t.type) || t.tag === 4;
  }
  function wo(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || Qv(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && fa(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function bs(t, l, e, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, l ? (e.nodeType === 9 ? e.body : e.nodeName === "HTML" ? e.ownerDocument.body : e).insertBefore(n, l) : (l = e.nodeType === 9 ? e.body : e.nodeName === "HTML" ? e.ownerDocument.body : e, l.appendChild(n), e = e._reactRootContainer, e != null || l.onclick !== null || (l.onclick = $l)), Jc(t, a), J = !0;
    else if (n !== 4 && (n === 27 && (Jc(t, a), a = null, fa(t.type) && (e = t.stateNode, l = null)), t = t.child, t !== null))
      for (bs(
        t,
        l,
        e,
        a
      ), t = t.sibling; t !== null; )
        bs(
          t,
          l,
          e,
          a
        ), t = t.sibling;
  }
  function $c(t, l, e, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, l ? e.insertBefore(n, l) : e.appendChild(n), Jc(t, a), J = !0;
    else if (n !== 4 && (n === 27 && (Jc(t, a), a = null, fa(t.type) && (e = t.stateNode)), t = t.child, t !== null))
      for ($c(
        t,
        l,
        e,
        a
      ), t = t.sibling; t !== null; )
        $c(
          t,
          l,
          e,
          a
        ), t = t.sibling;
  }
  function Vv(t) {
    var l = t.stateNode, e = t.memoizedProps;
    try {
      for (var a = t.type, n = l.attributes; n.length; )
        l.removeAttributeNode(n[0]);
      kt(l, a, e), l[Ht] = t, l[il] = e;
    } catch (u) {
      tt(t, t.return, u);
    }
  }
  var Wc = !1, sl = null;
  function g0(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (Wc = !0);
  }
  var Kl = null;
  function p0() {
    var t = Kl;
    return Kl = null, t;
  }
  var el = 0;
  function eu(t, l, e, a, n) {
    return el = 0, Zv(
      t.child,
      l,
      e,
      a,
      n
    );
  }
  function Zv(t, l, e, a, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (a !== null) {
          var c = ks(i);
          a.push(c), c.view && (u = !0);
        } else
          u || ks(i).view && (u = !0);
        Wc = !0, Dy(
          i,
          el === 0 ? l : l + "_" + el,
          e
        ), el++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || Zv(
        t.child,
        l,
        e,
        a,
        n
      ) && (u = !0));
      t = t.sibling;
    }
    return u;
  }
  function te(t, l) {
    for (; t !== null; )
      t.tag === 5 ? My(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && l || te(
        t.child,
        l
      )), t = t.sibling;
  }
  function Nc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (Nc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var l = t.memoizedProps;
          if (l.name == null || l.name === "auto")
            throw Error(S(544));
          var e = l.name;
          l = ze(l.default, l.share), l !== "none" && (eu(
            t,
            e,
            l,
            null,
            !1
          ) || te(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function Ss(t, l) {
    if (t.tag === 30) {
      var e = t.stateNode, a = t.memoizedProps, n = pe(a, e), u = ze(
        a.default,
        e.paired ? a.share : a.enter
      );
      u !== "none" ? eu(t, n, u, null, !1) ? (Nc(t), e.paired || l || Vn(t, a.onEnter)) : te(t.child, !1) : Nc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Ss(t, l), t = t.sibling;
    else Nc(t);
  }
  function Ts(t) {
    if (sl !== null && sl.size !== 0) {
      var l = sl;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var e = t.memoizedProps, a = e.name;
              if (a != null && a !== "auto") {
                var n = l.get(a);
                if (n !== void 0) {
                  var u = ze(
                    e.default,
                    e.share
                  );
                  if (u !== "none" && (eu(
                    t,
                    a,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, Vn(t, e.onShare)) : te(t.child, !1)), l.delete(a), l.size === 0) break;
                }
              }
            }
            Ts(t);
          }
          t = t.sibling;
        }
    }
  }
  function Ns(t) {
    if (t.tag === 30) {
      var l = t.memoizedProps, e = pe(l, t.stateNode), a = sl !== null ? sl.get(e) : void 0, n = ze(
        l.default,
        a !== void 0 ? l.share : l.exit
      );
      n !== "none" && (eu(t, e, n, null, !1) ? a !== void 0 ? (n = t.stateNode, a.paired = n, n.paired = a, sl.delete(e), Vn(t, l.onShare)) : Vn(t, l.onExit) : te(t.child, !1)), sl !== null && Ts(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Ns(t), t = t.sibling;
    else
      sl !== null && Ts(t);
  }
  function Kv(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var l = t.memoizedProps, e = pe(l, t.stateNode);
        l = ze(l.default, l.update), t.flags &= -5, l !== "none" && eu(
          t,
          e,
          l,
          t.memoizedState = [],
          !1
        );
      } else
        (t.subtreeFlags & 33554432) !== 0 && Kv(t);
      t = t.sibling;
    }
  }
  function Es(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var l = t.stateNode;
            l.paired !== null && (l.paired = null, te(t.child, !1));
          }
          Es(t);
        }
        t = t.sibling;
      }
  }
  function Ec(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, te(t.child, !1), Es(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Ec(t), t = t.sibling;
    else Es(t);
  }
  function Jv(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? te(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && Jv(t), t = t.sibling;
  }
  function Dd(t, l, e, a, n, u, i) {
    for (var c = !1; l !== null; ) {
      if (l.tag === 5) {
        var f = l.stateNode;
        if (u !== null && el < u.length) {
          var o = u[el], d = ks(f);
          (o.view || d.view) && (c = !0);
          var y;
          if (y = (t.flags & 4) === 0)
            if (d.clip) y = !0;
            else {
              y = o.rect;
              var r = d.rect;
              y = y.y !== r.y || y.x !== r.x || y.height !== r.height || y.width !== r.width;
            }
          y && (t.flags |= 4), d.abs ? d = !o.abs : (o = o.rect, d = d.rect, d = o.height !== d.height || o.width !== d.width), d && (t.flags |= 32);
        } else t.flags |= 32;
        (t.flags & 4) !== 0 && Dy(
          f,
          el === 0 ? e : e + "_" + el,
          n
        ), c && (t.flags & 4) !== 0 || (Kl === null && (Kl = []), Kl.push(
          f,
          el === 0 ? a : a + "_" + el,
          l.memoizedProps
        )), el++;
      } else (l.tag !== 22 || l.memoizedState === null) && (l.tag === 30 && i ? t.flags |= l.flags & 32 : Dd(
        t,
        l.child,
        e,
        a,
        n,
        u,
        i
      ) && (c = !0));
      l = l.sibling;
    }
    return c;
  }
  function $v(t, l) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, a = t.stateNode, n = pe(e, a), u = ze(e.default, e.update);
        if (l) {
          a = a.clones;
          var i = a === null ? null : a.map($b);
        } else
          i = t.memoizedState, t.memoizedState = null;
        a = t;
        var c = t.child;
        el = 0, n = Dd(
          a,
          c,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (l || Vn(t, e.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && $v(t, l);
      t = t.sibling;
    }
  }
  var Ct = !1, F = !1, Xl = !1, Oo = !1, b0 = typeof WeakSet == "function" ? WeakSet : Set, Dt = null, Ql = !1, qu = !1, Fc = !1, zs = !1;
  function Sb(t, l, e) {
    if (t = t.containerInfo, qs = Fn, t = Rh(t), ed(t)) {
      if ("selectionStart" in t)
        var a = {
          start: t.selectionStart,
          end: t.selectionEnd
        };
      else
        t: {
          a = (a = t.ownerDocument) && a.defaultView || window;
          var n = a.getSelection && a.getSelection();
          if (n && n.rangeCount !== 0) {
            a = n.anchorNode;
            var u = n.anchorOffset, i = n.focusNode;
            n = n.focusOffset;
            try {
              a.nodeType, i.nodeType;
            } catch {
              a = null;
              break t;
            }
            var c = 0, f = -1, o = -1, d = 0, y = 0, r = t, h = null;
            l: for (; ; ) {
              for (var p; r !== a || u !== 0 && r.nodeType !== 3 || (f = c + u), r !== i || n !== 0 && r.nodeType !== 3 || (o = c + n), r.nodeType === 3 && (c += r.nodeValue.length), (p = r.firstChild) !== null; )
                h = r, r = p;
              for (; ; ) {
                if (r === t) break l;
                if (h === a && ++d === u && (f = c), h === i && ++y === n && (o = c), (p = r.nextSibling) !== null) break;
                r = h, h = r.parentNode;
              }
              r = p;
            }
            a = f === -1 || o === -1 ? null : { start: f, end: o };
          } else a = null;
        }
      a = a || { start: 0, end: 0 };
    } else a = null;
    for (xs = { focusedElem: t, selectionRange: a }, Fn = !1, e = (e & 335544064) === e, Dt = l, l = e ? 9270 : 1024; Dt !== null; ) {
      if (t = Dt, e && (a = t.deletions, a !== null))
        for (u = 0; u < a.length; u++)
          e && Ns(a[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        e && g0(t), uc(e);
      else {
        if (t.tag === 22) {
          if (a = t.alternate, t.memoizedState !== null) {
            a !== null && a.memoizedState === null && e && Ns(a), uc(e);
            continue;
          } else if (a !== null && a.memoizedState !== null) {
            e && g0(t), uc(e);
            continue;
          }
        }
        a = t.child, (t.subtreeFlags & l) !== 0 && a !== null ? (a.return = t, Dt = a) : (e && Kv(t), uc(e));
      }
    }
    sl = null;
  }
  function uc(t) {
    for (; Dt !== null; ) {
      var l = Dt, e = t, a = l.alternate, n = l.flags;
      switch (l.tag) {
        case 0:
        case 11:
        case 15:
          break;
        case 1:
          if ((n & 1024) !== 0 && a !== null) {
            e = void 0, n = a.memoizedProps, a = a.memoizedState;
            var u = l.stateNode;
            try {
              var i = Qa(
                l.type,
                n
              );
              e = u.getSnapshotBeforeUpdate(
                i,
                a
              ), u.__reactInternalSnapshotBeforeUpdate = e;
            } catch (c) {
              tt(l, l.return, c);
            }
          }
          break;
        case 3:
          if ((n & 1024) !== 0) {
            if (a = l.stateNode.containerInfo, e = a.nodeType, e === 9)
              Ls(a);
            else if (e === 1)
              switch (a.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  Ls(a);
                  break;
                default:
                  a.textContent = "";
              }
          }
          break;
        case 5:
        case 26:
        case 27:
        case 6:
        case 4:
        case 17:
          break;
        case 30:
          e && a !== null && (e = pe(
            a.memoizedProps,
            a.stateNode
          ), n = l.memoizedProps, n = ze(n.default, n.update), n !== "none" && eu(
            a,
            e,
            n,
            a.memoizedState = [],
            !0
          ));
          break;
        default:
          if ((n & 1024) !== 0) throw Error(S(163));
      }
      if (a = l.sibling, a !== null) {
        a.return = l.return, Dt = a;
        break;
      }
      Dt = l.return;
    }
  }
  function Wv(t, l, e) {
    var a = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        Vl(t, e), a & 4 && Si(5, e);
        break;
      case 1:
        if (Vl(t, e), a & 4)
          if (t = e.stateNode, l === null)
            try {
              t.componentDidMount();
            } catch (i) {
              tt(e, e.return, i);
            }
          else {
            var n = Qa(
              e.type,
              l.memoizedProps
            );
            l = l.memoizedState;
            try {
              t.componentDidUpdate(
                n,
                l,
                t.__reactInternalSnapshotBeforeUpdate
              );
            } catch (i) {
              tt(
                e,
                e.return,
                i
              );
            }
          }
        a & 64 && jv(e), a & 512 && Zl(e, e.return);
        break;
      case 3:
        if (Vl(t, e), a & 64 && (t = e.updateQueue, t !== null)) {
          if (l = null, e.child !== null)
            switch (e.child.tag) {
              case 27:
              case 5:
                l = e.child.stateNode;
                break;
              case 1:
                l = e.child.stateNode;
            }
          try {
            Ih(t, l);
          } catch (i) {
            tt(e, e.return, i);
          }
        }
        break;
      case 27:
        l === null && a & 4 && Vv(e);
      case 26:
      case 5:
        Vl(t, e), l === null && a & 4 && ps(e), a & 512 && Zl(e, e.return);
        break;
      case 12:
        Vl(t, e);
        break;
      case 31:
        Vl(t, e), a & 4 && ty(t, e);
        break;
      case 13:
        Vl(t, e), a & 4 && ly(t, e), a & 64 && (t = e.memoizedState, t !== null && (t = t.dehydrated, t !== null && (e = Bb.bind(
          null,
          e
        ), dS(t, e))));
        break;
      case 22:
        if (a = e.memoizedState !== null || Ct, !a) {
          var u = l !== null && l.memoizedState !== null || F;
          l = Ct, n = F, Ct = a, (F = u) && !n ? (a = 2, (e.subtreeFlags & 8772) !== 0 && (a |= 1), Ml(
            t,
            e,
            a
          )) : Vl(t, e), Ct = l, F = n;
        }
        break;
      case 30:
        Vl(t, e), a & 512 && Zl(e, e.return);
        break;
      case 7:
        a & 512 && Zl(e, e.return);
      default:
        Vl(t, e);
    }
  }
  function ws(t, l) {
    for (t = t.child; t !== null; )
      Fv(t, l), t = t.sibling;
  }
  function Fv(t, l) {
    switch (t.tag) {
      case 5:
      case 26:
        try {
          var e = t.stateNode;
          if (l) {
            var a = e.style;
            typeof a.setProperty == "function" ? a.setProperty("display", "none", "important") : a.display = "none";
          } else {
            var n = t.stateNode, u = t.memoizedProps.style, i = u != null && u.hasOwnProperty("display") ? u.display : null;
            n.style.display = i == null || typeof i == "boolean" ? "" : ("" + i).trim();
          }
        } catch (f) {
          tt(t, t.return, f);
        }
        Os(t, l);
        break;
      case 6:
        try {
          t.stateNode.nodeValue = l ? "" : t.memoizedProps, J = !0;
        } catch (f) {
          tt(t, t.return, f);
        }
        break;
      case 18:
        try {
          var c = t.stateNode;
          l ? H0(c, !0) : H0(t.stateNode, !1);
        } catch (f) {
          tt(t, t.return, f);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && ws(t, l);
        break;
      default:
        ws(t, l);
    }
  }
  function Os(t, l) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var e = t, a = l;
          switch (e.tag) {
            case 4:
              Fv(e, a);
              break t;
            case 22:
              e.memoizedState === null && Os(e, a);
              break t;
            default:
              Os(e, a);
          }
        }
        t = t.sibling;
      }
  }
  function Iv(t) {
    var l = t.alternate;
    l !== null && (t.alternate = null, Iv(l)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (l = t.stateNode, l !== null && ff(l)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var ht = null, tl = !1;
  function Dl(t, l, e) {
    for (e = e.child; e !== null; )
      Pv(t, l, e), e = e.sibling;
  }
  function Pv(t, l, e) {
    if (ml && typeof ml.onCommitFiberUnmount == "function")
      try {
        ml.onCommitFiberUnmount(mi, e);
      } catch {
      }
    switch (e.tag) {
      case 26:
        F || Rt(e, l), Dl(
          t,
          l,
          e
        ), e.memoizedState ? e.memoizedState.count-- : e.stateNode && !F && (e = e.stateNode, e.parentNode.removeChild(e));
        break;
      case 27:
        F || Rt(e, l), Zu(e);
        var a = ht, n = tl;
        fa(e.type) && (ht = e.stateNode, tl = !1), Dl(
          t,
          l,
          e
        ), Ly(
          e.stateNode,
          e.type,
          e.memoizedProps
        ), ht = a, tl = n;
        break;
      case 5:
        F || Rt(e, l), Zu(e);
      case 6:
        if (e.tag === 6 && Zu(e), a = ht, n = tl, ht = null, Dl(
          t,
          l,
          e
        ), ht = a, tl = n, ht !== null)
          if (tl)
            try {
              (ht.nodeType === 9 ? ht.body : ht.nodeName === "HTML" ? ht.ownerDocument.body : ht).removeChild(e.stateNode), J = !0;
            } catch (u) {
              tt(
                e,
                l,
                u
              );
            }
          else
            try {
              ht.removeChild(e.stateNode), J = !0;
            } catch (u) {
              tt(
                e,
                l,
                u
              );
            }
        break;
      case 18:
        ht !== null && (tl ? (t = ht, R0(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          e.stateNode
        ), In(t)) : R0(ht, e.stateNode));
        break;
      case 4:
        a = ht, n = tl, ht = e.stateNode.containerInfo, tl = !0, Dl(
          t,
          l,
          e
        ), ht = a, tl = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        ua(2, e, l), F || ua(4, e, l), Dl(
          t,
          l,
          e
        );
        break;
      case 1:
        F || (Rt(e, l), a = e.stateNode, typeof a.componentWillUnmount == "function" && Xv(
          e,
          l,
          a
        )), Dl(
          t,
          l,
          e
        );
        break;
      case 21:
        Dl(
          t,
          l,
          e
        );
        break;
      case 22:
        F = (a = F) || e.memoizedState !== null, Dl(
          t,
          l,
          e
        ), F = a;
        break;
      case 30:
        Rt(e, l), Dl(
          t,
          l,
          e
        );
        break;
      case 7:
        F || Rt(e, l), Dl(
          t,
          l,
          e
        );
        break;
      default:
        Dl(
          t,
          l,
          e
        );
    }
  }
  function ty(t, l) {
    if (l.memoizedState === null && (t = l.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        In(t);
      } catch (e) {
        tt(l, l.return, e);
      }
    }
  }
  function ly(t, l) {
    if (l.memoizedState === null && (t = l.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        In(t);
      } catch (e) {
        tt(l, l.return, e);
      }
  }
  function Tb(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var l = t.stateNode;
        return l === null && (l = t.stateNode = new b0()), l;
      case 22:
        return t = t.stateNode, l = t._retryCache, l === null && (l = t._retryCache = new b0()), l;
      default:
        throw Error(S(435, t.tag));
    }
  }
  function ic(t, l) {
    var e = Tb(t);
    l.forEach(function(a) {
      if (!e.has(a)) {
        e.add(a);
        var n = Ub.bind(null, t, a);
        a.then(n, n);
      }
    });
  }
  function Wt(t, l, e) {
    var a = l.deletions;
    if (a !== null)
      for (var n = 0; n < a.length; n++) {
        var u = a[n], i = t, c = l, f = c;
        t: for (; f !== null; ) {
          switch (f.tag) {
            case 27:
              if (fa(f.type)) {
                ht = f.stateNode, tl = !1;
                break t;
              }
              break;
            case 5:
              ht = f.stateNode, tl = !1;
              break t;
            case 3:
            case 4:
              ht = f.stateNode.containerInfo, tl = !0;
              break t;
          }
          f = f.return;
        }
        if (ht === null) throw Error(S(160));
        Pv(i, c, u), ht = null, tl = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (l.subtreeFlags & 13886)
      for (l = l.child; l !== null; )
        ey(l, t, e), l = l.sibling;
  }
  var Bl = null;
  function ey(t, l, e) {
    var a = t.alternate, n = t.flags;
    switch (t.tag) {
      case 0:
      case 11:
      case 14:
      case 15:
        if (n & 4 && (a = t.updateQueue, a = a !== null ? a.events : null, a !== null))
          for (var u = 0; u < a.length; u++) {
            var i = a[u];
            i.ref.impl = i.nextImpl;
          }
        Wt(l, t, e), Ft(t), n & 4 && (ua(3, t, t.return), Si(3, t), ua(5, t, t.return));
        break;
      case 1:
        Wt(l, t, e), Ft(t), n & 512 && (F || a === null || Rt(a, a.return)), n & 64 && Ct && (t = t.updateQueue, t !== null && (l = t.callbacks, l !== null && (e = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = e === null ? l : e.concat(l))));
        break;
      case 26:
        if (u = Bl, Wt(l, t, e), Ft(t), n & 512 && (F || a === null || Rt(a, a.return)), n & 4)
          if (n = a !== null ? a.memoizedState : null, e = t.memoizedState, a === null)
            if (e === null)
              if (t.stateNode === null)
                if (Ct)
                  t.stateNode = Cy(
                    t.type,
                    t.memoizedProps,
                    l.containerInfo,
                    t
                  );
                else {
                  t: {
                    l = t.type, e = t.memoizedProps, n = u.ownerDocument || u;
                    l: switch (l) {
                      case "title":
                        a = n.getElementsByTagName("title")[0], (!a || a[yi] || a[Ht] || a.namespaceURI === "http://www.w3.org/2000/svg" || a.hasAttribute("itemprop")) && (a = n.createElement(l), n.head.insertBefore(
                          a,
                          n.querySelector("head > title")
                        )), kt(a, l, e), a[Ht] = t, Mt(a), l = a;
                        break t;
                      case "link":
                        if (u = X0(
                          "link",
                          "href",
                          n
                        ).get(l + (e.href || ""))) {
                          for (i = 0; i < u.length; i++)
                            if (a = u[i], a.getAttribute("href") === (e.href == null || e.href === "" ? null : e.href) && a.getAttribute("rel") === (e.rel == null ? null : e.rel) && a.getAttribute("title") === (e.title == null ? null : e.title) && a.getAttribute("crossorigin") === (e.crossOrigin == null ? null : e.crossOrigin)) {
                              u.splice(i, 1);
                              break l;
                            }
                        }
                        a = n.createElement(l), kt(a, l, e), n.head.appendChild(a);
                        break;
                      case "meta":
                        if (u = X0(
                          "meta",
                          "content",
                          n
                        ).get(l + (e.content || ""))) {
                          for (i = 0; i < u.length; i++)
                            if (a = u[i], a.getAttribute("content") === (e.content == null ? null : "" + e.content) && a.getAttribute("name") === (e.name == null ? null : e.name) && a.getAttribute("property") === (e.property == null ? null : e.property) && a.getAttribute("http-equiv") === (e.httpEquiv == null ? null : e.httpEquiv) && a.getAttribute("charset") === (e.charSet == null ? null : e.charSet)) {
                              u.splice(i, 1);
                              break l;
                            }
                        }
                        a = n.createElement(l), kt(a, l, e), n.head.appendChild(a);
                        break;
                      default:
                        throw Error(S(468, l));
                    }
                    a[Ht] = t, Mt(a), l = a;
                  }
                  t.stateNode = l;
                }
              else
                Ct || Xs(u, t.type, t.stateNode);
            else
              t.stateNode = j0(
                u,
                e,
                t.memoizedProps
              );
          else
            n !== e ? (n === null ? (l = a.stateNode, l === null || F || l.parentNode.removeChild(l)) : n.count--, e === null ? Ct || Xs(u, t.type, t.stateNode) : j0(u, e, t.memoizedProps)) : e === null && t.stateNode !== null && zo(
              t,
              t.memoizedProps,
              a.memoizedProps
            );
        break;
      case 27:
        Wt(l, t, e), Ft(t), n & 512 && (F || a === null || Rt(a, a.return)), a !== null && n & 4 && zo(
          t,
          t.memoizedProps,
          a.memoizedProps
        );
        break;
      case 5:
        if (u = Xl, Xl = !1, Wt(l, t, e), Xl = u, Ft(t), n & 512 && (F || a === null || Rt(a, a.return)), t.flags & 32) {
          l = t.stateNode;
          try {
            jn(l, ""), J = !0;
          } catch (d) {
            tt(t, t.return, d);
          }
        }
        n & 4 && t.stateNode != null && (l = t.memoizedProps, zo(
          t,
          l,
          a !== null ? a.memoizedProps : l
        )), n & 1024 && (Oo = !0);
        break;
      case 6:
        if (Wt(l, t, e), Ft(t), n & 4) {
          if (t.stateNode === null)
            throw Error(S(162));
          l = t.memoizedProps, e = t.stateNode;
          try {
            e.nodeValue = l, J = !0;
          } catch (d) {
            tt(t, t.return, d);
          }
        }
        break;
      case 3:
        if (J = !1, _c = null, u = Bl, Bl = fi(l.containerInfo), Wt(l, t, e), Bl = u, Ft(t), n & 4 && a !== null && a.memoizedState.isDehydrated)
          try {
            In(l.containerInfo);
          } catch (d) {
            tt(t, t.return, d);
          }
        Oo && (Oo = !1, ay(t)), J = !1;
        break;
      case 4:
        n = Xl, Xl = Ct, a = wm(), u = Bl, Bl = fi(
          t.stateNode.containerInfo
        ), Wt(l, t, e), Ft(t), Bl = u, J && qu && (Fc = !0), J = a, Xl = n;
        break;
      case 12:
        Wt(l, t, e), Ft(t);
        break;
      case 31:
        Wt(l, t, e), Ft(t), n & 4 && (l = t.updateQueue, l !== null && (t.updateQueue = null, ic(t, l)));
        break;
      case 13:
        Wt(l, t, e), Ft(t), t.child.flags & 8192 && t.memoizedState !== null != (a !== null && a.memoizedState !== null) && (Tf = rl()), n & 4 && (l = t.updateQueue, l !== null && (t.updateQueue = null, ic(t, l)));
        break;
      case 22:
        u = t.memoizedState !== null, i = a !== null && a.memoizedState !== null;
        var c = Ct, f = F, o = Xl;
        Ct = c || u, Xl = o || u, F = f || i, Wt(l, t, e), F = f, Xl = o, Ct = c, Ft(t), n & 8192 && (l = t.stateNode, l._visibility = u ? l._visibility & -2 : l._visibility | 1, !u || a === null || i || Ct || F || (l = i || F, e = Ct, a = F, Ct = u || Ct, F = l, qe(t, 2), Ct = e, F = a), !u && Xl || ws(t, u)), n & 4 && (l = t.updateQueue, l !== null && (e = l.retryQueue, e !== null && (l.retryQueue = null, ic(t, e))));
        break;
      case 19:
        Wt(l, t, e), Ft(t), n & 4 && (l = t.updateQueue, l !== null && (t.updateQueue = null, ic(t, l)));
        break;
      case 30:
        n & 512 && (F || a === null || Rt(a, a.return)), n = wm(), u = qu, i = (e & 335544064) === e, c = t.memoizedProps, qu = i && ze(
          c.default,
          c.update
        ) !== "none", Wt(l, t, e), Ft(t), i && a !== null && J && (t.flags |= 4), qu = u, J = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (F || a === null || Rt(a, a.return)), a && a.stateNode !== null && (a.stateNode._fragmentFiber = t);
      default:
        Wt(l, t, e), Ft(t);
    }
  }
  function Ft(t) {
    var l = t.flags;
    if (l & 2) {
      try {
        for (var e, a = t.return; a !== null; ) {
          if (Qv(a)) {
            e = a;
            break;
          }
          a = a.return;
        }
        a = null;
        for (var n = t.return; n !== null; ) {
          if (Cd(n)) {
            var u = n.stateNode;
            a === null ? a = [u] : a.push(u);
          }
          if (Ad(n)) break;
          n = n.return;
        }
        var i = a;
        if (e == null) throw Error(S(160));
        switch (e.tag) {
          case 27:
            var c = e.stateNode, f = wo(t);
            $c(
              t,
              f,
              c,
              i
            );
            break;
          case 5:
            var o = e.stateNode;
            e.flags & 32 && (jn(o, ""), e.flags &= -33);
            var d = wo(t);
            $c(
              t,
              d,
              o,
              i
            );
            break;
          case 3:
          case 4:
            var y = e.stateNode.containerInfo, r = wo(t);
            bs(
              t,
              r,
              y,
              i
            );
            break;
          default:
            throw Error(S(161));
        }
      } catch (h) {
        tt(t, t.return, h);
      }
      t.flags &= -3;
    }
    l & 4096 && (t.flags &= -4097);
  }
  function ay(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var l = t;
        ay(l), l.tag === 5 && l.flags & 1024 && (l = l.stateNode, Fn = !0, l.reset(), Fn = !1), t = t.sibling;
      }
  }
  function hn(t, l) {
    if (l.subtreeFlags & 9270)
      for (l = l.child; l !== null; )
        ny(l, t), l = l.sibling;
    else $v(l, !1);
  }
  function ny(t, l) {
    var e = t.alternate;
    if (e === null) Ss(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (zs = Ql = !1, p0(), hn(l, t), !Ql && !Fc) {
            if (t = Kl, t !== null)
              for (var a = 0; a < t.length; a += 3) {
                e = t[a];
                var n = t[a + 1];
                My(e, t[a + 2]), e = e.ownerDocument.documentElement, e !== null && e.animate(
                  { opacity: [0, 0], pointerEvents: ["none", "none"] },
                  {
                    duration: 0,
                    fill: "forwards",
                    pseudoElement: "::view-transition-group(" + n + ")"
                  }
                );
              }
            t = l.containerInfo, t = t.nodeType === 9 ? t.documentElement : t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "" && (t.style.viewTransitionName = "none", t.animate(
              { opacity: [0, 0], pointerEvents: ["none", "none"] },
              {
                duration: 0,
                fill: "forwards",
                pseudoElement: "::view-transition-group(root)"
              }
            ), t.animate(
              { width: [0, 0], height: [0, 0] },
              {
                duration: 0,
                fill: "forwards",
                pseudoElement: "::view-transition"
              }
            )), zs = !0;
          }
          Kl = null;
          break;
        case 5:
          hn(l, t);
          break;
        case 4:
          a = Ql, Ql = !1, hn(l, t), Ql && (Fc = !0), Ql = a;
          break;
        case 22:
          t.memoizedState === null && (e.memoizedState !== null ? Ss(t, !1) : hn(l, t));
          break;
        case 30:
          a = Ql, n = p0(), Ql = !1, hn(l, t), Ql && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          l = pe(u, i), i = pe(e.memoizedProps, i);
          var c = ze(u.default, u.update);
          c === "none" ? l = !1 : (u = e.memoizedState, e.memoizedState = null, e = t.child, el = 0, l = Dd(
            t,
            e,
            l,
            i,
            c,
            u,
            !0
          ), el !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && l ? (Vn(
            t,
            t.memoizedProps.onUpdate
          ), Kl = n) : n !== null && (n.push.apply(n, Kl), Kl = n), Ql = (t.flags & 32) !== 0 ? !0 : a;
          break;
        default:
          hn(l, t);
      }
  }
  function Vl(t, l) {
    if (l.subtreeFlags & 8772)
      for (l = l.child; l !== null; )
        Wv(t, l.alternate, l), l = l.sibling;
  }
  function qe(t, l) {
    for (t = t.child; t !== null; ) {
      var e = t, a = l;
      switch (e.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          ua(4, e, e.return), qe(
            e,
            a
          );
          break;
        case 1:
          Rt(e, e.return);
          var n = e.stateNode;
          typeof n.componentWillUnmount == "function" && Xv(
            e,
            e.return,
            n
          ), qe(
            e,
            a
          );
          break;
        case 27:
          (a & 2) !== 0 && Ly(
            e.stateNode,
            e.type,
            e.memoizedProps
          );
        case 5:
          Rt(e, e.return), e.tag !== 5 && e.tag !== 27 || Zu(e), qe(
            e,
            a
          );
          break;
        case 6:
          Zu(e);
          break;
        case 26:
          Rt(e, e.return), n = e.stateNode, e.memoizedState !== null || n === null || F || n.parentNode.removeChild(n), qe(
            e,
            a
          );
          break;
        case 22:
          e.memoizedState === null && qe(
            e,
            a
          );
          break;
        case 30:
          Rt(e, e.return), qe(
            e,
            a
          );
          break;
        case 7:
          Rt(e, e.return);
        default:
          qe(
            e,
            a
          );
      }
      t = t.sibling;
    }
  }
  function Ml(t, l, e) {
    for (e = (l.subtreeFlags & 8772) !== 0 ? e : e & -2, l = l.child; l !== null; ) {
      var a = l.alternate, n = t, u = l, i = u.flags, c = (e & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          Ml(
            n,
            u,
            e
          ), Si(4, u);
          break;
        case 1:
          if (Ml(
            n,
            u,
            e
          ), a = u, n = a.stateNode, typeof n.componentDidMount == "function")
            try {
              n.componentDidMount();
            } catch (d) {
              tt(a, a.return, d);
            }
          if (a = u, n = a.updateQueue, n !== null) {
            var f = a.stateNode;
            try {
              var o = n.shared.hiddenCallbacks;
              if (o !== null)
                for (n.shared.hiddenCallbacks = null, n = 0; n < o.length; n++)
                  Fh(o[n], f);
            } catch (d) {
              tt(a, a.return, d);
            }
          }
          c && i & 64 && jv(u), Zl(u, u.return);
          break;
        case 27:
          (e & 2) !== 0 && Vv(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || y0(u), Ml(
            n,
            u,
            e
          ), c && a === null && i & 4 && ps(u), Zl(u, u.return);
          break;
        case 6:
          y0(u);
          break;
        case 26:
          f = u.stateNode, u.memoizedState !== null || f === null || Ct || Xs(
            fi(f.ownerDocument),
            u.type,
            f
          ), Ml(
            n,
            u,
            e
          ), c && a === null && i & 4 && ps(u), Zl(u, u.return);
          break;
        case 12:
          Ml(
            n,
            u,
            e
          );
          break;
        case 31:
          Ml(
            n,
            u,
            e
          ), c && i & 4 && ty(n, u);
          break;
        case 13:
          Ml(
            n,
            u,
            e
          ), c && i & 4 && ly(n, u);
          break;
        case 22:
          u.memoizedState === null && Ml(
            n,
            u,
            e
          ), Zl(u, u.return);
          break;
        case 30:
          Ml(
            n,
            u,
            e
          ), Zl(u, u.return);
          break;
        case 7:
          Zl(u, u.return);
        default:
          Ml(
            n,
            u,
            e
          );
      }
      l = l.sibling;
    }
  }
  function Md(t, l) {
    var e = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (e = t.memoizedState.cachePool.pool), t = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (t = l.memoizedState.cachePool.pool), t !== e && (t != null && t.refCount++, e != null && pi(e));
  }
  function Bd(t, l) {
    t = null, l.alternate !== null && (t = l.alternate.memoizedState.cache), l = l.memoizedState.cache, l !== t && (l.refCount++, t != null && pi(t));
  }
  function Sl(t, l, e, a) {
    var n = (e & 335544064) === e;
    if (l.subtreeFlags & (n ? 10262 : 10256))
      for (l = l.child; l !== null; )
        uy(
          t,
          l,
          e,
          a
        ), l = l.sibling;
    else n && Jv(l);
  }
  function uy(t, l, e, a) {
    var n = (e & 335544064) === e;
    n && l.alternate === null && l.return !== null && l.return.alternate !== null && Ec(l);
    var u = l.flags;
    switch (l.tag) {
      case 0:
      case 11:
      case 15:
        Sl(
          t,
          l,
          e,
          a
        ), u & 2048 && Si(9, l);
        break;
      case 1:
        Sl(
          t,
          l,
          e,
          a
        );
        break;
      case 3:
        Sl(
          t,
          l,
          e,
          a
        ), n && zs && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, l.alternate !== null && (u = l.alternate.memoizedState.cache), l = l.memoizedState.cache, l !== u && (l.refCount++, u != null && pi(u)));
        break;
      case 12:
        if (u & 2048) {
          Sl(
            t,
            l,
            e,
            a
          ), u = l.stateNode;
          try {
            var i = l.memoizedProps, c = i.id, f = i.onPostCommit;
            typeof f == "function" && f(
              c,
              l.alternate === null ? "mount" : "update",
              u.passiveEffectDuration,
              -0
            );
          } catch (o) {
            tt(l, l.return, o);
          }
        } else
          Sl(
            t,
            l,
            e,
            a
          );
        break;
      case 31:
        Sl(
          t,
          l,
          e,
          a
        );
        break;
      case 13:
        Sl(
          t,
          l,
          e,
          a
        );
        break;
      case 23:
        break;
      case 22:
        i = l.stateNode, c = l.alternate, l.memoizedState !== null ? (n && c !== null && c.memoizedState === null && Ec(c), i._visibility & 2 ? Sl(
          t,
          l,
          e,
          a
        ) : Ku(
          t,
          l
        )) : (n && c !== null && c.memoizedState !== null && Ec(l), i._visibility & 2 ? Sl(
          t,
          l,
          e,
          a
        ) : (i._visibility |= 2, yn(
          t,
          l,
          e,
          a,
          (l.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && Md(c, l);
        break;
      case 24:
        Sl(
          t,
          l,
          e,
          a
        ), u & 2048 && Bd(l.alternate, l);
        break;
      case 30:
        n && (u = l.alternate, u !== null && (te(u.child, !0), te(l.child, !0))), Sl(
          t,
          l,
          e,
          a
        );
        break;
      default:
        Sl(
          t,
          l,
          e,
          a
        );
    }
  }
  function yn(t, l, e, a, n) {
    for (n = n && ((l.subtreeFlags & 10256) !== 0 || !1), l = l.child; l !== null; ) {
      var u = t, i = l, c = e, f = a, o = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          yn(
            u,
            i,
            c,
            f,
            n
          ), Si(8, i);
          break;
        case 23:
          break;
        case 22:
          var d = i.stateNode;
          i.memoizedState !== null ? d._visibility & 2 ? yn(
            u,
            i,
            c,
            f,
            n
          ) : Ku(
            u,
            i
          ) : (d._visibility |= 2, yn(
            u,
            i,
            c,
            f,
            n
          )), n && o & 2048 && Md(
            i.alternate,
            i
          );
          break;
        case 24:
          yn(
            u,
            i,
            c,
            f,
            n
          ), n && o & 2048 && Bd(i.alternate, i);
          break;
        default:
          yn(
            u,
            i,
            c,
            f,
            n
          );
      }
      l = l.sibling;
    }
  }
  function Ku(t, l) {
    if (l.subtreeFlags & 10256)
      for (l = l.child; l !== null; ) {
        var e = t, a = l, n = a.flags;
        switch (a.tag) {
          case 22:
            Ku(e, a), n & 2048 && Md(
              a.alternate,
              a
            );
            break;
          case 24:
            Ku(e, a), n & 2048 && Bd(a.alternate, a);
            break;
          default:
            Ku(e, a);
        }
        l = l.sibling;
      }
  }
  var Da = 8192;
  function _a(t, l, e) {
    if (t.subtreeFlags & Da)
      for (t = t.child; t !== null; )
        iy(
          t,
          l,
          e
        ), t = t.sibling;
  }
  function iy(t, l, e) {
    switch (t.tag) {
      case 26:
        _a(
          t,
          l,
          e
        ), t.flags & Da && (t.memoizedState !== null ? wS(
          e,
          Bl,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (l & 335544128) === l && V0(e, t)));
        break;
      case 5:
        _a(
          t,
          l,
          e
        ), t.flags & Da && (t = t.stateNode, (l & 335544128) === l && V0(e, t));
        break;
      case 3:
      case 4:
        var a = Bl;
        Bl = fi(t.stateNode.containerInfo), _a(
          t,
          l,
          e
        ), Bl = a;
        break;
      case 22:
        t.memoizedState === null && (a = t.alternate, a !== null && a.memoizedState !== null ? (a = Da, Da = 16777216, _a(
          t,
          l,
          e
        ), Da = a) : _a(
          t,
          l,
          e
        ));
        break;
      case 30:
        if ((t.flags & Da) !== 0 && (a = t.memoizedProps.name, a != null && a !== "auto")) {
          var n = t.stateNode;
          n.paired = null, sl === null && (sl = /* @__PURE__ */ new Map()), sl.set(a, n);
        }
        _a(
          t,
          l,
          e
        );
        break;
      default:
        _a(
          t,
          l,
          e
        );
    }
  }
  function cy(t) {
    var l = t.alternate;
    if (l !== null && (t = l.child, t !== null)) {
      l.child = null;
      do
        l = t.sibling, t.sibling = null, t = l;
      while (t !== null);
    }
  }
  function Cu(t) {
    var l = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (l !== null)
        for (var e = 0; e < l.length; e++) {
          var a = l[e];
          Dt = a, oy(
            a,
            t
          );
        }
      cy(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        fy(t), t = t.sibling;
  }
  function fy(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        Cu(t), t.flags & 2048 && ua(9, t, t.return);
        break;
      case 3:
        Cu(t);
        break;
      case 12:
        Cu(t);
        break;
      case 22:
        var l = t.stateNode;
        t.memoizedState !== null && l._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (l._visibility &= -3, zc(t)) : Cu(t);
        break;
      default:
        Cu(t);
    }
  }
  function zc(t) {
    var l = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (l !== null)
        for (var e = 0; e < l.length; e++) {
          var a = l[e];
          Dt = a, oy(
            a,
            t
          );
        }
      cy(t);
    }
    for (t = t.child; t !== null; ) {
      switch (l = t, l.tag) {
        case 0:
        case 11:
        case 15:
          ua(8, l, l.return), zc(l);
          break;
        case 22:
          e = l.stateNode, e._visibility & 2 && (e._visibility &= -3, zc(l));
          break;
        default:
          zc(l);
      }
      t = t.sibling;
    }
  }
  function oy(t, l) {
    for (; Dt !== null; ) {
      var e = Dt;
      switch (e.tag) {
        case 0:
        case 11:
        case 15:
          ua(8, e, l);
          break;
        case 23:
        case 22:
          if (e.memoizedState !== null && e.memoizedState.cachePool !== null) {
            var a = e.memoizedState.cachePool.pool;
            a != null && a.refCount++;
          }
          break;
        case 24:
          pi(e.memoizedState.cache);
      }
      if (a = e.child, a !== null) a.return = e, Dt = a;
      else
        t: for (e = t; Dt !== null; ) {
          a = Dt;
          var n = a.sibling, u = a.return;
          if (Iv(a), a === e) {
            Dt = null;
            break t;
          }
          if (n !== null) {
            n.return = u, Dt = n;
            break t;
          }
          Dt = u;
        }
    }
  }
  var Nb = {
    getCacheForType: function(t) {
      var l = qt(Et), e = l.data.get(t);
      return e === void 0 && (e = t(), l.data.set(t, e)), e;
    },
    cacheSignal: function() {
      return qt(Et).controller.signal;
    }
  }, Eb = typeof WeakMap == "function" ? WeakMap : Map, $ = 0, et = null, Z = null, K = 0, I = 0, cl = null, Xe = !1, au = !1, Ud = !1, Ne = 0, pt = 0, ia = 0, xa = 0, Ic = 0, dl = 0, Qn = 0, Ju = null, ll = null, _s = !1, Tf = 0, sy = 0, Pc = 1 / 0, tf = null, Ie = null, vt = 0, Rl = null, Va = null, Pl = 0, As = 0, Cs = null, dy = null, xn = null, Yn = null, kn = null, $u = 0, wc = null;
  function vl() {
    return ($ & 2) !== 0 && K !== 0 ? K & -K : H.T !== null ? Hd() : vh();
  }
  function ry() {
    if (dl === 0)
      if ((K & 536870912) === 0 || j) {
        var t = Ki;
        Ki <<= 1, (Ki & 3932160) === 0 && (Ki = 262144), dl = t;
      } else dl = 536870912;
    return t = Lt.current, t !== null && (t.flags |= 32), dl;
  }
  function Vn(t, l) {
    if (l != null) {
      var e = t.stateNode, a = e.ref;
      a === null && (a = e.ref = Uy(
        pe(t.memoizedProps, e)
      )), Yn === null && (Yn = []), Yn.push(l.bind(null, a));
    }
  }
  function nl(t, l, e) {
    (t === et && (I === 2 || I === 9) || t.cancelPendingCommit !== null) && (Zn(t, 0), Qe(
      t,
      K,
      dl,
      !1
    )), vi(t, e), (($ & 2) === 0 || t !== et) && (t === et && (($ & 2) === 0 && (xa |= e), pt === 4 && Qe(
      t,
      K,
      dl,
      !1
    )), ee(t));
  }
  function my(t, l, e) {
    if (($ & 6) !== 0) throw Error(S(327));
    var a = !e && (l & 127) === 0 && (l & t.expiredLanes) === 0 || hi(t, l), n = a ? Ob(t, l) : _o(t, l, !0), u = a;
    do {
      if (n === 0) {
        au && !a && Qe(t, l, 0, !1);
        break;
      } else {
        if (e = t.current.alternate, u && !zb(e)) {
          n = _o(t, l, !1), u = !1;
          continue;
        }
        if (n === 2) {
          if (u = l, t.errorRecoveryDisabledLanes & u)
            var i = 0;
          else
            i = t.pendingLanes & -536870913, i = i !== 0 ? i : i & 536870912 ? 536870912 : 0;
          if (i !== 0) {
            l = i;
            t: {
              var c = t;
              n = Ju;
              var f = c.current.memoizedState.isDehydrated;
              if (f && (Zn(c, i).flags |= 256), i = _o(
                c,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (Ud && !f) {
                  c.errorRecoveryDisabledLanes |= u, xa |= u, n = 4;
                  break t;
                }
                u = ll, ll = n, u !== null && (ll === null ? ll = u : ll.push.apply(
                  ll,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          Zn(t, 0), Qe(t, l, 0, !0);
          break;
        }
        t: {
          switch (a = t, u = n, u) {
            case 0:
            case 1:
              throw Error(S(345));
            case 4:
              if ((l & 4194048) !== l && (l & 62914560) !== l)
                break;
            case 6:
              Qe(
                a,
                l,
                dl,
                !Xe
              );
              break t;
            case 2:
              ll = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(S(329));
          }
          if ((l & 62914560) === l && (n = Tf + 300 - rl(), 10 < n)) {
            if (Qe(
              a,
              l,
              dl,
              !Xe
            ), cf(a, 0, !0) !== 0) break t;
            Pl = l, a.timeoutHandle = xd(
              S0.bind(
                null,
                a,
                e,
                ll,
                tf,
                _s,
                l,
                dl,
                xa,
                Qn,
                Xe,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          S0(
            a,
            e,
            ll,
            tf,
            _s,
            l,
            dl,
            xa,
            Qn,
            Xe,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    ee(t);
  }
  function S0(t, l, e, a, n, u, i, c, f, o, d, y, r, h) {
    t.timeoutHandle = -1;
    var p = l.subtreeFlags, w = (u & 335544064) === u;
    if (y = null, (w || p & 8192 || (p & 16785408) === 16785408) && (y = {
      stylesheets: null,
      count: 0,
      imgCount: 0,
      imgBytes: 0,
      suspenseyImages: [],
      waitingForImages: !0,
      waitingForViewTransition: !1,
      unsuspend: $l
    }, sl = null, iy(
      l,
      u,
      y
    ), w && (p = y, w = t.containerInfo, w = (w.nodeType === 9 ? w : w.ownerDocument).__reactViewTransition, w != null && (p.count++, p.waitingForViewTransition = !0, p = oi.bind(p), w.finished.then(p, p))), p = (u & 62914560) === u ? Tf - rl() : (u & 4194048) === u ? sy - rl() : 0, p = OS(
      y,
      p
    ), p !== null)) {
      Pl = u, t.cancelPendingCommit = p(
        N0.bind(
          null,
          t,
          l,
          u,
          e,
          a,
          n,
          i,
          c,
          f,
          o,
          d,
          y,
          null,
          r,
          h
        )
      ), Qe(t, u, i, !o);
      return;
    }
    N0(
      t,
      l,
      u,
      e,
      a,
      n,
      i,
      c,
      f,
      o,
      d,
      y
    );
  }
  function zb(t) {
    for (var l = t; ; ) {
      var e = l.tag;
      if ((e === 0 || e === 11 || e === 15) && l.flags & 16384 && (e = l.updateQueue, e !== null && (e = e.stores, e !== null)))
        for (var a = 0; a < e.length; a++) {
          var n = e[a], u = n.getSnapshot;
          n = n.value;
          try {
            if (!yl(u(), n)) return !1;
          } catch {
            return !1;
          }
        }
      if (e = l.child, l.subtreeFlags & 16384 && e !== null)
        e.return = l, l = e;
      else {
        if (l === t) break;
        for (; l.sibling === null; ) {
          if (l.return === null || l.return === t) return !0;
          l = l.return;
        }
        l.sibling.return = l.return, l = l.sibling;
      }
    }
    return !0;
  }
  function Qe(t, l, e, a) {
    l = sh(t, l), l &= ~Ic, l &= ~xa, t.suspendedLanes |= l, t.pingedLanes &= ~l, a && (t.warmLanes |= l), a = t.expirationTimes;
    for (var n = l; 0 < n; ) {
      var u = 31 - hl(n), i = 1 << u;
      a[u] = -1, n &= ~i;
    }
    e !== 0 && rh(t, e, l);
  }
  function Nf() {
    return ($ & 6) === 0 ? (Ti(0, !1), !1) : !0;
  }
  function Rd() {
    if (Z !== null) {
      if (I === 0)
        var t = Z.return;
      else
        t = Z, he = Wa = null, gd(t), Rn = null, ei = 0, t = Z;
      for (; t !== null; )
        Gv(t.alternate, t), t = t.return;
      Z = null;
    }
  }
  function Zn(t, l) {
    var e = t.timeoutHandle;
    return e !== -1 && (t.timeoutHandle = -1, Zb(e)), e = t.cancelPendingCommit, e !== null && (t.cancelPendingCommit = null, e()), Pl = 0, Rd(), et = t, Z = e = ve(t.current, null), K = l, I = 0, cl = null, Xe = !1, au = hi(t, l), Ud = !1, Qn = dl = Ic = xa = ia = pt = 0, ll = Ju = null, _s = !1, Ne = sh(t, l), rf(), e;
  }
  function hy(t, l) {
    L = null, H.H = Zc, l === lu || l === vf ? (l = Km(), I = 3) : l === od ? (l = Km(), I = 4) : I = l === wd ? 8 : l !== null && typeof l == "object" && typeof l.then == "function" ? 6 : 1, cl = l, Z === null && (pt = 1, Kc(
      t,
      wl(l, t.current)
    ));
  }
  function vy() {
    var t = Lt.current;
    return t === null ? !0 : (K & 4194048) === K ? Qt === null : (K & 62914560) === K || (K & 536870912) !== 0 ? t === Qt : !1;
  }
  function yy() {
    var t = H.H;
    return H.H = Zc, t === null ? Zc : t;
  }
  function gy() {
    var t = H.A;
    return H.A = Nb, t;
  }
  function lf() {
    pt = 4, Xe || (K & 4194048) !== K && Lt.current !== null || (au = !0), (ia & 134217727) === 0 && (xa & 134217727) === 0 || et === null || Qe(
      et,
      K,
      dl,
      !1
    );
  }
  function _o(t, l, e) {
    var a = $;
    $ |= 2;
    var n = yy(), u = gy();
    (et !== t || K !== l) && (tf = null, Zn(t, l)), l = !1;
    var i = pt;
    t: do
      try {
        if (I !== 0 && Z !== null) {
          var c = Z, f = cl;
          switch (I) {
            case 8:
              Rd(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              Lt.current === null && (l = !0);
              var o = I;
              if (I = 0, cl = null, Cn(t, c, f, o), e && au) {
                i = 0;
                break t;
              }
              break;
            default:
              o = I, I = 0, cl = null, Cn(t, c, f, o);
          }
        }
        wb(), i = pt;
        break;
      } catch (d) {
        hy(t, d);
      }
    while (!0);
    return l && t.shellSuspendCounter++, he = Wa = null, $ = a, H.H = n, H.A = u, Z === null && (et = null, K = 0, rf()), i;
  }
  function wb() {
    for (; Z !== null; ) py(Z);
  }
  function Ob(t, l) {
    var e = $;
    $ |= 2;
    var a = yy(), n = gy();
    et !== t || K !== l ? (tf = null, Pc = rl() + 500, Zn(t, l)) : au = hi(
      t,
      l
    );
    t: do
      try {
        if (I !== 0 && Z !== null) {
          l = Z;
          var u = cl;
          l: switch (I) {
            case 1:
              I = 0, cl = null, Cn(t, l, u, 1);
              break;
            case 2:
            case 9:
              if (Zm(u)) {
                I = 0, cl = null, T0(l);
                break;
              }
              l = function() {
                I !== 2 && I !== 9 || et !== t || (I = 7), ee(t);
              }, u.then(l, l);
              break t;
            case 3:
              I = 7;
              break t;
            case 4:
              I = 5;
              break t;
            case 7:
              Zm(u) ? (I = 0, cl = null, T0(l)) : (I = 0, cl = null, Cn(t, l, u, 7));
              break;
            case 5:
              var i = null;
              switch (Z.tag) {
                case 26:
                  i = Z.memoizedState;
                case 5:
                case 27:
                  var c = Z;
                  if (i ? Xy(i) : c.stateNode.complete) {
                    I = 0, cl = null;
                    var f = c.sibling;
                    if (f !== null) Z = f;
                    else {
                      var o = c.return;
                      o !== null ? (Z = o, Ef(o)) : Z = null;
                    }
                    break l;
                  }
              }
              I = 0, cl = null, Cn(t, l, u, 5);
              break;
            case 6:
              I = 0, cl = null, Cn(t, l, u, 6);
              break;
            case 8:
              Rd(), pt = 6;
              break t;
            default:
              throw Error(S(462));
          }
        }
        _b();
        break;
      } catch (d) {
        hy(t, d);
      }
    while (!0);
    return he = Wa = null, H.H = a, H.A = n, $ = e, Z !== null ? 0 : (et = null, K = 0, rf(), pt);
  }
  function _b() {
    for (; Z !== null && !Qp(); )
      py(Z);
  }
  function py(t) {
    var l = Lv(t.alternate, t, Ne);
    t.memoizedProps = t.pendingProps, l === null ? Ef(t) : Z = l;
  }
  function T0(t) {
    var l = t, e = l.alternate;
    switch (l.tag) {
      case 15:
      case 0:
        l = o0(
          e,
          l,
          l.pendingProps,
          l.type,
          void 0,
          K
        );
        break;
      case 11:
        l = o0(
          e,
          l,
          l.pendingProps,
          l.type.render,
          l.ref,
          K
        );
        break;
      case 5:
        gd(l);
        var a = l;
        a === Bt && (j ? (kc(a), a.tag === 5 && a.stateNode != null && (ft = a.stateNode)) : (kc(a), j = !0));
      default:
        Gv(e, l), l = Z = jh(l, Ne), l = Lv(e, l, Ne);
    }
    t.memoizedProps = t.pendingProps, l === null ? Ef(t) : Z = l;
  }
  function Cn(t, l, e, a) {
    he = Wa = null, gd(l), Rn = null, ei = 0;
    var n = l.return;
    try {
      if (hb(
        t,
        n,
        l,
        e,
        K
      )) {
        pt = 1, Kc(
          t,
          wl(e, t.current)
        ), Z = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw Z = n, u;
      pt = 1, Kc(
        t,
        wl(e, t.current)
      ), Z = null;
      return;
    }
    l.flags & 32768 ? (j || a === 1 ? t = !0 : au || (K & 536870912) !== 0 ? t = !1 : (Xe = t = !0, (a === 2 || a === 9 || a === 3 || a === 6) && (a = Lt.current, a !== null && a.tag === 13 && (a.flags |= 16384))), by(l, t)) : Ef(l);
  }
  function Ef(t) {
    var l = t;
    do {
      if ((l.flags & 32768) !== 0) {
        by(
          l,
          Xe
        );
        return;
      }
      t = l.return;
      var e = pb(
        l.alternate,
        l,
        Ne
      );
      if (e !== null) {
        Z = e;
        return;
      }
      if (l = l.sibling, l !== null) {
        Z = l;
        return;
      }
      Z = l = t;
    } while (l !== null);
    pt === 0 && (pt = 5);
  }
  function by(t, l) {
    do {
      var e = bb(t.alternate, t);
      if (e !== null) {
        e.flags &= 32767, Z = e;
        return;
      }
      if (e = t.return, e !== null && (e.flags |= 32768, e.subtreeFlags = 0, e.deletions = null), !l && (t = t.sibling, t !== null)) {
        Z = t;
        return;
      }
      Z = t = e;
    } while (t !== null);
    pt = 6, Z = null;
  }
  function N0(t, l, e, a, n, u, i, c, f, o, d, y) {
    t.cancelPendingCommit = null;
    do
      zf();
    while (vt !== 0);
    if (($ & 6) !== 0) throw Error(S(327));
    if (l !== null) {
      if (l === t.current) throw Error(S(177));
      t === et && (Z = et = null, K = 0), Va = l, Rl = t, Pl = e, Cs = n, dy = a, Ab(
        t,
        l,
        e,
        i,
        c,
        f,
        y
      );
    }
  }
  function Ab(t, l, e, a, n, u, i) {
    var c = l.lanes | l.childLanes;
    if (As = c, c |= ad, t1(
      t,
      e,
      c,
      a,
      n,
      u
    ), Yn = null, (e & 335544064) === e ? (kn = eb(t), a = 10262) : (kn = null, a = 10256), (l.subtreeFlags & a) !== 0 || (l.flags & a) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, Rb(Rc, function() {
      return Us(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), Wc = !1, a = (l.flags & 13878) !== 0, (l.subtreeFlags & 13878) !== 0 || a) {
      a = H.T, H.T = null, n = W.p, W.p = 2, u = $, $ |= 4;
      try {
        Sb(t, l, e);
      } finally {
        $ = u, W.p = n, H.T = a;
      }
    }
    vt = 1, Wc ? xn = Ib(
      i,
      t.containerInfo,
      kn,
      Ds,
      Ms,
      Db,
      Bs,
      Us,
      Cb,
      null,
      null
    ) : (Ds(), Ms(), Bs());
  }
  function Cb(t) {
    if (vt !== 0) {
      var l = Rl.onRecoverableError;
      l(t, { componentStack: null });
    }
  }
  function Db() {
    vt === 3 && (vt = 0, ny(Va, Rl), vt = 4);
  }
  function Ds() {
    if (vt === 1) {
      vt = 0;
      var t = Rl, l = Va, e = Pl, a = (l.flags & 13878) !== 0;
      if ((l.subtreeFlags & 13878) !== 0 || a) {
        a = H.T, H.T = null;
        var n = W.p;
        W.p = 2;
        var u = $;
        $ |= 4;
        try {
          qu = Fc = !1, ey(l, t, e), e = xs;
          var i = Rh(t.containerInfo), c = e.focusedElem, f = e.selectionRange;
          if (i !== c && c && c.ownerDocument && Uh(
            c.ownerDocument.documentElement,
            c
          )) {
            if (f !== null && ed(c)) {
              var o = f.start, d = f.end;
              if (d === void 0 && (d = o), "selectionStart" in c)
                c.selectionStart = o, c.selectionEnd = Math.min(
                  d,
                  c.value.length
                );
              else {
                var y = c.ownerDocument || document, r = y && y.defaultView || window;
                if (r.getSelection) {
                  var h = r.getSelection(), p = c.textContent.length, w = Math.min(f.start, p), D = f.end === void 0 ? w : Math.min(f.end, p);
                  !h.extend && w > D && (i = D, D = w, w = i);
                  var m = Ym(
                    c,
                    w
                  ), s = Ym(
                    c,
                    D
                  );
                  if (m && s && (h.rangeCount !== 1 || h.anchorNode !== m.node || h.anchorOffset !== m.offset || h.focusNode !== s.node || h.focusOffset !== s.offset)) {
                    var v = y.createRange();
                    v.setStart(m.node, m.offset), h.removeAllRanges(), w > D ? (h.addRange(v), h.extend(s.node, s.offset)) : (v.setEnd(s.node, s.offset), h.addRange(v));
                  }
                }
              }
            }
            for (y = [], h = c; h = h.parentNode; )
              h.nodeType === 1 && y.push({
                element: h,
                left: h.scrollLeft,
                top: h.scrollTop
              });
            for (typeof c.focus == "function" && c.focus(), c = 0; c < y.length; c++) {
              var g = y[c];
              g.element.scrollLeft = g.left, g.element.scrollTop = g.top;
            }
          }
          Fn = !!qs, xs = qs = null;
        } finally {
          $ = u, W.p = n, H.T = a;
        }
      }
      t.current = l, vt = 2;
    }
  }
  function Ms() {
    if (vt === 2) {
      vt = 0;
      var t = Rl, l = Va, e = (l.flags & 8772) !== 0;
      if ((l.subtreeFlags & 8772) !== 0 || e) {
        e = H.T, H.T = null;
        var a = W.p;
        W.p = 2;
        var n = $;
        $ |= 4;
        try {
          Wv(t, l.alternate, l);
        } finally {
          $ = n, W.p = a, H.T = e;
        }
      }
      vt = 3;
    }
  }
  function Bs() {
    if (vt === 4 || vt === 3) {
      vt = 0;
      var t = xn;
      xn = null, Vp();
      var l = Rl, e = Va, a = Pl, n = dy, u = (a & 335544064) === a ? 10262 : 10256;
      if ((e.subtreeFlags & u) !== 0 || (e.flags & u) !== 0 ? vt = 5 : (vt = 0, Va = Rl = null, Sy(l, l.pendingLanes)), u = l.pendingLanes, u === 0 && (Ie = null), Ws(a), e = e.stateNode, ml && typeof ml.onCommitFiberRoot == "function")
        try {
          ml.onCommitFiberRoot(
            mi,
            e,
            void 0,
            (e.current.flags & 128) === 128
          );
        } catch {
        }
      if (n !== null) {
        e = H.T, u = W.p, W.p = 2, H.T = null;
        try {
          for (var i = l.onRecoverableError, c = 0; c < n.length; c++) {
            var f = n[c];
            i(f.value, {
              componentStack: f.stack
            });
          }
        } finally {
          H.T = e, W.p = u;
        }
      }
      if (n = Yn, i = kn, kn = null, n !== null && (Yn = null, i === null && (i = []), t !== null))
        for (f = 0; f < n.length; f++)
          e = (0, n[f])(
            i
          ), e !== void 0 && t.finished.finally(e);
      (Pl & 3) !== 0 && zf(), ee(l), u = l.pendingLanes, (a & 261930) !== 0 && (u & 42) !== 0 ? l === wc ? $u++ : ($u = 0, wc = l) : ($u = 0, wc = null), Ti(0, !1);
    }
  }
  function Sy(t, l) {
    (t.pooledCacheLanes &= l) === 0 && (l = t.pooledCache, l != null && (t.pooledCache = null, pi(l)));
  }
  function zf() {
    return xn !== null && (xn.skipTransition(), xn = null), Ds(), Ms(), Bs(), Us();
  }
  function Us() {
    if (vt !== 5) return !1;
    var t = Rl, l = As;
    As = 0;
    var e = Ws(Pl), a = H.T, n = W.p;
    try {
      W.p = 32 > e ? 32 : e, H.T = null, e = Cs, Cs = null;
      var u = Rl, i = Pl;
      if (vt = 0, Va = Rl = null, Pl = 0, ($ & 6) !== 0) throw Error(S(331));
      var c = $;
      if ($ |= 4, fy(u.current), uy(
        u,
        u.current,
        i,
        e
      ), $ = c, Ti(0, !1), ml && typeof ml.onPostCommitFiberRoot == "function")
        try {
          ml.onPostCommitFiberRoot(mi, u);
        } catch {
        }
      return !0;
    } finally {
      W.p = n, H.T = a, Sy(t, l);
    }
  }
  function E0(t, l, e) {
    l = wl(e, l), l = rs(t.stateNode, l, 2), t = $e(t, l, 2), t !== null && (vi(t, 2), ee(t));
  }
  function tt(t, l, e) {
    if (t.tag === 3)
      E0(t, t, e);
    else
      for (; l !== null; ) {
        if (l.tag === 3) {
          E0(
            l,
            t,
            e
          );
          break;
        } else if (l.tag === 1) {
          var a = l.stateNode;
          if (typeof l.type.getDerivedStateFromError == "function" || typeof a.componentDidCatch == "function" && (Ie === null || !Ie.has(a))) {
            t = wl(e, t), e = Hv(2), a = $e(l, e, 2), a !== null && (qv(
              e,
              a,
              l,
              t
            ), vi(a, 2), ee(a));
            break;
          }
        }
        l = l.return;
      }
  }
  function Ao(t, l, e) {
    var a = t.pingCache;
    if (a === null) {
      a = t.pingCache = new Eb();
      var n = /* @__PURE__ */ new Set();
      a.set(l, n);
    } else
      n = a.get(l), n === void 0 && (n = /* @__PURE__ */ new Set(), a.set(l, n));
    n.has(e) || (Ud = !0, n.add(e), t = Mb.bind(null, t, l, e), l.then(t, t));
  }
  function Mb(t, l, e) {
    var a = t.pingCache;
    a !== null && a.delete(l), t.pingedLanes |= t.suspendedLanes & e, t.warmLanes &= ~e, et === t && (K & e) === e && ((pt === 4 || pt === 3 && (K & 62914560) === K && 300 > rl() - Tf) && ($ & 2) === 0 ? Zn(t, 0) : Ic |= e, Qn === K && (Qn = 0)), ee(t);
  }
  function Ty(t, l) {
    l === 0 && (l = dh()), t = $a(t, l), t !== null && (vi(t, l), ee(t));
  }
  function Bb(t) {
    var l = t.memoizedState, e = 0;
    l !== null && (e = l.retryLane), Ty(t, e);
  }
  function Ub(t, l) {
    var e = 0;
    switch (t.tag) {
      case 31:
      case 13:
        var a = t.stateNode, n = t.memoizedState;
        n !== null && (e = n.retryLane);
        break;
      case 19:
        a = t.stateNode;
        break;
      case 22:
        a = t.stateNode._retryCache;
        break;
      default:
        throw Error(S(314));
    }
    a !== null && a.delete(l), Ty(t, e);
  }
  function Rb(t, l) {
    return Js(t, l);
  }
  var Kn = null, gn = null, Rs = !1, ef = !1, Co = !1, Ve = 0;
  function ee(t) {
    t !== gn && t.next === null && (gn === null ? Kn = gn = t : gn = gn.next = t), ef = !0, Rs || (Rs = !0, qb());
  }
  function Ti(t, l) {
    if (!Co && ef) {
      Co = !0;
      do
        for (var e = !1, a = Kn; a !== null; ) {
          if (!l)
            if (t !== 0) {
              var n = a.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = a.suspendedLanes, c = a.pingedLanes;
                u = (1 << 31 - hl(42 | t) + 1) - 1, u &= n & ~(i & ~c), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (e = !0, z0(a, u));
            } else
              u = K, u = cf(
                a,
                a === et ? u : 0,
                a.cancelPendingCommit !== null || a.timeoutHandle !== -1
              ), (u & 3) === 0 || hi(a, u) || (e = !0, z0(a, u));
          a = a.next;
        }
      while (e);
      Co = !1;
    }
  }
  function Hb() {
    Ny();
  }
  function Ny() {
    ef = Rs = !1;
    var t = 0;
    Ve !== 0 && Vb() && (t = Ve);
    for (var l = rl(), e = null, a = Kn; a !== null; ) {
      var n = a.next, u = Ey(a, l);
      u === 0 ? (a.next = null, e === null ? Kn = n : e.next = n, n === null && (gn = e)) : (e = a, (t !== 0 || (u & 3) !== 0) && (ef = !0)), a = n;
    }
    vt !== 0 && vt !== 5 || Ti(t, !1), Ve !== 0 && (Ve = 0);
  }
  function Ey(t, l) {
    for (var e = t.suspendedLanes, a = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - hl(u), c = 1 << i, f = n[i];
      f === -1 ? ((c & e) === 0 || (c & a) !== 0) && (n[i] = Pp(c, l)) : f <= l && (t.expiredLanes |= c), u &= ~c;
    }
    if (l = et, e = K, e = cf(
      t,
      t === l ? e : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a = t.callbackNode, e === 0 || t === l && (I === 2 || I === 9) || t.cancelPendingCommit !== null)
      return a !== null && a !== null && io(a), t.callbackNode = null, t.callbackPriority = 0;
    if ((e & 3) === 0 || hi(t, e)) {
      if (l = e & -e, l === t.callbackPriority) return l;
      switch (a !== null && io(a), Ws(e)) {
        case 2:
        case 8:
          e = fh;
          break;
        case 32:
          e = Rc;
          break;
        case 268435456:
          e = oh;
          break;
        default:
          e = Rc;
      }
      return a = zy.bind(null, t), e = Js(e, a), t.callbackPriority = l, t.callbackNode = e, l;
    }
    return a !== null && a !== null && io(a), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function zy(t, l) {
    if (vt !== 0 && vt !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var e = t.callbackNode;
    if (zf() && t.callbackNode !== e)
      return null;
    var a = K;
    return a = cf(
      t,
      t === et ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a === 0 ? null : (my(t, a, l), Ey(t, rl()), t.callbackNode != null && t.callbackNode === e ? zy.bind(null, t) : null);
  }
  function z0(t, l) {
    if (zf()) return null;
    my(t, l, !0);
  }
  function qb() {
    Kb(function() {
      ($ & 6) !== 0 ? Js(
        ch,
        Hb
      ) : Ny();
    });
  }
  function Hd() {
    if (Ve === 0) {
      var t = Ga;
      t === 0 && (t = Zi, Zi <<= 1, (Zi & 261888) === 0 && (Zi = 256)), Ve = t;
    }
    return Ve;
  }
  function w0(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : mc(t);
  }
  function xb(t, l, e, a, n) {
    if (l === "submit" && e && e.stateNode === n) {
      var u = w0(
        (n[il] || null).action
      ), i = a.submitter;
      i && (l = (l = i[il] || null) ? w0(l.formAction) : i.getAttribute("formAction"), l !== null && (u = l, i = null));
      var c = new of(
        "action",
        "action",
        null,
        a,
        n
      );
      t.push({
        event: c,
        listeners: [
          {
            instance: null,
            listener: function() {
              if (a.defaultPrevented) {
                if (Ve !== 0) {
                  var f = new FormData(n, i);
                  ss(
                    e,
                    {
                      pending: !0,
                      data: f,
                      method: n.method,
                      action: u
                    },
                    null,
                    f
                  );
                }
              } else
                typeof u == "function" && (c.preventDefault(), f = new FormData(n, i), ss(
                  e,
                  {
                    pending: !0,
                    data: f,
                    method: n.method,
                    action: u
                  },
                  u,
                  f
                ));
            },
            currentTarget: n
          }
        ]
      });
    }
  }
  for (cc = 0; cc < Po.length; cc++)
    fc = Po[cc], O0 = fc.toLowerCase(), _0 = fc[0].toUpperCase() + fc.slice(1), Hl(
      O0,
      "on" + _0
    );
  var fc, O0, _0, cc;
  Hl(qh, "onAnimationEnd");
  Hl(xh, "onAnimationIteration");
  Hl(Yh, "onAnimationStart");
  Hl("dblclick", "onDoubleClick");
  Hl("focusin", "onFocus");
  Hl("focusout", "onBlur");
  Hl(J1, "onTransitionRun");
  Hl($1, "onTransitionStart");
  Hl(W1, "onTransitionCancel");
  Hl(kh, "onTransitionEnd");
  Gn("onMouseEnter", ["mouseout", "mouseover"]);
  Gn("onMouseLeave", ["mouseout", "mouseover"]);
  Gn("onPointerEnter", ["pointerout", "pointerover"]);
  Gn("onPointerLeave", ["pointerout", "pointerover"]);
  Ka(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  Ka(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  Ka("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  Ka(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  Ka(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  Ka(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var ui = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), Yb = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(ui)
  );
  function wy(t, l) {
    l = (l & 4) !== 0;
    for (var e = 0; e < t.length; e++) {
      var a = t[e], n = a.event;
      a = a.listeners;
      t: {
        var u = void 0;
        if (l)
          for (var i = a.length - 1; 0 <= i; i--) {
            var c = a[i], f = c.instance, o = c.currentTarget;
            if (c = c.listener, f !== u && n.isPropagationStopped())
              break t;
            u = c, n.currentTarget = o;
            try {
              u(n);
            } catch (d) {
              qc(d);
            }
            n.currentTarget = null, u = f;
          }
        else
          for (i = 0; i < a.length; i++) {
            if (c = a[i], f = c.instance, o = c.currentTarget, c = c.listener, f !== u && n.isPropagationStopped())
              break t;
            u = c, n.currentTarget = o;
            try {
              u(n);
            } catch (d) {
              qc(d);
            }
            n.currentTarget = null, u = f;
          }
      }
    }
  }
  function V(t, l) {
    var e = l[Tm];
    e === void 0 && (e = l[Tm] = /* @__PURE__ */ new Set());
    var a = t + "__bubble";
    e.has(a) || (Oy(l, t, 2, !1), e.add(a));
  }
  function Do(t, l, e) {
    var a = 0;
    l && (a |= 4), Oy(
      e,
      t,
      a,
      l
    );
  }
  var oc = "_reactListening" + Math.random().toString(36).slice(2);
  function qd(t) {
    if (!t[oc]) {
      t[oc] = !0, gh.forEach(function(e) {
        e !== "selectionchange" && (Yb.has(e) || Do(e, !1, t), Do(e, !0, t));
      });
      var l = t.nodeType === 9 ? t : t.ownerDocument;
      l === null || l[oc] || (l[oc] = !0, Do("selectionchange", !1, l));
    }
  }
  function Oy(t, l, e, a) {
    switch (Wy(l)) {
      case 2:
        var n = DS;
        break;
      case 8:
        n = MS;
        break;
      default:
        n = Xd;
    }
    e = n.bind(
      null,
      l,
      e,
      t
    ), n = void 0, !$o || l !== "touchstart" && l !== "touchmove" && l !== "wheel" || (n = !0), a ? n !== void 0 ? t.addEventListener(l, e, {
      capture: !0,
      passive: n
    }) : t.addEventListener(l, e, !0) : n !== void 0 ? t.addEventListener(l, e, {
      passive: n
    }) : t.addEventListener(l, e, !1);
  }
  function Mo(t, l, e, a, n) {
    var u = a;
    if ((l & 1) === 0 && (l & 2) === 0 && a !== null)
      t: for (; ; ) {
        if (a === null) return;
        var i = a.tag;
        if (i === 3 || i === 4) {
          var c = a.stateNode.containerInfo;
          if (c === n) break;
          if (i === 4)
            for (i = a.return; i !== null; ) {
              var f = i.tag;
              if ((f === 3 || f === 4) && i.stateNode.containerInfo === n)
                return;
              i = i.return;
            }
          for (; c !== null; ) {
            if (i = Ma(c), i === null) return;
            if (f = i.tag, f === 5 || f === 6 || f === 26 || f === 27) {
              a = u = i;
              continue t;
            }
            c = c.parentNode;
          }
        }
        a = a.return;
      }
    wh(function() {
      var o = u, d = Is(e), y = [];
      t: {
        var r = Lh.get(t);
        if (r !== void 0) {
          var h = of, p = t;
          switch (t) {
            case "keypress":
              if (vc(e) === 0) break t;
            case "keydown":
            case "keyup":
              h = z1;
              break;
            case "focusin":
              p = "focus", h = mo;
              break;
            case "focusout":
              p = "blur", h = mo;
              break;
            case "beforeblur":
            case "afterblur":
              h = mo;
              break;
            case "click":
              if (e.button === 2) break t;
            case "auxclick":
            case "dblclick":
            case "mousedown":
            case "mousemove":
            case "mouseup":
            case "mouseout":
            case "mouseover":
            case "contextmenu":
              h = Cm;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              h = r1;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              h = C1;
              break;
            case qh:
            case xh:
            case Yh:
              h = v1;
              break;
            case kh:
              h = M1;
              break;
            case "scroll":
            case "scrollend":
              h = s1;
              break;
            case "wheel":
              h = U1;
              break;
            case "copy":
            case "cut":
            case "paste":
              h = g1;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              h = Mm;
              break;
            case "submit":
              h = _1;
              break;
            case "toggle":
            case "beforetoggle":
              h = H1;
          }
          var w = (l & 4) !== 0, D = !w && (t === "scroll" || t === "scrollend"), m = w ? r !== null ? r + "Capture" : null : r;
          w = [];
          for (var s = o, v; s !== null; ) {
            var g = s;
            if (v = g.stateNode, g = g.tag, g !== 5 && g !== 26 && g !== 27 || v === null || m === null || (g = Fu(s, m), g != null && w.push(
              ii(s, g, v)
            )), D) break;
            s = s.return;
          }
          0 < w.length && (r = new h(
            r,
            p,
            null,
            e,
            d
          ), y.push({ event: r, listeners: w }));
        }
      }
      if ((l & 7) === 0) {
        t: {
          if (h = t === "mouseover" || t === "pointerover", r = t === "mouseout" || t === "pointerout", h && e !== Jo && (p = e.relatedTarget || e.fromElement) && (Ma(p) || p[Pn]))
            break t;
          (r || h) && (p = d.window === d ? d : (h = d.ownerDocument) ? h.defaultView || h.parentWindow : window, r ? (h = e.relatedTarget || e.toElement, r = o, h = h ? Ma(h) : null, h !== null && (D = ri(h), w = h.tag, h !== D || w !== 5 && w !== 27 && w !== 6) && (h = null)) : (r = null, h = o), r !== h && (w = Cm, g = "onMouseLeave", m = "onMouseEnter", s = "mouse", (t === "pointerout" || t === "pointerover") && (w = Mm, g = "onPointerLeave", m = "onPointerEnter", s = "pointer"), D = r == null ? p : Ru(r), v = h == null ? p : Ru(h), p = new w(
            g,
            s + "leave",
            r,
            e,
            d
          ), p.target = D, p.relatedTarget = v, g = null, Ma(d) === o && (w = new w(
            m,
            s + "enter",
            h,
            e,
            d
          ), w.target = v, w.relatedTarget = D, g = w), D = g, w = r && h ? qo(
            r,
            h,
            kb
          ) : null, r !== null && A0(
            y,
            p,
            r,
            w,
            !1
          ), h !== null && D !== null && A0(
            y,
            D,
            h,
            w,
            !0
          )));
        }
        t: {
          if (r = o ? Ru(o) : window, h = r.nodeName && r.nodeName.toLowerCase(), h === "select" || h === "input" && r.type === "file")
            var z = Hm;
          else if (Rm(r))
            if (Mh)
              z = V1;
            else {
              z = X1;
              var U = j1;
            }
          else
            h = r.nodeName, !h || h.toLowerCase() !== "input" || r.type !== "checkbox" && r.type !== "radio" ? o && Fs(o.elementType) && (z = Hm) : z = Q1;
          if (z && (z = z(t, o))) {
            Dh(
              y,
              z,
              e,
              d
            );
            break t;
          }
          U && U(t, r, o);
        }
        switch (U = o ? Ru(o) : window, t) {
          case "focusin":
            (Rm(U) || U.contentEditable === "true") && (En = U, Fo = o, ku = null);
            break;
          case "focusout":
            ku = Fo = En = null;
            break;
          case "mousedown":
            Io = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            Io = !1, km(y, e, d);
            break;
          case "selectionchange":
            if (K1) break;
          case "keydown":
          case "keyup":
            km(y, e, d);
        }
        var _;
        if (ld)
          t: {
            switch (t) {
              case "compositionstart":
                var N = "onCompositionStart";
                break t;
              case "compositionend":
                N = "onCompositionEnd";
                break t;
              case "compositionupdate":
                N = "onCompositionUpdate";
                break t;
            }
            N = void 0;
          }
        else
          Nn ? Ah(t, e) && (N = "onCompositionEnd") : t === "keydown" && e.keyCode === 229 && (N = "onCompositionStart");
        N && (_h && e.locale !== "ko" && (Nn || N !== "onCompositionStart" ? N === "onCompositionEnd" && Nn && (_ = Oh()) : (Ge = d, Ps = "value" in Ge ? Ge.value : Ge.textContent, Nn = !0)), U = af(o, N), 0 < U.length && (N = new Dm(
          N,
          t,
          null,
          e,
          d
        ), y.push({ event: N, listeners: U }), _ ? N.data = _ : (_ = Ch(e), _ !== null && (N.data = _)))), (_ = x1 ? Y1(t, e) : k1(t, e)) && (N = af(o, "onBeforeInput"), 0 < N.length && (U = new Dm(
          "onBeforeInput",
          "beforeinput",
          null,
          e,
          d
        ), y.push({
          event: U,
          listeners: N
        }), U.data = _)), xb(
          y,
          t,
          o,
          e,
          d
        );
      }
      wy(y, l);
    });
  }
  function ii(t, l, e) {
    return {
      instance: t,
      listener: l,
      currentTarget: e
    };
  }
  function af(t, l) {
    for (var e = l + "Capture", a = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = Fu(t, e), n != null && a.unshift(
        ii(t, n, u)
      ), n = Fu(t, l), n != null && a.push(
        ii(t, n, u)
      )), t.tag === 3) return a;
      t = t.return;
    }
    return [];
  }
  function kb(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function A0(t, l, e, a, n) {
    for (var u = l._reactName, i = []; e !== null && e !== a; ) {
      var c = e, f = c.alternate, o = c.stateNode;
      if (c = c.tag, f !== null && f === a) break;
      c !== 5 && c !== 26 && c !== 27 || o === null || (f = o, n ? (o = Fu(e, u), o != null && i.unshift(
        ii(e, o, f)
      )) : n || (o = Fu(e, u), o != null && i.push(
        ii(e, o, f)
      ))), e = e.return;
    }
    i.length !== 0 && t.push({ event: l, listeners: i });
  }
  var Lb = /\r\n?/g, Gb = /\u0000|\uFFFD/g;
  function C0(t) {
    return (typeof t == "string" ? t : "" + t).replace(Lb, `
`).replace(Gb, "");
  }
  function _y(t, l) {
    return l = C0(l), C0(t) === l;
  }
  function P(t, l, e, a, n, u) {
    switch (e) {
      case "children":
        if (typeof a == "string")
          l === "body" || l === "textarea" && a === "" || jn(t, a);
        else if (typeof a == "number" || typeof a == "bigint")
          l !== "body" && jn(t, "" + a);
        else return;
        break;
      case "className":
        $i(t, "class", a);
        break;
      case "tabIndex":
        $i(t, "tabindex", a);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        $i(t, e, a);
        break;
      case "style":
        zh(t, a, u);
        return;
      case "data":
        if (l !== "object") {
          $i(t, "data", a);
          break;
        }
      case "src":
      case "href":
        if (a === "" && (l !== "a" || e !== "href")) {
          t.removeAttribute(e);
          break;
        }
        if (a == null || typeof a == "function" || typeof a == "symbol" || typeof a == "boolean") {
          t.removeAttribute(e);
          break;
        }
        a = mc(a), t.setAttribute(e, a);
        break;
      case "action":
      case "formAction":
        if (typeof a == "function") {
          t.setAttribute(
            e,
            "javascript:throw new Error('A React form was unexpectedly submitted. If you called form.submit() manually, consider using form.requestSubmit() instead. If you\\'re trying to use event.stopPropagation() in a submit event handler, consider also calling event.preventDefault().')"
          );
          break;
        } else
          typeof u == "function" && (e === "formAction" ? (l !== "input" && P(t, l, "name", n.name, n, null), P(
            t,
            l,
            "formEncType",
            n.formEncType,
            n,
            null
          ), P(
            t,
            l,
            "formMethod",
            n.formMethod,
            n,
            null
          ), P(
            t,
            l,
            "formTarget",
            n.formTarget,
            n,
            null
          )) : (P(t, l, "encType", n.encType, n, null), P(t, l, "method", n.method, n, null), P(t, l, "target", n.target, n, null)));
        if (a == null || typeof a == "symbol" || typeof a == "boolean") {
          t.removeAttribute(e);
          break;
        }
        a = mc(a), t.setAttribute(e, a);
        break;
      case "onClick":
        a != null && (t.onclick = $l);
        return;
      case "onScroll":
        a != null && V("scroll", t);
        return;
      case "onScrollEnd":
        a != null && V("scrollend", t);
        return;
      case "dangerouslySetInnerHTML":
        if (a != null) {
          if (typeof a != "object" || !("__html" in a))
            throw Error(S(61));
          if (e = a.__html, e != null) {
            if (n.children != null) throw Error(S(60));
            u?.__html !== e && (() => {
              throw Error("This page makes no HTML from text.");
            })();
          }
        }
        break;
      case "multiple":
        t.multiple = a && typeof a != "function" && typeof a != "symbol";
        break;
      case "muted":
        t.muted = a && typeof a != "function" && typeof a != "symbol";
        break;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "defaultValue":
      case "defaultChecked":
      case "ref":
        break;
      case "autoFocus":
        break;
      case "xlinkHref":
        if (a == null || typeof a == "function" || typeof a == "boolean" || typeof a == "symbol") {
          t.removeAttribute("xlink:href");
          break;
        }
        e = mc(a), t.setAttributeNS(
          "http://www.w3.org/1999/xlink",
          "xlink:href",
          e
        );
        break;
      case "contentEditable":
      case "spellCheck":
      case "draggable":
      case "value":
      case "autoReverse":
      case "externalResourcesRequired":
      case "focusable":
      case "preserveAlpha":
        a != null && typeof a != "function" && typeof a != "symbol" ? t.setAttribute(e, a) : t.removeAttribute(e);
        break;
      case "inert":
      case "allowFullScreen":
      case "async":
      case "autoPlay":
      case "controls":
      case "credentialless":
      case "default":
      case "defer":
      case "disabled":
      case "disablePictureInPicture":
      case "disableRemotePlayback":
      case "formNoValidate":
      case "hidden":
      case "loop":
      case "noModule":
      case "noValidate":
      case "open":
      case "playsInline":
      case "readOnly":
      case "required":
      case "reversed":
      case "scoped":
      case "seamless":
      case "itemScope":
        a && typeof a != "function" && typeof a != "symbol" ? t.setAttribute(e, "") : t.removeAttribute(e);
        break;
      case "capture":
      case "download":
        a === !0 ? t.setAttribute(e, "") : a !== !1 && a != null && typeof a != "function" && typeof a != "symbol" ? t.setAttribute(e, a) : t.removeAttribute(e);
        break;
      case "cols":
      case "rows":
      case "size":
      case "span":
        a != null && typeof a != "function" && typeof a != "symbol" && !isNaN(a) && 1 <= a ? t.setAttribute(e, a) : t.removeAttribute(e);
        break;
      case "rowSpan":
      case "start":
        a == null || typeof a == "function" || typeof a == "symbol" || isNaN(a) ? t.removeAttribute(e) : t.setAttribute(e, a);
        break;
      case "popover":
        V("beforetoggle", t), V("toggle", t), rc(t, "popover", a);
        break;
      case "xlinkActuate":
        de(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          a
        );
        break;
      case "xlinkArcrole":
        de(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          a
        );
        break;
      case "xlinkRole":
        de(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          a
        );
        break;
      case "xlinkShow":
        de(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          a
        );
        break;
      case "xlinkTitle":
        de(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          a
        );
        break;
      case "xlinkType":
        de(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          a
        );
        break;
      case "xmlBase":
        de(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          a
        );
        break;
      case "xmlLang":
        de(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          a
        );
        break;
      case "xmlSpace":
        de(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          a
        );
        break;
      case "is":
        rc(t, "is", a);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < e.length) || e[0] !== "o" && e[0] !== "O" || e[1] !== "n" && e[1] !== "N")
          e = f1.get(e) || e, rc(t, e, a);
        else return;
    }
    J = !0;
  }
  function Hs(t, l, e, a, n, u) {
    switch (e) {
      case "style":
        zh(t, a, u);
        return;
      case "dangerouslySetInnerHTML":
        if (a != null) {
          if (typeof a != "object" || !("__html" in a))
            throw Error(S(61));
          if (e = a.__html, e != null) {
            if (n.children != null) throw Error(S(60));
            u?.__html !== e && (() => {
              throw Error("This page makes no HTML from text.");
            })();
          }
        }
        break;
      case "children":
        if (typeof a == "string") jn(t, a);
        else if (typeof a == "number" || typeof a == "bigint")
          jn(t, "" + a);
        else return;
        break;
      case "onScroll":
        a != null && V("scroll", t);
        return;
      case "onScrollEnd":
        a != null && V("scrollend", t);
        return;
      case "onClick":
        a != null && (t.onclick = $l);
        return;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "ref":
        return;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!ph.hasOwnProperty(e))
          t: {
            if (e[0] === "o" && e[1] === "n" && (n = e.endsWith("Capture"), u = e.slice(2, n ? e.length - 7 : void 0), l = t[il] || null, l = l != null ? l[e] : null, typeof l == "function" && t.removeEventListener(u, l, n), typeof a == "function")) {
              typeof l != "function" && l !== null && (e in t ? t[e] = null : t.hasAttribute(e) && t.removeAttribute(e)), t.addEventListener(u, a, n);
              break t;
            }
            J = !0, e in t ? t[e] = a : a === !0 ? t.setAttribute(e, "") : rc(t, e, a);
          }
        return;
    }
    J = !0;
  }
  function kt(t, l, e) {
    switch (l) {
      case "div":
      case "span":
      case "svg":
      case "path":
      case "a":
      case "g":
      case "p":
      case "li":
        break;
      case "img":
        V("error", t), V("load", t);
        var a = !1, n = !1, u;
        for (u in e)
          if (e.hasOwnProperty(u)) {
            var i = e[u];
            if (i != null)
              switch (u) {
                case "src":
                  a = !0;
                  break;
                case "srcSet":
                  n = !0;
                  break;
                case "children":
                case "dangerouslySetInnerHTML":
                  throw Error(S(137, l));
                default:
                  P(t, l, u, i, e, null);
              }
          }
        n && P(t, l, "srcSet", e.srcSet, e, null), a && P(t, l, "src", e.src, e, null);
        return;
      case "input":
        V("invalid", t);
        var c = u = i = n = null, f = null, o = null;
        for (a in e)
          if (e.hasOwnProperty(a)) {
            var d = e[a];
            if (d != null)
              switch (a) {
                case "name":
                  n = d;
                  break;
                case "type":
                  i = d;
                  break;
                case "checked":
                  f = d;
                  break;
                case "defaultChecked":
                  o = d;
                  break;
                case "value":
                  u = d;
                  break;
                case "defaultValue":
                  c = d;
                  break;
                case "children":
                case "dangerouslySetInnerHTML":
                  if (d != null)
                    throw Error(S(137, l));
                  break;
                default:
                  P(t, l, a, d, e, null);
              }
          }
        Th(
          t,
          u,
          c,
          f,
          o,
          i,
          n,
          !1
        );
        return;
      case "select":
        V("invalid", t), a = i = u = null;
        for (n in e)
          if (e.hasOwnProperty(n) && (c = e[n], c != null))
            switch (n) {
              case "value":
                u = c;
                break;
              case "defaultValue":
                i = c;
                break;
              case "multiple":
                a = c;
              default:
                P(t, l, n, c, e, null);
            }
        l = u, e = i, t.multiple = !!a, l != null ? Mn(t, !!a, l, !1) : e != null && Mn(t, !!a, e, !0);
        return;
      case "textarea":
        V("invalid", t), u = n = a = null;
        for (i in e)
          if (e.hasOwnProperty(i) && (c = e[i], c != null))
            switch (i) {
              case "value":
                a = c;
                break;
              case "defaultValue":
                n = c;
                break;
              case "children":
                u = c;
                break;
              case "dangerouslySetInnerHTML":
                if (c != null) throw Error(S(91));
                break;
              default:
                P(t, l, i, c, e, null);
            }
        Eh(t, a, n, u);
        return;
      case "option":
        for (f in e)
          e.hasOwnProperty(f) && (a = e[f], a != null) && (f === "selected" ? t.selected = a && typeof a != "function" && typeof a != "symbol" : P(t, l, f, a, e, null));
        return;
      case "dialog":
        V("beforetoggle", t), V("toggle", t), V("cancel", t), V("close", t);
        break;
      case "iframe":
      case "object":
        V("load", t);
        break;
      case "video":
      case "audio":
        for (a = 0; a < ui.length; a++)
          V(ui[a], t);
        break;
      case "image":
        V("error", t), V("load", t);
        break;
      case "details":
        V("toggle", t);
        break;
      case "embed":
      case "source":
      case "link":
        V("error", t), V("load", t);
      case "area":
      case "base":
      case "br":
      case "col":
      case "hr":
      case "keygen":
      case "meta":
      case "param":
      case "track":
      case "wbr":
      case "menuitem":
        for (o in e)
          if (e.hasOwnProperty(o) && (a = e[o], a != null))
            switch (o) {
              case "children":
              case "dangerouslySetInnerHTML":
                throw Error(S(137, l));
              default:
                P(t, l, o, a, e, null);
            }
        return;
      default:
        if (Fs(l)) {
          for (d in e)
            e.hasOwnProperty(d) && (a = e[d], a !== void 0 && Hs(
              t,
              l,
              d,
              a,
              e,
              void 0
            ));
          return;
        }
    }
    for (c in e)
      e.hasOwnProperty(c) && (a = e[c], a != null && P(t, l, c, a, e, null));
  }
  var jb = {};
  function Xb(t, l, e, a) {
    switch (l) {
      case "div":
      case "span":
      case "svg":
      case "path":
      case "a":
      case "g":
      case "p":
      case "li":
        break;
      case "input":
        var n = null, u = null, i = null, c = null, f = null, o = null, d = null;
        for (h in e) {
          var y = e[h];
          if (e.hasOwnProperty(h) && y != null)
            switch (h) {
              case "checked":
                break;
              case "value":
                break;
              case "defaultValue":
                f = y;
              default:
                a.hasOwnProperty(h) || P(t, l, h, null, a, y);
            }
        }
        for (var r in a) {
          var h = a[r];
          if (y = e[r], a.hasOwnProperty(r) && (h != null || y != null))
            switch (r) {
              case "type":
                h !== y && (J = !0), u = h;
                break;
              case "name":
                h !== y && (J = !0), n = h;
                break;
              case "checked":
                h !== y && (J = !0), o = h;
                break;
              case "defaultChecked":
                h !== y && (J = !0), d = h;
                break;
              case "value":
                h !== y && (J = !0), i = h;
                break;
              case "defaultValue":
                h !== y && (J = !0), c = h;
                break;
              case "children":
              case "dangerouslySetInnerHTML":
                if (h != null)
                  throw Error(S(137, l));
                break;
              default:
                h !== y && P(
                  t,
                  l,
                  r,
                  h,
                  a,
                  y
                );
            }
        }
        Ko(
          t,
          i,
          c,
          f,
          o,
          d,
          u,
          n
        );
        return;
      case "select":
        h = i = c = r = null;
        for (u in e)
          if (f = e[u], e.hasOwnProperty(u) && f != null)
            switch (u) {
              case "value":
                break;
              case "multiple":
                h = f;
              default:
                a.hasOwnProperty(u) || P(
                  t,
                  l,
                  u,
                  null,
                  a,
                  f
                );
            }
        for (n in a)
          if (u = a[n], f = e[n], a.hasOwnProperty(n) && (u != null || f != null))
            switch (n) {
              case "value":
                u !== f && (J = !0), r = u;
                break;
              case "defaultValue":
                u !== f && (J = !0), c = u;
                break;
              case "multiple":
                u !== f && (J = !0), i = u;
              default:
                u !== f && P(
                  t,
                  l,
                  n,
                  u,
                  a,
                  f
                );
            }
        l = c, e = i, a = h, r != null ? Mn(t, !!e, r, !1) : !!a != !!e && (l != null ? Mn(t, !!e, l, !0) : Mn(t, !!e, e ? [] : "", !1));
        return;
      case "textarea":
        h = r = null;
        for (c in e)
          if (n = e[c], e.hasOwnProperty(c) && n != null && !a.hasOwnProperty(c))
            switch (c) {
              case "value":
                break;
              case "children":
                break;
              default:
                P(t, l, c, null, a, n);
            }
        for (i in a)
          if (n = a[i], u = e[i], a.hasOwnProperty(i) && (n != null || u != null))
            switch (i) {
              case "value":
                n !== u && (J = !0), r = n;
                break;
              case "defaultValue":
                n !== u && (J = !0), h = n;
                break;
              case "children":
                break;
              case "dangerouslySetInnerHTML":
                if (n != null) throw Error(S(91));
                break;
              default:
                n !== u && P(t, l, i, n, a, u);
            }
        Nh(t, r, h);
        return;
      case "option":
        for (var p in e)
          r = e[p], e.hasOwnProperty(p) && r != null && !a.hasOwnProperty(p) && (p === "selected" ? t.selected = !1 : P(
            t,
            l,
            p,
            null,
            a,
            r
          ));
        for (f in a)
          r = a[f], h = e[f], a.hasOwnProperty(f) && r !== h && (r != null || h != null) && (f === "selected" ? (r !== h && (J = !0), t.selected = r && typeof r != "function" && typeof r != "symbol") : P(
            t,
            l,
            f,
            r,
            a,
            h
          ));
        return;
      case "img":
      case "link":
      case "area":
      case "base":
      case "br":
      case "col":
      case "embed":
      case "hr":
      case "keygen":
      case "meta":
      case "param":
      case "source":
      case "track":
      case "wbr":
      case "menuitem":
        for (var w in e)
          r = e[w], e.hasOwnProperty(w) && r != null && !a.hasOwnProperty(w) && P(t, l, w, null, a, r);
        for (o in a)
          if (r = a[o], h = e[o], a.hasOwnProperty(o) && r !== h && (r != null || h != null))
            switch (o) {
              case "children":
              case "dangerouslySetInnerHTML":
                if (r != null)
                  throw Error(S(137, l));
                break;
              default:
                P(
                  t,
                  l,
                  o,
                  r,
                  a,
                  h
                );
            }
        return;
      default:
        if (Fs(l)) {
          for (var D in e)
            r = e[D], e.hasOwnProperty(D) && r !== void 0 && !a.hasOwnProperty(D) && Hs(
              t,
              l,
              D,
              void 0,
              a,
              r
            );
          for (d in a)
            r = a[d], h = e[d], !a.hasOwnProperty(d) || r === h || r === void 0 && h === void 0 || Hs(
              t,
              l,
              d,
              r,
              a,
              h
            );
          return;
        }
    }
    for (var m in e)
      r = e[m], e.hasOwnProperty(m) && r != null && !a.hasOwnProperty(m) && P(t, l, m, null, a, r);
    for (y in a)
      r = a[y], h = e[y], !a.hasOwnProperty(y) || r === h || r == null && h == null || P(t, l, y, r, a, h);
  }
  function D0(t) {
    switch (t) {
      case "css":
      case "script":
      case "font":
      case "img":
      case "image":
      case "input":
      case "link":
        return !0;
      default:
        return !1;
    }
  }
  function Qb() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, l = 0, e = performance.getEntriesByType("resource"), a = 0; a < e.length; a++) {
        var n = e[a], u = n.transferSize, i = n.initiatorType, c = n.duration;
        if (u && c && D0(i)) {
          for (i = 0, c = n.responseEnd, a += 1; a < e.length; a++) {
            var f = e[a], o = f.startTime;
            if (o > c) break;
            var d = f.transferSize, y = f.initiatorType;
            d && D0(y) && (f = f.responseEnd, i += d * (f < c ? 1 : (c - o) / (f - o)));
          }
          if (--a, l += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return l / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var qs = null, xs = null;
  function ci(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function M0(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function Ay(t, l) {
    if (t === 0)
      switch (l) {
        case "svg":
          return 1;
        case "math":
          return 2;
        default:
          return 0;
      }
    return t === 1 && l === "foreignObject" ? 0 : t;
  }
  function Cy(t, l, e, a) {
    return e = ci(
      e
    ).createElement(t), e[Ht] = a, e[il] = l, kt(e, t, l), Mt(e), e;
  }
  function Ys(t, l) {
    return t === "textarea" || t === "noscript" || typeof l.children == "string" || typeof l.children == "number" || typeof l.children == "bigint" || typeof l.dangerouslySetInnerHTML == "object" && l.dangerouslySetInnerHTML !== null && l.dangerouslySetInnerHTML.__html != null;
  }
  var Bo = null;
  function Vb() {
    var t = window.event;
    return t && t.type === "popstate" ? t === Bo ? !1 : (Bo = t, !0) : (Bo = null, !1);
  }
  var xd = typeof setTimeout == "function" ? setTimeout : void 0, Zb = typeof clearTimeout == "function" ? clearTimeout : void 0, B0 = typeof Promise == "function" ? Promise : void 0, U0 = typeof requestAnimationFrame == "function" ? requestAnimationFrame : xd, Kb = typeof queueMicrotask == "function" ? queueMicrotask : typeof B0 < "u" ? function(t) {
    return B0.resolve(null).then(t).catch(Jb);
  } : xd;
  function Jb(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function fa(t) {
    return t === "head";
  }
  function R0(t, l) {
    var e = l, a = 0;
    do {
      var n = e.nextSibling;
      if (t.removeChild(e), n && n.nodeType === 8)
        if (e = n.data, e === "/$" || e === "/&") {
          if (a === 0) {
            t.removeChild(n), In(l);
            return;
          }
          a--;
        } else if (e === "$" || e === "$?" || e === "$~" || e === "$!" || e === "&")
          a++;
        else if (e === "html")
          Ro(
            t.ownerDocument.documentElement
          );
        else if (e === "head") {
          e = t.ownerDocument.head, Ro(e);
          for (var u = e.firstChild; u; ) {
            var i = u.nextSibling, c = u.nodeName;
            u[yi] || c === "SCRIPT" || c === "STYLE" || c === "LINK" && u.rel.toLowerCase() === "stylesheet" || e.removeChild(u), u = i;
          }
        } else
          e === "body" && Ro(t.ownerDocument.body);
      e = n;
    } while (e);
    In(l);
  }
  function H0(t, l) {
    var e = t;
    t = 0;
    do {
      var a = e.nextSibling;
      if (e.nodeType === 1 ? l ? (e._stashedDisplay = e.style.display, e.style.display = "none") : (e.style.display = e._stashedDisplay || "", e.getAttribute("style") === "" && e.removeAttribute("style")) : e.nodeType === 3 && (l ? (e._stashedText = e.nodeValue, e.nodeValue = "") : e.nodeValue = e._stashedText || ""), a && a.nodeType === 8)
        if (e = a.data, e === "/$") {
          if (t === 0) break;
          t--;
        } else
          e !== "$" && e !== "$?" && e !== "$~" && e !== "$!" || t++;
      e = a;
    } while (e);
  }
  function Dy(t, l, e) {
    if (l = CSS.escape(l) !== l ? "r-" + btoa(l).replace(/=/g, "") : l, t.style.viewTransitionName = l, e != null && (t.style.viewTransitionClass = e), e = getComputedStyle(t), e.display === "inline") {
      if (l = t.getClientRects(), l.length === 1) var a = 1;
      else
        for (var n = a = 0; n < l.length; n++) {
          var u = l[n];
          0 < u.width && 0 < u.height && a++;
        }
      a === 1 && (t = t.style, t.display = l.length === 1 ? "inline-block" : "block", t.marginTop = "-" + e.paddingTop, t.marginBottom = "-" + e.paddingBottom);
    }
  }
  function My(t, l) {
    t = t.style, l = l.style;
    var e = l != null ? l.hasOwnProperty("viewTransitionName") ? l.viewTransitionName : l.hasOwnProperty("view-transition-name") ? l["view-transition-name"] : null : null;
    t.viewTransitionName = e == null || typeof e == "boolean" ? "" : ("" + e).trim(), e = l != null ? l.hasOwnProperty("viewTransitionClass") ? l.viewTransitionClass : l.hasOwnProperty("view-transition-class") ? l["view-transition-class"] : null : null, t.viewTransitionClass = e == null || typeof e == "boolean" ? "" : ("" + e).trim(), t.display === "inline-block" && (l == null ? t.display = t.margin = "" : (e = l.display, t.display = e == null || typeof e == "boolean" ? "" : e, e = l.margin, e != null ? t.margin = e : (e = l.hasOwnProperty("marginTop") ? l.marginTop : l["margin-top"], t.marginTop = e == null || typeof e == "boolean" ? "" : e, l = l.hasOwnProperty("marginBottom") ? l.marginBottom : l["margin-bottom"], t.marginBottom = l == null || typeof l == "boolean" ? "" : l)));
  }
  function By(t, l, e) {
    return e = e.ownerDocument.defaultView, {
      rect: t,
      abs: l.position === "absolute" || l.position === "fixed",
      clip: l.clipPath !== "none" || l.overflow !== "visible" || l.filter !== "none" || l.mask !== "none" || l.mask !== "none" || l.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= e.innerHeight && t.left <= e.innerWidth
    };
  }
  function ks(t) {
    var l = t.getBoundingClientRect(), e = getComputedStyle(t);
    return By(l, e, t);
  }
  function $b(t) {
    var l = t.getBoundingClientRect();
    l = new DOMRect(
      l.x + 2e4,
      l.y + 2e4,
      l.width,
      l.height
    );
    var e = getComputedStyle(t);
    return By(l, e, t);
  }
  function Wb(t) {
    return t.documentElement.clientHeight;
  }
  function Fb(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function Ib(t, l, e, a, n, u, i, c, f) {
    var o = l.nodeType === 9 ? l : l.ownerDocument;
    try {
      var d = o.startViewTransition({
        update: function() {
          var r = o.defaultView, h = r.navigation && r.navigation.transition, p = o.fonts.status;
          a();
          var w = [];
          if (p === "loaded" && (Wb(o), o.fonts.status === "loading" && w.push(o.fonts.ready)), p = w.length, t !== null)
            for (var D = t.suspenseyImages, m = 0, s = 0; s < D.length; s++) {
              var v = D[s];
              if (!v.complete) {
                var g = v.getBoundingClientRect();
                if (0 < g.bottom && 0 < g.right && g.top < r.innerHeight && g.left < r.innerWidth) {
                  if (m += Qy(v), m > Ac) {
                    w.length = p;
                    break;
                  }
                  v = new Promise(
                    Fb.bind(v)
                  ), w.push(v);
                }
              }
            }
          if (0 < w.length)
            return r = Promise.race([
              Promise.all(w),
              new Promise(function(z) {
                return setTimeout(z, 500);
              })
            ]).then(n, n), (h ? Promise.allSettled([h.finished, r]) : r).then(u, u);
          if (n(), h)
            return h.finished.then(
              u,
              u
            );
          u();
        },
        types: e
      });
      o.__reactViewTransition = d;
      var y = [];
      return d.ready.then(
        function() {
          for (var r = o.documentElement.getAnimations({
            subtree: !0
          }), h = 0; h < r.length; h++) {
            var p = r[h], w = p.effect, D = w.pseudoElement;
            if (D != null && D.startsWith("::view-transition")) {
              y.push(p), p = w.getKeyframes();
              for (var m = D = void 0, s = !0, v = 0; v < p.length; v++) {
                var g = p[v], z = g.width;
                if (D === void 0) D = z;
                else if (D !== z) {
                  s = !1;
                  break;
                }
                if (z = g.height, m === void 0) m = z;
                else if (m !== z) {
                  s = !1;
                  break;
                }
                delete g.width, delete g.height, g.transform === "none" && delete g.transform;
              }
              s && D !== void 0 && m !== void 0 && (w.setKeyframes(p), s = getComputedStyle(
                w.target,
                w.pseudoElement
              ), s.width !== D || s.height !== m) && (s = p[0], s.width = D, s.height = m, s = p[p.length - 1], s.width = D, s.height = m, w.setKeyframes(p));
            }
          }
          i();
        },
        function(r) {
          o.__reactViewTransition === d && (o.__reactViewTransition = null);
          try {
            typeof r == "object" && r !== null && r.name === "InvalidStateError" && (r.message === "View transition was skipped because document visibility state is hidden." || r.message === "Skipping view transition because document visibility state has become hidden." || r.message === "Skipping view transition because viewport size changed." || r.message === "Transition was aborted because of invalid state") && (r = null), r !== null && f(r);
          } finally {
            a(), n(), i();
          }
        }
      ), d.finished.finally(function() {
        for (var r = 0; r < y.length; r++)
          y[r].cancel();
        o.__reactViewTransition === d && (o.__reactViewTransition = null), c();
      }), d;
    } catch {
      return a(), n(), i(), null;
    }
  }
  function Ba(t, l) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + l + ")";
  }
  Ba.prototype.animate = function(t, l) {
    return l = typeof l == "number" ? { duration: l } : at({}, l), l.pseudoElement = this._selector, this._scope.animate(t, l);
  };
  Ba.prototype.getAnimations = function() {
    for (var t = this._scope, l = this._selector, e = t.getAnimations({ subtree: !0 }), a = [], n = 0; n < e.length; n++) {
      var u = e[n].effect;
      u !== null && u.target === t && u.pseudoElement === l && a.push(e[n]);
    }
    return a;
  };
  Ba.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function Uy(t) {
    return {
      name: t,
      group: new Ba("group", t),
      imagePair: new Ba("image-pair", t),
      old: new Ba("old", t),
      new: new Ba("new", t)
    };
  }
  function gl(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  gl.prototype.addEventListener = function(t, l, e) {
    var a = null, n = null;
    if (!(e != null && typeof e != "boolean" && (a = e.signal || null, a !== null && a.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (Ry(u, t, l, e) === -1) {
        var i = this, c = l;
        e != null && typeof e != "boolean" && e.once === !0 && (c = function(f) {
          i.removeEventListener(
            t,
            l,
            e
          ), typeof l == "function" ? l.call(this, f) : l.handleEvent(f);
        }), a !== null && (n = i.removeEventListener.bind(
          i,
          t,
          l,
          e
        ), a.addEventListener("abort", n, { once: !0 }), n = a.removeEventListener.bind(a, "abort", n)), a = Jn(e), u.push({
          type: t,
          listener: l,
          optionsOrUseCapture: e,
          attachedListener: c,
          cleanup: n
        }), ul(
          this._fragmentFiber.child,
          !1,
          Pb,
          t,
          c,
          a
        );
      }
      this._eventListeners = u;
    }
  };
  function Pb(t, l, e, a) {
    return Ot(t).addEventListener(
      l,
      e,
      a
    ), !1;
  }
  gl.prototype.removeEventListener = function(t, l, e) {
    var a = this._eventListeners;
    if (a !== null && (l = Ry(
      a,
      t,
      l,
      e
    ), l !== -1)) {
      var n = a[l];
      e = n.attachedListener;
      var u = n.cleanup;
      n = Jn(n.optionsOrUseCapture), ul(
        this._fragmentFiber.child,
        !1,
        tS,
        t,
        e,
        n
      ), a.splice(l, 1), u !== null && u();
    }
  };
  function tS(t, l, e, a) {
    return Ot(t).removeEventListener(
      l,
      e,
      a
    ), !1;
  }
  function Jn(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function q0(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function Ry(t, l, e, a) {
    if (t.length === 0) return -1;
    a = q0(a);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === l && u.listener === e && q0(u.optionsOrUseCapture) === a)
        return n;
    }
    return -1;
  }
  gl.prototype.dispatchEvent = function(t) {
    var l = Za(
      this._fragmentFiber
    );
    if (l === null) return !0;
    l = Ot(l);
    var e = this._eventListeners;
    if (e !== null && 0 < e.length || !t.bubbles) {
      var a = l.nodeType === 9 ? l.createComment("") : document.createTextNode("");
      if (e)
        for (var n = 0; n < e.length; n++) {
          var u = e[n];
          a.addEventListener(
            u.type,
            u.attachedListener,
            Jn(u.optionsOrUseCapture)
          );
        }
      if (l.appendChild(a), t = a.dispatchEvent(t), e)
        for (n = 0; n < e.length; n++)
          u = e[n], a.removeEventListener(
            u.type,
            u.attachedListener,
            Jn(u.optionsOrUseCapture)
          );
      return l.removeChild(a), t;
    }
    return l.dispatchEvent(t);
  };
  gl.prototype.focus = function(t) {
    ul(
      this._fragmentFiber.child,
      !0,
      Hy,
      t,
      void 0,
      void 0
    );
  };
  function Hy(t, l) {
    return t.tag === 6 ? !1 : (t = Ot(t), rS(t, l));
  }
  gl.prototype.focusLast = function(t) {
    var l = [];
    ul(
      this._fragmentFiber.child,
      !0,
      Yd,
      l,
      void 0,
      void 0
    );
    for (var e = l.length - 1; 0 <= e && !Hy(l[e], t); e--) ;
  };
  function Yd(t, l) {
    return l.push(t), !1;
  }
  gl.prototype.blur = function() {
    var t = Za(
      this._fragmentFiber
    );
    t !== null && (t = Ot(t), t = ci(t).activeElement, t !== null && ul(
      this._fragmentFiber.child,
      !1,
      lS,
      t,
      void 0,
      void 0
    ));
  };
  function lS(t, l) {
    return t.tag === 6 ? !1 : (t = Ot(t), t === l || t.contains(l) ? (l.blur(), !0) : !1);
  }
  gl.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), ul(
      this._fragmentFiber.child,
      !1,
      eS,
      t,
      void 0,
      void 0
    );
  };
  function eS(t, l) {
    return t.tag === 6 || (t = Ot(t), l.observe(t)), !1;
  }
  gl.prototype.unobserveUsing = function(t) {
    var l = this._observers;
    if (l !== null && l.has(t)) {
      l.delete(t), ul(
        this._fragmentFiber.child,
        !1,
        aS,
        t,
        void 0,
        void 0
      );
      for (var e = l = 0; e < Ul.length; e++) {
        var a = Ul[e];
        a.fragmentInstance === this && a.observer === t ? t.unobserve(a.instance) : Ul[l++] = a;
      }
      Ul.length = l;
    }
  };
  function aS(t, l) {
    return t.tag === 6 || (t = Ot(t), l.unobserve(t)), !1;
  }
  var Ul = [], Uo = !1;
  function nS(t, l, e) {
    Ul.push({
      fragmentInstance: t,
      observer: l,
      instance: e
    }), Uo || (Uo = !0, mS(function() {
      Uo = !1;
      var a = Ul;
      Ul = [];
      for (var n = 0; n < a.length; n++) {
        var u = a[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  gl.prototype.getClientRects = function() {
    var t = [];
    return ul(
      this._fragmentFiber.child,
      !1,
      uS,
      t,
      void 0,
      void 0
    ), t;
  };
  function uS(t, l) {
    if (t.tag === 6) {
      t = t.stateNode;
      var e = t.ownerDocument.createRange();
      e.selectNodeContents(t), l.push.apply(l, e.getClientRects());
    } else
      t = Ot(t), l.push.apply(l, t.getClientRects());
    return !1;
  }
  gl.prototype.getRootNode = function(t) {
    var l = Za(
      this._fragmentFiber
    );
    return l === null ? this : Ot(l).getRootNode(t);
  };
  gl.prototype.compareDocumentPosition = function(t) {
    var l = Za(
      this._fragmentFiber
    );
    if (l === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var e = [];
    ul(
      this._fragmentFiber.child,
      !1,
      Yd,
      e,
      void 0,
      void 0
    );
    var a = Ot(l);
    if (e.length === 0) {
      if (e = a, vm(this._fragmentFiber)) {
        t: {
          for (l = this._fragmentFiber.return; l !== null; ) {
            if (l.tag === 4) {
              l = l.stateNode.containerInfo;
              break t;
            }
            if (l.tag === 3 || l.tag === 5 || l.tag === 27)
              break;
            l = l.return;
          }
          l = null;
        }
        l != null && (e = l);
      }
      l = this._fragmentFiber;
      var n = a = e.compareDocumentPosition(t);
      return e === t ? n = Node.DOCUMENT_POSITION_CONTAINS : a & Node.DOCUMENT_POSITION_CONTAINED_BY && (e = ah(l)[1], e === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = Ot(e).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    l = Ot(e[0]), n = Ot(e[e.length - 1]);
    var u = vm(this._fragmentFiber) ? l.parentElement : a;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    a = u.compareDocumentPosition(l) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = l.compareDocumentPosition(t), c = n.compareDocumentPosition(t), f = i & Node.DOCUMENT_POSITION_CONTAINED_BY || c & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return c = a && u && i & Node.DOCUMENT_POSITION_FOLLOWING && c & Node.DOCUMENT_POSITION_PRECEDING, l = a && l === t || u && n === t || f || c ? Node.DOCUMENT_POSITION_CONTAINED_BY : !a && l === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, l & Node.DOCUMENT_POSITION_DISCONNECTED || l & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || iS(
      l,
      this._fragmentFiber,
      e[0],
      e[e.length - 1],
      t
    ) ? l : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function iS(t, l, e, a, n) {
    var u = Ma(n);
    if (t & Node.DOCUMENT_POSITION_CONTAINED_BY) {
      if (e = !!u)
        t: {
          for (; u !== null; ) {
            if (u.tag === 7 && (u === l || u.alternate === l)) {
              e = !0;
              break t;
            }
            u = u.return;
          }
          e = !1;
        }
      return e;
    }
    if (t & Node.DOCUMENT_POSITION_CONTAINS) {
      if (u === null)
        return u = n.ownerDocument, n === u || n === u.documentElement || n === u.body;
      t: {
        for (u = l, l = Za(l); u !== null; ) {
          if (!(u.tag !== 5 && u.tag !== 3 && u.tag !== 27 || u !== l && u.alternate !== l)) {
            u = !0;
            break t;
          }
          u = u.return;
        }
        u = !1;
      }
      return u;
    }
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((l = !!u) && !(l = u === e) && (l = qo(
      e,
      u,
      ym
    ), l === null ? l = !1 : (ul(
      l,
      !0,
      qp,
      u,
      e
    ), u = pn, pn = null, l = u !== null)), l) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((l = !!u) && !(l = u === a) && (l = qo(
      a,
      u,
      ym
    ), l === null ? l = !1 : (ul(
      l,
      !0,
      xp,
      u,
      a
    ), u = pn, Ho = pn = null, l = u !== null)), l) : !1;
  }
  function x0(t, l) {
    var e = t.ownerDocument.createRange();
    e.selectNodeContents(t), t = e.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      l ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  gl.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(S(566));
    var l = [];
    ul(
      this._fragmentFiber.child,
      !1,
      Yd,
      l,
      void 0,
      void 0
    );
    var e = t !== !1;
    if (l.length === 0) {
      var a = ah(
        this._fragmentFiber
      );
      if (a = e ? a[1] || a[0] || Za(this._fragmentFiber) : a[0] || a[1], a === null) return;
      if (a.tag === 6) {
        t = Ot(a), x0(t, e);
        return;
      }
      if (a = Ot(a), a.nodeType !== 9) {
        if (a.nodeType === 11) {
          e = "host" in a ? a.host : null, e !== null && e.scrollIntoView(t);
          return;
        }
        a.scrollIntoView(t);
      }
    }
    for (a = e ? l.length - 1 : 0; a !== (e ? -1 : l.length); ) {
      var n = l[a];
      n.tag === 6 ? (n = Ot(n), x0(n, e)) : Ot(n).scrollIntoView(t), a += e ? -1 : 1;
    }
  };
  function cS(t, l) {
    return t = Ot(t), qy(t, l), !1;
  }
  function qy(t, l) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(l);
  }
  function xy(t, l) {
    var e = l._eventListeners;
    if (e !== null)
      for (var a = 0; a < e.length; a++) {
        var n = e[a];
        t.addEventListener(
          n.type,
          n.attachedListener,
          Jn(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (e = l._observers, e !== null && e.forEach(function(u) {
      for (var i = 0, c = 0; c < Ul.length; c++) {
        var f = Ul[c];
        (f.fragmentInstance !== l || f.observer !== u || f.instance !== t) && (Ul[i++] = f);
      }
      Ul.length = i, u.observe(t);
    }), qy(t, l));
  }
  function fS(t, l) {
    var e = l._eventListeners;
    if (e !== null)
      for (var a = 0; a < e.length; a++) {
        var n = e[a];
        t.removeEventListener(
          n.type,
          n.attachedListener,
          Jn(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (e = l._observers, e !== null && e.forEach(function(u) {
      typeof u.rootMargin == "string" ? nS(
        l,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(l));
  }
  function Ls(t) {
    var l = t.firstChild;
    for (l && l.nodeType === 10 && (l = l.nextSibling); l; ) {
      var e = l;
      switch (l = l.nextSibling, e.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          Ls(e), ff(e);
          continue;
        case "SCRIPT":
        case "STYLE":
          continue;
        case "LINK":
          if (e.rel.toLowerCase() === "stylesheet") continue;
      }
      t.removeChild(e);
    }
  }
  function oS(t, l, e, a) {
    for (; t.nodeType === 1; ) {
      var n = e;
      if (t.nodeName.toLowerCase() !== l.toLowerCase()) {
        if (!a && (t.nodeName !== "INPUT" || t.type !== "hidden"))
          break;
      } else if (a) {
        if (!t[yi])
          switch (l) {
            case "meta":
              if (!t.hasAttribute("itemprop")) break;
              return t;
            case "link":
              if (u = t.getAttribute("rel"), u === "stylesheet" && t.hasAttribute("data-precedence"))
                break;
              if (u !== n.rel || t.getAttribute("href") !== (n.href == null || n.href === "" ? null : n.href) || t.getAttribute("crossorigin") !== (n.crossOrigin == null ? null : n.crossOrigin) || t.getAttribute("title") !== (n.title == null ? null : n.title))
                break;
              return t;
            case "style":
              if (t.hasAttribute("data-precedence")) break;
              return t;
            case "script":
              if (u = t.getAttribute("src"), (u !== (n.src == null ? null : n.src) || t.getAttribute("type") !== (n.type == null ? null : n.type) || t.getAttribute("crossorigin") !== (n.crossOrigin == null ? null : n.crossOrigin)) && u && t.hasAttribute("async") && !t.hasAttribute("itemprop"))
                break;
              return t;
            default:
              return t;
          }
      } else if (l === "input" && t.type === "hidden") {
        var u = n.name == null ? null : "" + n.name;
        if (n.type === "hidden" && t.getAttribute("name") === u)
          return t;
      } else return t;
      if (t = _l(t.nextSibling), t === null) break;
    }
    return null;
  }
  function sS(t, l, e) {
    if (l === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = _l(t.nextSibling), t === null)) return null;
    return t;
  }
  function Yy(t, l) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !l || (t = _l(t.nextSibling), t === null)) return null;
    return t;
  }
  function Gs(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function kd(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function dS(t, l) {
    var e = t.ownerDocument;
    if (t.data === "$~") t._reactRetry = l;
    else if (t.data !== "$?" || e.readyState !== "loading")
      l();
    else {
      var a = function() {
        l(), e.removeEventListener("DOMContentLoaded", a);
      };
      e.addEventListener("DOMContentLoaded", a), t._reactRetry = a;
    }
  }
  function _l(t) {
    for (; t != null; t = t.nextSibling) {
      var l = t.nodeType;
      if (l === 1 || l === 3) break;
      if (l === 8) {
        if (l = t.data, l === "$" || l === "$!" || l === "$?" || l === "$~" || l === "&" || l === "F!" || l === "F")
          break;
        if (l === "/$" || l === "/&") return null;
      }
    }
    return t;
  }
  var js = null;
  function Y0(t) {
    t = t.nextSibling;
    for (var l = 0; t; ) {
      if (t.nodeType === 8) {
        var e = t.data;
        if (e === "/$" || e === "/&") {
          if (l === 0)
            return _l(t.nextSibling);
          l--;
        } else
          e !== "$" && e !== "$!" && e !== "$?" && e !== "$~" && e !== "&" || l++;
      }
      t = t.nextSibling;
    }
    return null;
  }
  function k0(t) {
    t = t.previousSibling;
    for (var l = 0; t; ) {
      if (t.nodeType === 8) {
        var e = t.data;
        if (e === "$" || e === "$!" || e === "$?" || e === "$~" || e === "&") {
          if (l === 0) return t;
          l--;
        } else e !== "/$" && e !== "/&" || l++;
      }
      t = t.previousSibling;
    }
    return null;
  }
  function rS(t, l) {
    function e() {
      a = !0;
    }
    if (t.ownerDocument.activeElement === t) return !0;
    var a = !1;
    try {
      t.ownerDocument.addEventListener("focus", e, !0), (t.focus || HTMLElement.prototype.focus).call(t, l);
    } finally {
      t.ownerDocument.removeEventListener("focus", e, !0);
    }
    return a;
  }
  function mS(t) {
    U0(function() {
      U0(function(l) {
        return t(l);
      });
    });
  }
  function ky(t, l, e) {
    switch (l = ci(e), t) {
      case "html":
        if (t = l.documentElement, !t) throw Error(S(452));
        return t;
      case "head":
        if (t = l.head, !t) throw Error(S(453));
        return t;
      case "body":
        if (t = l.body, !t) throw Error(S(454));
        return t;
      default:
        throw Error(S(451));
    }
  }
  function Ly(t, l, e) {
    for (var a in e) {
      var n = e[a];
      e.hasOwnProperty(a) && n != null && P(t, l, a, null, jb, n);
    }
    e.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === $l && (t.onclick = null), ff(t);
  }
  function Ro(t) {
    for (var l = t.attributes; l.length; )
      t.removeAttributeNode(l[0]);
    ff(t);
  }
  var Al = /* @__PURE__ */ new Map(), L0 = /* @__PURE__ */ new Set();
  function fi(t) {
    if (typeof t.getRootNode == "function") {
      var l = t.getRootNode();
      if (l.nodeType === 9 || l.nodeType === 11) return l;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var we = W.d;
  W.d = {
    f: hS,
    r: vS,
    D: yS,
    C: gS,
    L: pS,
    m: bS,
    X: TS,
    S: SS,
    M: NS
  };
  function hS() {
    var t = we.f(), l = Nf();
    return t || l;
  }
  function vS(t) {
    var l = tu(t);
    l !== null && l.tag === 5 && l.type === "form" ? zv(l) : we.r(t);
  }
  var nu = typeof document > "u" ? null : document;
  function Gy(t, l, e) {
    var a = nu;
    if (a && typeof l == "string" && l) {
      var n = zl(l);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof e == "string" && (n += '[crossorigin="' + e + '"]'), L0.has(n) || (L0.add(n), t = { rel: t, crossOrigin: e, href: l }, a.querySelector(n) === null && (l = a.createElement("link"), kt(l, "link", t), Mt(l), a.head.appendChild(l)));
    }
  }
  function yS(t) {
    we.D(t), Gy("dns-prefetch", t, null);
  }
  function gS(t, l) {
    we.C(t, l), Gy("preconnect", t, l);
  }
  function pS(t, l, e) {
    we.L(t, l, e);
    var a = nu;
    if (a && t && l) {
      var n = 'link[rel="preload"][as="' + zl(l) + '"]';
      l === "image" && e && e.imageSrcSet ? (n += '[imagesrcset="' + zl(
        e.imageSrcSet
      ) + '"]', typeof e.imageSizes == "string" && (n += '[imagesizes="' + zl(
        e.imageSizes
      ) + '"]')) : n += '[href="' + zl(t) + '"]';
      var u = n;
      switch (l) {
        case "style":
          u = $n(t);
          break;
        case "script":
          u = uu(t);
      }
      if (!(Al.has(u) || (t = at(
        {
          rel: "preload",
          href: l === "image" && e && e.imageSrcSet ? void 0 : t,
          as: l
        },
        e
      ), Al.set(u, t), a.querySelector(n) !== null || l === "style" && a.querySelector(Ni(u)) || l === "script" && a.querySelector(Ei(u))))) {
        var i = a.createElement("link");
        kt(i, "link", t), l === "style" && (i[Hc] = !0, i.onload = i.onerror = function() {
          yh(i);
        }), Mt(i), a.head.appendChild(i);
      }
    }
  }
  function bS(t, l) {
    we.m(t, l);
    var e = nu;
    if (e && t) {
      var a = l && typeof l.as == "string" ? l.as : "script", n = 'link[rel="modulepreload"][as="' + zl(a) + '"][href="' + zl(t) + '"]', u = n;
      switch (a) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = uu(t);
      }
      if (!Al.has(u) && (t = at({ rel: "modulepreload", href: t }, l), Al.set(u, t), e.querySelector(n) === null)) {
        switch (a) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (e.querySelector(Ei(u)))
              return;
        }
        a = e.createElement("link"), kt(a, "link", t), Mt(a), e.head.appendChild(a);
      }
    }
  }
  function SS(t, l, e) {
    we.S(t, l, e);
    var a = nu;
    if (a && t) {
      var n = Dn(a).hoistableStyles, u = $n(t);
      l = l || "default";
      var i = n.get(u);
      if (!i) {
        var c = { loading: 0, preload: null };
        if (i = a.querySelector(
          Ni(u)
        ))
          c.loading = 5;
        else {
          t = at(
            { rel: "stylesheet", href: t, "data-precedence": l },
            e
          ), (e = Al.get(u)) && Ld(t, e);
          var f = i = a.createElement("link");
          Mt(f), kt(f, "link", t), f._p = new Promise(function(o, d) {
            f.onload = o, f.onerror = d;
          }), f.addEventListener("load", function() {
            c.loading |= 1;
          }), f.addEventListener("error", function() {
            c.loading |= 2;
          }), c.loading |= 4, Oc(i, l, a);
        }
        i = {
          type: "stylesheet",
          instance: i,
          count: 1,
          state: c
        }, n.set(u, i);
      }
    }
  }
  function TS(t, l) {
    we.X(t, l);
    var e = nu;
    if (e && t) {
      var a = Dn(e).hoistableScripts, n = uu(t), u = a.get(n);
      u || (u = e.querySelector(Ei(n)), u || (t = at({ src: t, async: !0 }, l), (l = Al.get(n)) && Gd(t, l), u = e.createElement("script"), Mt(u), kt(u, "link", t), e.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function NS(t, l) {
    we.M(t, l);
    var e = nu;
    if (e && t) {
      var a = Dn(e).hoistableScripts, n = uu(t), u = a.get(n);
      u || (u = e.querySelector(Ei(n)), u || (t = at({ src: t, async: !0, type: "module" }, l), (l = Al.get(n)) && Gd(t, l), u = e.createElement("script"), Mt(u), kt(u, "link", t), e.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function G0(t, l, e, a) {
    var n = (n = Ze.current) ? fi(n) : null;
    if (!n) throw Error(S(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof e.precedence == "string" && typeof e.href == "string" ? (e = $n(e.href), l = Dn(
          n
        ).hoistableStyles, a = l.get(e), a || (a = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, l.set(e, a)), a) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (e.rel === "stylesheet" && typeof e.href == "string" && typeof e.precedence == "string") {
          t = $n(e.href);
          var u = Dn(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            Ni(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = Al.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: e.href,
            crossOrigin: e.crossOrigin,
            integrity: e.integrity,
            media: e.media,
            hrefLang: e.hrefLang,
            referrerPolicy: e.referrerPolicy
          }, Al.set(t, u)), ES(
            n,
            t,
            u,
            i.state
          ))), l && a === null)
            throw Error(S(528, ""));
          return i;
        }
        if (l && a !== null)
          throw Error(S(529, ""));
        return null;
      case "script":
        return l = e.async, e = e.src, typeof e == "string" && l && typeof l != "function" && typeof l != "symbol" ? (e = uu(e), l = Dn(
          n
        ).hoistableScripts, a = l.get(e), a || (a = {
          type: "script",
          instance: null,
          count: 0,
          state: null
        }, l.set(e, a)), a) : { type: "void", instance: null, count: 0, state: null };
      default:
        throw Error(S(444, t));
    }
  }
  function $n(t) {
    return 'href="' + zl(t) + '"';
  }
  function Ni(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function jy(t) {
    return at({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function ES(t, l, e, a) {
    if (l = t.querySelector(
      'link[rel="preload"][as="style"][' + l + "]"
    )) {
      if (l[Hc] !== !0) {
        a.loading = 1;
        return;
      }
    } else
      l = t.createElement("link"), l[Hc] = !0, l.onload = l.onerror = yh.bind(null, l), kt(l, "link", e), Mt(l), t.head.appendChild(l);
    a.preload = l, l.addEventListener("load", function() {
      return a.loading |= 1;
    }), l.addEventListener("error", function() {
      return a.loading |= 2;
    });
  }
  function uu(t) {
    return '[src="' + zl(t) + '"]';
  }
  function Ei(t) {
    return "script[async]" + t;
  }
  function j0(t, l, e) {
    if (l.count++, l.instance === null)
      switch (l.type) {
        case "style":
          var a = t.querySelector(
            'style[data-href~="' + zl(e.href) + '"]'
          );
          if (a)
            return l.instance = a, Mt(a), a;
          var n = at({}, e, {
            "data-href": e.href,
            "data-precedence": e.precedence,
            href: null,
            precedence: null
          });
          return a = (t.ownerDocument || t).createElement(
            "style"
          ), Mt(a), kt(a, "style", n), Oc(a, e.precedence, t), l.instance = a;
        case "stylesheet":
          n = $n(e.href);
          var u = t.querySelector(
            Ni(n)
          );
          if (u)
            return l.state.loading |= 4, l.instance = u, Mt(u), u;
          a = jy(e), (n = Al.get(n)) && Ld(a, n), u = (t.ownerDocument || t).createElement("link"), Mt(u);
          var i = u;
          return i._p = new Promise(function(c, f) {
            i.onload = c, i.onerror = f;
          }), kt(u, "link", a), l.state.loading |= 4, Oc(u, e.precedence, t), l.instance = u;
        case "script":
          return u = uu(e.src), (n = t.querySelector(
            Ei(u)
          )) ? (l.instance = n, Mt(n), n) : (a = e, (n = Al.get(u)) && (a = at({}, e), Gd(a, n)), t = t.ownerDocument || t, n = t.createElement("script"), Mt(n), kt(n, "link", a), t.head.appendChild(n), l.instance = n);
        case "void":
          return null;
        default:
          throw Error(S(443, l.type));
      }
    else
      l.type === "stylesheet" && (l.state.loading & 4) === 0 && (a = l.instance, l.state.loading |= 4, Oc(a, e.precedence, t));
    return l.instance;
  }
  function Oc(t, l, e) {
    for (var a = e.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = a.length ? a[a.length - 1] : null, u = n, i = 0; i < a.length; i++) {
      var c = a[i];
      if (c.dataset.precedence === l) u = c;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (l = e.nodeType === 9 ? e.head : e, l.insertBefore(t, l.firstChild));
  }
  function Ld(t, l) {
    t.crossOrigin == null && (t.crossOrigin = l.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = l.referrerPolicy), t.title == null && (t.title = l.title);
  }
  function Gd(t, l) {
    t.crossOrigin == null && (t.crossOrigin = l.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = l.referrerPolicy), t.integrity == null && (t.integrity = l.integrity);
  }
  var _c = null;
  function X0(t, l, e) {
    if (_c === null) {
      var a = /* @__PURE__ */ new Map(), n = _c = /* @__PURE__ */ new Map();
      n.set(e, a);
    } else
      n = _c, a = n.get(e), a || (a = /* @__PURE__ */ new Map(), n.set(e, a));
    if (a.has(t)) return a;
    for (a.set(t, null), e = e.getElementsByTagName(t), n = 0; n < e.length; n++) {
      var u = e[n];
      if (!(u[yi] || u[Ht] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(l) || "";
        i = t + i;
        var c = a.get(i);
        c ? c.push(u) : a.set(i, [u]);
      }
    }
    return a;
  }
  function Xs(t, l, e) {
    t = t.ownerDocument || t, t.head.insertBefore(
      e,
      l === "title" ? t.querySelector("head > title") : null
    );
  }
  function zS(t, l, e) {
    if (e === 1 || l.itemProp != null) return !1;
    switch (t) {
      case "meta":
      case "title":
        return !0;
      case "style":
        if (typeof l.precedence != "string" || typeof l.href != "string" || l.href === "")
          break;
        return !0;
      case "link":
        if (typeof l.rel != "string" || typeof l.href != "string" || l.href === "" || l.onLoad || l.onError)
          break;
        return l.rel === "stylesheet" ? (t = l.disabled, typeof l.precedence == "string" && t == null) : !0;
      case "script":
        if (l.async && typeof l.async != "function" && typeof l.async != "symbol" && !l.onLoad && !l.onError && l.src && typeof l.src == "string")
          return !0;
    }
    return !1;
  }
  function Q0(t, l) {
    return t === "img" && l.src != null && l.src !== "" && l.onLoad == null && l.loading !== "lazy";
  }
  function Xy(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function Qy(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function V0(t, l) {
    typeof l.decode == "function" && (t.imgCount++, l.complete || (t.imgBytes += Qy(l), t.suspenseyImages.push(l)), t = _S.bind(t), l.decode().then(t, t));
  }
  function wS(t, l, e, a) {
    if (e.type === "stylesheet" && (typeof a.media != "string" || matchMedia(a.media).matches !== !1) && (e.state.loading & 4) === 0) {
      if (e.instance === null) {
        var n = $n(a.href), u = l.querySelector(
          Ni(n)
        );
        if (u) {
          l = u._p, l !== null && typeof l == "object" && typeof l.then == "function" && (t.count++, t = oi.bind(t), l.then(t, t)), e.state.loading |= 4, e.instance = u, Mt(u);
          return;
        }
        u = l.ownerDocument || l, a = jy(a), (n = Al.get(n)) && Ld(a, n), u = u.createElement("link"), Mt(u);
        var i = u;
        i._p = new Promise(function(c, f) {
          i.onload = c, i.onerror = f;
        }), kt(u, "link", a), e.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(e, l), (l = e.state.preload) && (e.state.loading & 3) === 0 && (t.count++, e = oi.bind(t), l.addEventListener("load", e), l.addEventListener("error", e));
    }
  }
  var Ac = 0;
  function OS(t, l) {
    return t.stylesheets && t.count === 0 && Cc(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(e) {
      var a = setTimeout(function() {
        if (t.stylesheets && Cc(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + l);
      0 < t.imgBytes && Ac === 0 && (Ac = 62500 * Qb());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && Cc(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > Ac ? 50 : 800) + l
      );
      return t.unsuspend = e, function() {
        t.unsuspend = null, clearTimeout(a), clearTimeout(n);
      };
    } : null;
  }
  function Vy(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) Cc(t, t.stylesheets);
      else if (t.unsuspend) {
        var l = t.unsuspend;
        t.unsuspend = null, l();
      }
    }
  }
  function oi() {
    this.count--, Vy(this);
  }
  function _S() {
    this.imgCount--, Vy(this);
  }
  var nf = null;
  function Cc(t, l) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, nf = /* @__PURE__ */ new Map(), l.forEach(AS, t), nf = null, oi.call(t));
  }
  function AS(t, l) {
    if (!(l.state.loading & 4)) {
      var e = nf.get(t);
      if (e) var a = e.get(null);
      else {
        e = /* @__PURE__ */ new Map(), nf.set(t, e);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (e.set(i.dataset.precedence, i), a = i);
        }
        a && e.set(null, a);
      }
      n = l.instance, i = n.getAttribute("data-precedence"), u = e.get(i) || a, u === a && e.set(null, n), e.set(i, n), this.count++, a = oi.bind(this), n.addEventListener("load", a), n.addEventListener("error", a), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), l.state.loading |= 4;
    }
  }
  var Wn = {
    $$typeof: Jl,
    Provider: null,
    Consumer: null,
    _currentValue: Ua,
    _currentValue2: Ua,
    _threadCount: 0
  };
  function CS(t, l, e, a, n, u, i, c, f) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = co(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = co(0), this.hiddenUpdates = co(null), this.identifierPrefix = a, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = f, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function Zy(t, l, e, a, n, u, i, c, f, o, d, y) {
    return t = new CS(
      t,
      l,
      e,
      i,
      f,
      o,
      d,
      y,
      c
    ), l = 1, u === !0 && (l |= 24), u = al(3, null, null, l), t.current = u, u.stateNode = t, l = cd(), l.refCount++, t.pooledCache = l, l.refCount++, u.memoizedState = {
      element: a,
      isDehydrated: e,
      cache: l
    }, sd(u), t;
  }
  function Ky(t) {
    return t ? (t = On, t) : On;
  }
  function Jy(t, l, e, a, n, u) {
    n = Ky(n), a.context === null ? a.context = n : a.pendingContext = n, a = Je(l), a.payload = { element: e }, u = u === void 0 ? null : u, u !== null && (a.callback = u), e = $e(t, a, l), e !== null && (nl(e, t, l), Gu(e, t, l));
  }
  function Z0(t, l) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var e = t.retryLane;
      t.retryLane = e !== 0 && e < l ? e : l;
    }
  }
  function jd(t, l) {
    Z0(t, l), (t = t.alternate) && Z0(t, l);
  }
  function $y(t) {
    if (t.tag === 13 || t.tag === 31) {
      var l = $a(t, 67108864);
      l !== null && nl(l, t, 67108864), jd(t, 67108864);
    }
  }
  function K0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var l = vl();
      l = $s(l);
      var e = $a(t, l);
      e !== null && nl(e, t, l), jd(t, l);
    }
  }
  var Fn = !0;
  function DS(t, l, e, a) {
    var n = H.T;
    H.T = null;
    var u = W.p;
    try {
      W.p = 2, Xd(t, l, e, a);
    } finally {
      W.p = u, H.T = n;
    }
  }
  function MS(t, l, e, a) {
    var n = H.T;
    H.T = null;
    var u = W.p;
    try {
      W.p = 8, Xd(t, l, e, a);
    } finally {
      W.p = u, H.T = n;
    }
  }
  function Xd(t, l, e, a) {
    if (Fn) {
      var n = Qs(a);
      if (n === null)
        Mo(
          t,
          l,
          a,
          uf,
          e
        ), J0(t, a);
      else if (US(
        n,
        t,
        l,
        e,
        a
      ))
        a.stopPropagation();
      else if (J0(t, a), l & 4 && -1 < BS.indexOf(t)) {
        for (; n !== null; ) {
          var u = tu(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = Aa(u.pendingLanes);
                  if (i !== 0) {
                    var c = u;
                    for (c.pendingLanes |= 2, c.entangledLanes |= 2; i; ) {
                      var f = 1 << 31 - hl(i);
                      c.entanglements[1] |= f, i &= ~f;
                    }
                    ee(u), ($ & 6) === 0 && (Pc = rl() + 500, Ti(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                c = $a(u, 2), c !== null && nl(c, u, 2), Nf(), jd(u, 2);
            }
          if (u = Qs(a), u === null && Mo(
            t,
            l,
            a,
            uf,
            e
          ), u === n) break;
          n = u;
        }
        n !== null && a.stopPropagation();
      } else
        Mo(
          t,
          l,
          a,
          null,
          e
        );
    }
  }
  function Qs(t) {
    return t = Is(t), Qd(t);
  }
  var uf = null;
  function Qd(t) {
    if (uf = null, t = Ma(t), t !== null) {
      var l = ri(t);
      if (l === null) t = null;
      else {
        var e = l.tag;
        if (e === 13) {
          if (t = th(l), t !== null) return t;
          t = null;
        } else if (e === 31) {
          if (t = lh(l), t !== null) return t;
          t = null;
        } else if (e === 3) {
          if (l.stateNode.current.memoizedState.isDehydrated)
            return l.tag === 3 ? l.stateNode.containerInfo : null;
          t = null;
        } else l !== t && (t = null);
      }
    }
    return uf = t, null;
  }
  function Wy(t) {
    switch (t) {
      case "beforetoggle":
      case "cancel":
      case "click":
      case "close":
      case "contextmenu":
      case "copy":
      case "cut":
      case "auxclick":
      case "dblclick":
      case "dragend":
      case "dragstart":
      case "drop":
      case "focusin":
      case "focusout":
      case "input":
      case "invalid":
      case "keydown":
      case "keypress":
      case "keyup":
      case "mousedown":
      case "mouseup":
      case "paste":
      case "pause":
      case "play":
      case "pointercancel":
      case "pointerdown":
      case "pointerup":
      case "ratechange":
      case "reset":
      case "seeked":
      case "submit":
      case "toggle":
      case "touchcancel":
      case "touchend":
      case "touchstart":
      case "volumechange":
      case "change":
      case "selectionchange":
      case "textInput":
      case "compositionstart":
      case "compositionend":
      case "compositionupdate":
      case "beforeblur":
      case "afterblur":
      case "beforeinput":
      case "blur":
      case "fullscreenchange":
      case "fullscreenerror":
      case "focus":
      case "hashchange":
      case "popstate":
      case "select":
      case "selectstart":
        return 2;
      case "drag":
      case "dragenter":
      case "dragexit":
      case "dragleave":
      case "dragover":
      case "mousemove":
      case "mouseout":
      case "mouseover":
      case "pointermove":
      case "pointerout":
      case "pointerover":
      case "resize":
      case "scroll":
      case "touchmove":
      case "wheel":
      case "mouseenter":
      case "mouseleave":
      case "pointerenter":
      case "pointerleave":
        return 8;
      case "message":
        switch (Zp()) {
          case ch:
            return 2;
          case fh:
            return 8;
          case Rc:
          case Kp:
            return 32;
          case oh:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var Vs = !1, Pe = null, ta = null, la = null, si = /* @__PURE__ */ new Map(), di = /* @__PURE__ */ new Map(), ke = [], BS = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function J0(t, l) {
    switch (t) {
      case "focusin":
      case "focusout":
        Pe = null;
        break;
      case "dragenter":
      case "dragleave":
        ta = null;
        break;
      case "mouseover":
      case "mouseout":
        la = null;
        break;
      case "pointerover":
      case "pointerout":
        si.delete(l.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        di.delete(l.pointerId);
    }
  }
  function Du(t, l, e, a, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: l,
      domEventName: e,
      eventSystemFlags: a,
      nativeEvent: u,
      targetContainers: [n]
    }, l !== null && (l = tu(l), l !== null && $y(l)), t) : (t.eventSystemFlags |= a, l = t.targetContainers, n !== null && l.indexOf(n) === -1 && l.push(n), t);
  }
  function US(t, l, e, a, n) {
    switch (l) {
      case "focusin":
        return Pe = Du(
          Pe,
          t,
          l,
          e,
          a,
          n
        ), !0;
      case "dragenter":
        return ta = Du(
          ta,
          t,
          l,
          e,
          a,
          n
        ), !0;
      case "mouseover":
        return la = Du(
          la,
          t,
          l,
          e,
          a,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return si.set(
          u,
          Du(
            si.get(u) || null,
            t,
            l,
            e,
            a,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, di.set(
          u,
          Du(
            di.get(u) || null,
            t,
            l,
            e,
            a,
            n
          )
        ), !0;
    }
    return !1;
  }
  function Fy(t) {
    var l = Ma(t.target);
    if (l !== null) {
      var e = ri(l);
      if (e !== null) {
        if (l = e.tag, l === 13) {
          if (l = th(e), l !== null) {
            t.blockedOn = l, Sm(t.priority, function() {
              K0(e);
            });
            return;
          }
        } else if (l === 31) {
          if (l = lh(e), l !== null) {
            t.blockedOn = l, Sm(t.priority, function() {
              K0(e);
            });
            return;
          }
        } else if (l === 3 && e.stateNode.current.memoizedState.isDehydrated) {
          t.blockedOn = e.tag === 3 ? e.stateNode.containerInfo : null;
          return;
        }
      }
    }
    t.blockedOn = null;
  }
  function Dc(t) {
    if (t.blockedOn !== null) return !1;
    for (var l = t.targetContainers; 0 < l.length; ) {
      var e = Qs(t.nativeEvent);
      if (e === null) {
        e = t.nativeEvent;
        var a = new e.constructor(
          e.type,
          e
        );
        Jo = a, e.target.dispatchEvent(a), Jo = null;
      } else
        return l = tu(e), l !== null && $y(l), t.blockedOn = e, !1;
      l.shift();
    }
    return !0;
  }
  function $0(t, l, e) {
    Dc(t) && e.delete(l);
  }
  function RS() {
    Vs = !1, Pe !== null && Dc(Pe) && (Pe = null), ta !== null && Dc(ta) && (ta = null), la !== null && Dc(la) && (la = null), si.forEach($0), di.forEach($0);
  }
  function sc(t, l) {
    t.blockedOn === l && (t.blockedOn = null, Vs || (Vs = !0, _t.unstable_scheduleCallback(
      _t.unstable_NormalPriority,
      RS
    )));
  }
  var dc = null;
  function W0(t) {
    dc !== t && (dc = t, _t.unstable_scheduleCallback(
      _t.unstable_NormalPriority,
      function() {
        dc === t && (dc = null);
        for (var l = 0; l < t.length; l += 3) {
          var e = t[l], a = t[l + 1], n = t[l + 2];
          if (typeof a != "function") {
            if (Qd(a || e) === null)
              continue;
            break;
          }
          var u = tu(e);
          u !== null && (t.splice(l, 3), l -= 3, ss(
            u,
            {
              pending: !0,
              data: n,
              method: e.method,
              action: a
            },
            a,
            n
          ));
        }
      }
    ));
  }
  function In(t) {
    function l(f) {
      return sc(f, t);
    }
    Pe !== null && sc(Pe, t), ta !== null && sc(ta, t), la !== null && sc(la, t), si.forEach(l), di.forEach(l);
    for (var e = 0; e < ke.length; e++) {
      var a = ke[e];
      a.blockedOn === t && (a.blockedOn = null);
    }
    for (; 0 < ke.length && (e = ke[0], e.blockedOn === null); )
      Fy(e), e.blockedOn === null && ke.shift();
    if (e = (t.ownerDocument || t).$$reactFormReplay, e != null)
      for (a = 0; a < e.length; a += 3) {
        var n = e[a], u = e[a + 1], i = n[il] || null;
        if (typeof u == "function")
          i || W0(e);
        else if (i) {
          var c = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[il] || null)
              c = i.formAction;
            else if (Qd(n) !== null) continue;
          } else c = i.action;
          typeof c == "function" ? e[a + 1] = c : (e.splice(a, 3), a -= 3), W0(e);
        }
      }
  }
  function Iy() {
    function t(u) {
      u.canIntercept && u.info === "react-transition" && u.intercept({
        handler: function() {
          return new Promise(function(i) {
            return n = i;
          });
        },
        focusReset: "manual",
        scroll: "manual"
      });
    }
    function l() {
      n !== null && (n(), n = null), a || setTimeout(e, 20);
    }
    function e() {
      if (!a && !navigation.transition) {
        var u = navigation.currentEntry;
        u && u.url != null && navigation.navigate(u.url, {
          state: u.getState(),
          info: "react-transition",
          history: "replace"
        });
      }
    }
    if (typeof navigation == "object") {
      var a = !1, n = null;
      return navigation.addEventListener("navigate", t), navigation.addEventListener("navigatesuccess", l), navigation.addEventListener("navigateerror", l), setTimeout(e, 100), function() {
        a = !0, navigation.removeEventListener("navigate", t), navigation.removeEventListener("navigatesuccess", l), navigation.removeEventListener("navigateerror", l), n !== null && (n(), n = null);
      };
    }
  }
  function Vd(t) {
    this._internalRoot = t;
  }
  wf.prototype.render = Vd.prototype.render = function(t) {
    var l = this._internalRoot;
    if (l === null) throw Error(S(409));
    var e = l.current, a = vl();
    Jy(e, a, t, l, null, null);
  };
  wf.prototype.unmount = Vd.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var l = t.containerInfo;
      Jy(t.current, 2, null, t, null, null), Nf(), l[Pn] = null;
    }
  };
  function wf(t) {
    this._internalRoot = t;
  }
  wf.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var l = vh();
      t = { blockedOn: null, target: t, priority: l };
      for (var e = 0; e < ke.length && l !== 0 && l < ke[e].priority; e++) ;
      ke.splice(e, 0, t), e === 0 && Fy(t);
    }
  };
  var F0 = I0.version;
  if (F0 !== "19.3.1")
    throw Error(
      S(
        527,
        F0,
        "19.3.1"
      )
    );
  W.findDOMNode = function(t) {
    var l = t._reactInternals;
    if (l === void 0)
      throw typeof t.render == "function" ? Error(S(188)) : (t = Object.keys(t).join(","), Error(S(268, t)));
    return t = Hp(l), t = t !== null ? eh(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var HS = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: H,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (Mu = __REACT_DEVTOOLS_GLOBAL_HOOK__, !Mu.isDisabled && Mu.supportsFiber))
    try {
      mi = Mu.inject(
        HS
      ), ml = Mu;
    } catch {
    }
  var Mu;
  Of.createRoot = function(t, l) {
    if (!P0(t)) throw Error(S(299));
    var e = !1, a = "", n = Bv, u = Uv, i = Rv;
    return l != null && (l.unstable_strictMode === !0 && (e = !0), l.identifierPrefix !== void 0 && (a = l.identifierPrefix), l.onUncaughtError !== void 0 && (n = l.onUncaughtError), l.onCaughtError !== void 0 && (u = l.onCaughtError), l.onRecoverableError !== void 0 && (i = l.onRecoverableError)), l = Zy(
      t,
      1,
      !1,
      null,
      null,
      e,
      a,
      null,
      n,
      u,
      i,
      Iy
    ), t[Pn] = l.current, qd(t), new Vd(l);
  };
  Of.hydrateRoot = function(t, l, e) {
    if (!P0(t)) throw Error(S(299));
    var a = !1, n = "", u = Bv, i = Uv, c = Rv, f = null;
    return e != null && (e.unstable_strictMode === !0 && (a = !0), e.identifierPrefix !== void 0 && (n = e.identifierPrefix), e.onUncaughtError !== void 0 && (u = e.onUncaughtError), e.onCaughtError !== void 0 && (i = e.onCaughtError), e.onRecoverableError !== void 0 && (c = e.onRecoverableError), e.formState !== void 0 && (f = e.formState)), l = Zy(
      t,
      1,
      !0,
      l,
      e ?? null,
      a,
      n,
      f,
      u,
      i,
      c,
      Iy
    ), l.context = Ky(null), e = l.current, a = vl(), a = $s(a), n = Je(a), n.callback = null, $e(e, n, a), e = a, l.current.lanes = e, vi(l, e), ee(l), t[Pn] = l.current, qd(t), new wf(l);
  };
  Of.version = "19.3.1";
});

// node_modules/react-dom/client.js
var eg = Gl((I2, lg) => {
  "use strict";
  function tg() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(tg);
      } catch (t) {
        console.error(t);
      }
  }
  tg(), lg.exports = Py();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var ng = Gl((_f) => {
  "use strict";
  var qS = /* @__PURE__ */ Symbol.for("react.transitional.element"), xS = /* @__PURE__ */ Symbol.for("react.fragment");
  function ag(t, l, e) {
    var a = null;
    if (e !== void 0 && (a = "" + e), l.key !== void 0 && (a = "" + l.key), "key" in l) {
      e = {};
      for (var n in l)
        n !== "key" && (e[n] = l[n]);
    } else e = l;
    return l = e.ref, {
      $$typeof: qS,
      type: t,
      key: a,
      ref: l !== void 0 ? l : null,
      props: e
    };
  }
  _f.Fragment = xS;
  _f.jsx = ag;
  _f.jsxs = ag;
});

// node_modules/react/jsx-runtime.js
var x = Gl((lT, ug) => {
  "use strict";
  ug.exports = ng();
});

// screens/index.jsx
var lp = A(Gi(), 1), ep = A(eg(), 1);

// screens/decided.jsx
import * as hr from "../../api.js";
import { draft as VS, drafts as ZS } from "../../kit.js";
import * as Ce from "../now-rules.js";

// design/react/kit/build.jsx
var Bf = A(Jt(), 1);

// design/react/kit/pane.jsx
var Fd = A(Jt(), 1);

// design/react/kit/names.js
var nt = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var ae = A(x(), 1);
function oa({ small: t, children: l }) {
  return /* @__PURE__ */ (0, ae.jsx)("svg", { className: nt("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: l });
}
var ig = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function sa({ state: t, label: l }) {
  return /* @__PURE__ */ (0, ae.jsx)("svg", { className: nt("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...l ? { role: "img", "aria-label": l } : { "aria-hidden": !0 }, children: ig[t] ? /* @__PURE__ */ (0, ae.jsx)("path", { d: ig[t] }) : /* @__PURE__ */ (0, ae.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var Fa = ({ label: t }) => /* @__PURE__ */ (0, ae.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function Ia() {
  return /* @__PURE__ */ (0, ae.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, ae.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var Oe = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, ae.jsx)("span", { className: "dot", role: "img", "aria-label": t }), Pa = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, ae.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var cg = A(Jt(), 1), Af = (0, cg.createContext)(null);

// design/react/kit/sizes.jsx
var Vt = A(Jt(), 1), Zd = A(Gi(), 1);
var ql = A(x(), 1), Cf = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, Df = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, YS = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, kS = 1100, _e = (0, Vt.createContext)(null), Kd = /* @__PURE__ */ new Map(), LS = (t) => {
  try {
    return Kd.get(t) || localStorage.getItem(`design-size:${t}`) || Df[t];
  } catch {
    return Kd.get(t) || Df[t];
  }
}, fg = (t, l) => {
  Kd.set(t, l);
  try {
    localStorage.setItem(`design-size:${t}`, l);
  } catch {
  }
};
function Jd(t, l) {
  let [e, a] = (0, Vt.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [n, u] = (0, Vt.useState)(null), [, i] = (0, Vt.useState)(0), c = (0, Vt.useRef)(0), f = (0, Vt.useRef)(null), o = () => {
    let N = l.current, q = N?.closest(".app");
    if (!q) return;
    let R = N.querySelector(".zone"), rt = R?.querySelector(":scope > .below");
    rt?.offsetHeight && (c.current = rt.offsetHeight);
    let Kt = { width: q.clientWidth, zone: R?.clientHeight || 0, below: c.current };
    a((Ll) => Ll.width === Kt.width && Ll.zone === Kt.zone && Ll.below === Kt.below ? Ll : Kt);
  };
  (0, Vt.useLayoutEffect)(o), (0, Vt.useLayoutEffect)(() => {
    let N = l.current?.closest(".app");
    if (!N) return;
    let q = 0, R = new ResizeObserver(() => {
      cancelAnimationFrame(q), q = requestAnimationFrame(() => d(o));
    });
    return R.observe(N), () => {
      cancelAnimationFrame(q), R.disconnect();
    };
  }, []), (0, Vt.useLayoutEffect)(() => () => {
    f.current && (f.current(), u(null));
  }, [t]);
  function d(N) {
    let q = l.current?.closest(".app");
    q && globalThis.redraw ? globalThis.redraw.around(q, () => (0, Zd.flushSync)(N)) : (0, Zd.flushSync)(N);
  }
  let y = e.width < 900, r = !!t && !y, h = t === "build", p = h ? ["contracted", "standard", "expanded"] : e.width >= kS ? ["narrow", "half", "full"] : ["narrow", "full"], w = (N) => p.includes(N) ? N : p[0], D = r ? n?.size || w(LS(t)) : null, m = (N) => {
    if (h) return N === "contracted" ? 45 : N === "standard" ? Math.max(264, Math.round(e.zone / 2)) : e.zone - e.below;
    let q = e.width - (l.current.querySelector(".side")?.offsetWidth || 0);
    return N === "narrow" ? e.width < 1200 ? 300 : 372 : N === "half" ? Math.round(q / 2) : q;
  }, s = (N) => l.current.matches(N) ? l.current : l.current.querySelector(N), v = () => s(h ? ".buildpart" : ".sized"), g = (N) => h ? { height: `${N.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(N).gridTemplateColumns }, z = (N) => {
    let q = v(), R = matchMedia("(prefers-reduced-motion: reduce)").matches, rt = q && !R && g(q);
    if (d(N), !rt) return;
    let Kt = getComputedStyle(q);
    q.animate([rt, g(q)], { duration: parseFloat(Kt.getPropertyValue("--t-regular")) || 0, easing: Kt.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, U = (N) => {
    !p.includes(N) || N === D || z(() => {
      fg(t, N), i((q) => q + 1);
    });
  };
  return {
    active: r,
    phone: y,
    build: h,
    size: D,
    ladder: p,
    drag: n,
    extent: m,
    set: U,
    start: (N) => {
      if (N.button || f.current) return;
      N.preventDefault(), N.currentTarget.focus({ preventScroll: !0 });
      let q = s(h ? ".zone" : ".sized").getBoundingClientRect(), R = { x: N.clientX, y: N.clientY }, rt = null, Kt = (wa) => {
        if (!rt && Math.abs(wa.clientX - R.x) + Math.abs(wa.clientY - R.y) < 3) return;
        let ap = h ? wa.clientY - q.top : q.right - wa.clientX, jf = Math.round(Math.min(Math.max(ap, m(p[0])), m(p.at(-1)))), np = p.reduce((Hr, qr) => Math.abs(m(qr) - jf) < Math.abs(m(Hr) - jf) ? qr : Hr);
        rt = { px: jf, size: np }, d(() => u(rt));
      }, Ll = () => {
        removeEventListener("pointermove", Kt), removeEventListener("pointerup", Yi), removeEventListener("pointercancel", za), removeEventListener("keydown", Rr, !0), f.current = null;
      }, Yi = () => {
        Ll(), rt && z(() => {
          fg(t, rt.size), u(null);
        });
      }, za = () => {
        Ll(), rt && z(() => u(null));
      }, Rr = (wa) => {
        wa.key === "Escape" && (wa.preventDefault(), za());
      };
      addEventListener("pointermove", Kt), addEventListener("pointerup", Yi), addEventListener("pointercancel", za), addEventListener("keydown", Rr, !0), f.current = Ll;
    },
    usual: () => U(p.includes(Df[t]) ? Df[t] : p[0]),
    step: (N) => U(p[p.indexOf(D) + N]),
    /* Where a build is low, a question takes one line in Standard. */
    short: h && D === "standard" && e.zone > 0 && e.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => U(p.at(-2)),
    talk: () => {
      D === p.at(-1) && (h || D === "full") && U(p.at(-2)), l.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function $d() {
  let { size: t, ladder: l, build: e, step: a } = (0, Vt.useContext)(_e), n = l.indexOf(t), u = (f, o) => {
    let d = l[n + f], y = d ? `${f > 0 ? "Expand" : "Contract"} to ${Cf[d]}` : `Already the ${f > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, ql.jsx)("button", { type: "button", className: "icon-btn", "data-f": f > 0 ? "bigger" : "smaller", "aria-disabled": !d, "aria-label": y, title: d ? y : void 0, onClick: () => a(f), children: /* @__PURE__ */ (0, ql.jsx)(oa, { children: /* @__PURE__ */ (0, ql.jsx)("path", { d: YS[o] }) }) });
  }, i = u(-1, e ? "up" : "right"), c = u(1, e ? "down" : "left");
  return /* @__PURE__ */ (0, ql.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    e ? i : c,
    /* @__PURE__ */ (0, ql.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: Cf[t] }),
    e ? c : i
  ] });
}
function Wd() {
  let { size: t, build: l, start: e, step: a, set: n, ladder: u, usual: i } = (0, Vt.useContext)(_e), c = (f) => {
    let o = l ? "ArrowDown" : "ArrowLeft", d = l ? "ArrowUp" : "ArrowRight";
    if (f.key === o) a(1);
    else if (f.key === d) a(-1);
    else if (f.key === "Home") n(u[0]);
    else if (f.key === "End") n(u.at(-1));
    else return;
    f.preventDefault();
  };
  return /* @__PURE__ */ (0, ql.jsx)(
    "div",
    {
      className: `grab ${l ? "y" : "x"}`,
      "data-f": "grab",
      role: "separator",
      tabIndex: 0,
      "aria-orientation": l ? "horizontal" : "vertical",
      "aria-label": `Size: ${Cf[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: e,
      onKeyDown: c,
      onDoubleClick: i
    }
  );
}
function Mf({ sizes: t }) {
  let { drag: l, ladder: e, extent: a, build: n, size: u } = t;
  return l ? /* @__PURE__ */ (0, ql.jsx)("div", { className: "stops", "aria-hidden": "true", children: e.map((i) => {
    let c = a(i), f = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${c}` : "Expanded \xB7 all but the box" : `${Cf[i]} \xB7 ${c}`;
    return /* @__PURE__ */ (0, ql.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: c } : { left: `calc(100% - ${c}px)` }, children: /* @__PURE__ */ (0, ql.jsx)("span", { children: f }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var Gt = A(x(), 1);
function ne({ label: t, title: l, aside: e, actions: a, onClose: n, foot: u, children: i, prose: c }) {
  let f = (0, Fd.useContext)(Af), o = (0, Fd.useContext)(_e);
  return /* @__PURE__ */ (0, Gt.jsxs)("aside", { className: "pane", "aria-label": t || l, children: [
    /* @__PURE__ */ (0, Gt.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, Gt.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, Gt.jsx)("h2", { className: "title", children: l }),
      e && o?.size !== "narrow" && /* @__PURE__ */ (0, Gt.jsx)("span", { className: "aside", children: e }),
      o && /* @__PURE__ */ (0, Gt.jsx)("span", { className: "spacer" }),
      a,
      n && (o ? /* @__PURE__ */ (0, Gt.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, Gt.jsx)(oa, { children: /* @__PURE__ */ (0, Gt.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, Gt.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      o && /* @__PURE__ */ (0, Gt.jsx)($d, {})
    ] }),
    f && /* @__PURE__ */ (0, Gt.jsx)("div", { className: "narrow-only", children: f }),
    /* @__PURE__ */ (0, Gt.jsx)("div", { className: c ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, Gt.jsx)("div", { className: "foot", children: u }),
    o && /* @__PURE__ */ (0, Gt.jsx)(Wd, {})
  ] });
}

// design/react/kit/build.jsx
var Id = A(x(), 1);

// design/react/kit/composer.jsx
var og = A(Jt(), 1);
var ue = A(x(), 1);
function Pd({ label: t = "Message", placeholder: l, value: e, onChange: a, onSend: n, disabled: u, to: i, tools: c, about: f, onDropAbout: o, className: d }) {
  let y = (0, og.useRef)(null), r = (p) => {
    p.preventDefault();
    let w = e.trim();
    w && !u && n(w);
  }, h = (p) => {
    p.key !== "Enter" || p.shiftKey || p.nativeEvent.isComposing || p.currentTarget.closest(".app")?.clientWidth < 900 || (p.preventDefault(), p.repeat || y.current.requestSubmit());
  };
  return /* @__PURE__ */ (0, ue.jsxs)("form", { ref: y, className: nt("composer", d), onSubmit: r, children: [
    f && /* @__PURE__ */ (0, ue.jsxs)("div", { className: "about-line", children: [
      /* @__PURE__ */ (0, ue.jsx)("span", { children: f }),
      o && /* @__PURE__ */ (0, ue.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: o, children: "\xD7" })
    ] }),
    /* @__PURE__ */ (0, ue.jsx)("textarea", { rows: 1, "aria-label": t, placeholder: l, value: e, onChange: (p) => a(p.target.value), onKeyDown: h }),
    /* @__PURE__ */ (0, ue.jsxs)("div", { className: "to", children: [
      /* @__PURE__ */ (0, ue.jsxs)("span", { children: [
        c,
        i
      ] }),
      /* @__PURE__ */ (0, ue.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, children: "\u2191" })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var lr = A(Jt(), 1);

// design/react/kit/button.jsx
var tr = A(x(), 1);
function C({ variant: t, type: l = "button", className: e, ...a }) {
  return /* @__PURE__ */ (0, tr.jsx)("button", { type: l, className: nt("btn", t, e), ...a });
}
function Ut({ muted: t, type: l = "button", className: e, ...a }) {
  return /* @__PURE__ */ (0, tr.jsx)("button", { type: l, className: nt("link", t && "muted", e), ...a });
}

// design/react/kit/cover.jsx
var sg = A(x(), 1);

// design/react/kit/field.jsx
var GS = A(Jt(), 1);
var tn = A(x(), 1);
function zi({ rows: t, onChange: l, className: e, ...a }) {
  return /* @__PURE__ */ (0, tn.jsx)(
    t ? "textarea" : "input",
    {
      className: nt("field", e),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...a,
      onChange: l && ((u) => l(u.target.value, u))
    }
  );
}
function da({ radio: t, answer: l, hint: e, onChange: a, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, tn.jsxs)("label", { className: nt("tick", l && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, tn.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: a && ((c) => a(c.target.checked, c)) }),
    (u || e) && /* @__PURE__ */ (0, tn.jsxs)("span", { children: [
      u,
      e && /* @__PURE__ */ (0, tn.jsx)("small", { children: e })
    ] })
  ] });
}

// design/react/kit/list.jsx
var bt = A(x(), 1);
function wi({ title: t, words: l, acts: e, children: a }) {
  return /* @__PURE__ */ (0, bt.jsxs)("section", { className: "group", children: [
    e || l ? /* @__PURE__ */ (0, bt.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, bt.jsxs)("h2", { children: [
        t,
        l && /* @__PURE__ */ (0, bt.jsx)("span", { children: l })
      ] }),
      e && /* @__PURE__ */ (0, bt.jsx)("div", { className: "acts", children: e })
    ] }) : t && /* @__PURE__ */ (0, bt.jsx)("h2", { children: t }),
    /* @__PURE__ */ (0, bt.jsx)("ul", { children: a })
  ] });
}
function ie({ id: t, name: l, why: e, mark: a, num: n, tone: u, picked: i, onPick: c, pickLabel: f, grip: o, current: d, onOpen: y, end: r, inside: h, className: p, ...w }) {
  return /* @__PURE__ */ (0, bt.jsxs)(bt.Fragment, { children: [
    /* @__PURE__ */ (0, bt.jsxs)("li", { className: nt("line-item", p), "data-row": t, children: [
      c && /* @__PURE__ */ (0, bt.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, bt.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": f || `Pick ${l}`, onChange: (D) => c(D.target.checked) }) }),
      o && /* @__PURE__ */ (0, bt.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, bt.jsxs)("button", { type: "button", className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": d ? "true" : void 0, onClick: y, ...w, children: [
        /* @__PURE__ */ (0, bt.jsx)("span", { className: "mark", children: a }),
        /* @__PURE__ */ (0, bt.jsx)("span", { className: "name", children: l }),
        /* @__PURE__ */ (0, bt.jsx)("span", { className: nt("why", u), children: e }),
        n && /* @__PURE__ */ (0, bt.jsx)("span", { className: "num", children: n })
      ] }),
      r
    ] }),
    h && /* @__PURE__ */ (0, bt.jsx)("li", { className: "inside", children: h })
  ] });
}

// design/react/kit/layout.jsx
var iu = A(Jt(), 1);

// design/react/kit/kept.js
var dg = A(Jt(), 1), Uf = "foot", er = /* @__PURE__ */ new Map();
function ar(t, l) {
  return (0, dg.useCallback)((e) => {
    if (!e) return;
    let a = !1, n = () => e.scrollHeight - e.clientHeight, u = () => {
      if (a || !e.clientHeight) return;
      let d = er.has(t) ? er.get(t) : l ? Uf : 0;
      (d === Uf ? n() <= 0 : n() < d) || (e.scrollTop = d === Uf ? e.scrollHeight : d, f());
    }, i = new ResizeObserver(() => u()), c = new MutationObserver(() => u()), f = () => {
      a = !0, i.disconnect(), c.disconnect();
    }, o = () => {
      e.scrollTop && f(), a && e.clientHeight && er.set(t, l && n() - e.scrollTop < 1 ? Uf : e.scrollTop);
    };
    return i.observe(e), c.observe(e, { childList: !0, subtree: !0 }), u(), e.addEventListener("scroll", o, { passive: !0 }), () => {
      f(), e.removeEventListener("scroll", o);
    };
  }, [t, l]);
}

// design/react/kit/layout.jsx
var X = A(x(), 1), nr = (t) => t.closest(".app")?.clientWidth < 900;
function jS() {
  let t = (0, iu.useRef)(null);
  return (0, iu.useLayoutEffect)(() => {
    let l = t.current.parentElement, e = l.querySelector(":scope > .pane"), a = document.activeElement, n = nr(l) ? "pushes-in" : "slides-in";
    e.classList.add(n);
    let u = () => e.classList.remove(n);
    return e.addEventListener("animationend", u), nr(l) && e.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      e.removeEventListener("animationend", u);
      let i = l.querySelector(":scope > .pane"), c = i?.contains(document.activeElement), f = l.querySelector(':scope > .screen > .scroll [aria-current="true"]') || a;
      if (i && l.isConnected && nr(l) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
        let o = i.cloneNode(!0);
        o.classList.remove("pushes-in"), o.classList.add("pops-out"), o.setAttribute("aria-hidden", "true"), o.inert = !0, o.addEventListener("animationend", (d) => {
          d.target === o && o.remove();
        }), queueMicrotask(() => {
          l.append(o), o.querySelector(".read").scrollTop = i.querySelector(".read").scrollTop;
        });
      }
      c && queueMicrotask(() => {
        f?.isConnected && f !== document.body && f.focus({ preventScroll: !0 });
      });
    };
  }, []), /* @__PURE__ */ (0, X.jsx)("span", { ref: t, hidden: !0 });
}
var ur = (t, l) => typeof t == "function" ? t(l) : t, rg = (t) => ({ size: t.size, short: t.short, talk: t.talk }), mg = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function ln({ name: t, side: l, head: e, banner: a, children: n, foot: u, opened: i, bar: c, cover: f, scrollClass: o, kind: d }) {
  let y = ar(t), r = (0, iu.useRef)(null), h = Jd(d, r), p = ur(i, rg(h)), w = !!p && h.active;
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("div", { ref: r, className: nt("frame", p && "opened", w && `sized size-${h.size}`, h.drag && "dragging"), style: mg(h.drag), inert: !!f, children: [
      l,
      /* @__PURE__ */ (0, X.jsxs)("section", { className: nt("screen", c && "with-bar"), children: [
        /* @__PURE__ */ (0, X.jsx)("header", { className: "head", children: e }),
        a,
        /* @__PURE__ */ (0, X.jsx)("div", { ref: y, className: nt("scroll", o), children: n }, t),
        u
      ] }),
      p && /* @__PURE__ */ (0, X.jsx)(jS, {}),
      /* @__PURE__ */ (0, X.jsx)(Af.Provider, { value: a || null, children: /* @__PURE__ */ (0, X.jsx)(_e.Provider, { value: w ? h : null, children: p }) }),
      w && /* @__PURE__ */ (0, X.jsx)(Mf, { sizes: h }),
      c
    ] }),
    f
  ] });
}
var XS = { narrow: "narrow-pane", wide: "wide" };
function ir({ name: t, side: l, title: e, from: a, tabs: n, actions: u, onBack: i, banner: c, top: f, children: o, below: d, pane: y, size: r = "narrow", onPane: h, onTurn: p, paneNames: w, answering: D, cover: m, kind: s }) {
  let v = ar(`talk:${t}`, !0), g = (0, iu.useRef)(null), z = Jd(s, g), U = rg(z), _ = ur(y, U), N = !!_ && z.active, q = N && z.build, R = /* @__PURE__ */ (0, X.jsx)("div", { ref: v, className: "talk", children: /* @__PURE__ */ (0, X.jsx)("div", { className: "column", children: o }) }, t), rt = /* @__PURE__ */ (0, X.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, X.jsx)(_e.Provider, { value: N ? z : null, children: ur(d, U) }) }), Kt = /* @__PURE__ */ (0, X.jsx)(_e.Provider, { value: N ? z : null, children: _ }), Ll = q ? `build size-${z.size}` : nt(_ && "with-pane", _ && (N ? `sized size-${z.size}` : XS[z.build ? "wide" : r]), _ && h && "on-pane", _ && D && "answering");
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("div", { ref: g, className: "frame", inert: !!m, children: [
      l,
      /* @__PURE__ */ (0, X.jsxs)("section", { className: nt("chat", Ll, z.drag && "dragging"), style: mg(z.drag), children: [
        /* @__PURE__ */ (0, X.jsxs)("header", { className: "head tight stacks", children: [
          /* @__PURE__ */ (0, X.jsxs)("div", { className: "head-row", children: [
            i && /* @__PURE__ */ (0, X.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: i, children: "\u2039" }),
            /* @__PURE__ */ (0, X.jsx)("h1", { children: e })
          ] }),
          (a || n || u) && /* @__PURE__ */ (0, X.jsxs)("div", { className: "head-row", children: [
            a && /* @__PURE__ */ (0, X.jsx)("span", { className: "aside", children: a }),
            /* @__PURE__ */ (0, X.jsx)("span", { className: "spacer" }),
            /* @__PURE__ */ (0, X.jsxs)("span", { className: "end-of-row", children: [
              n,
              u
            ] })
          ] })
        ] }),
        /* @__PURE__ */ (0, X.jsxs)("div", { className: "chat-top", children: [
          c,
          f,
          _ && w && /* @__PURE__ */ (0, X.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: w.map((Yi, za) => /* @__PURE__ */ (0, X.jsx)("button", { type: "button", "aria-pressed": !!h == !!za, onClick: () => p(!!za), children: Yi }, za)) })
        ] }),
        q ? /* @__PURE__ */ (0, X.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, X.jsx)(Mf, { sizes: z }),
          Kt,
          R,
          rt
        ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
          R,
          rt,
          Kt,
          N && /* @__PURE__ */ (0, X.jsx)(Mf, { sizes: z })
        ] })
      ] })
    ] }),
    m
  ] });
}

// design/react/kit/menu.jsx
var en = A(Jt(), 1);
var st = A(x(), 1), QS = /* @__PURE__ */ (0, st.jsx)(oa, { children: /* @__PURE__ */ (0, st.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), cr = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function fr({ item: t }) {
  let { label: l, run: e, href: a, icon: n, tail: u, danger: i, disabled: c, menu: f, className: o, ...d } = t, y = /* @__PURE__ */ (0, st.jsxs)(st.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, st.jsx)("span", { className: "name", children: l }),
    u && /* @__PURE__ */ (0, st.jsx)("span", { className: "tail", children: u })
  ] }), r = { className: nt("nav", i && "danger", o), onClick: e, ...d };
  return a ? /* @__PURE__ */ (0, st.jsx)("a", { href: a, ...r, children: y }) : /* @__PURE__ */ (0, st.jsx)("button", { type: "button", disabled: c, ...r, ...f ? { "data-menu": "" } : {}, children: y });
}
var hg = (t, l) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((e) => hg(e, t.label)) : [{ ...t, label: l ? t.wide || `${l} ${t.label.toLowerCase()}` : t.label }], or = (t) => t.key ?? t.label;
function vg({ items: t }) {
  return /* @__PURE__ */ (0, st.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((l, e) => {
    if (l === "-") return [/* @__PURE__ */ (0, st.jsx)("li", { role: "separator" }, `-${e}`)];
    let { items: a, wide: n, key: u, ...i } = l;
    return a ? [
      ...hg(l).map((c, f) => {
        if (c === "-") return /* @__PURE__ */ (0, st.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${or(l)}-${f}`);
        let { items: o, wide: d, key: y, ...r } = c;
        return /* @__PURE__ */ (0, st.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, st.jsx)(fr, { item: r }) }, `wide:${r.label}`);
      }),
      /* @__PURE__ */ (0, st.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, st.jsx)(fr, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, st.jsx)(vg, { items: a })
      ] }, or(l))
    ] : [/* @__PURE__ */ (0, st.jsx)("li", { children: /* @__PURE__ */ (0, st.jsx)(fr, { item: i }) }, or(l))];
  }) });
}
function an({ label: t, items: l, className: e = "icon-btn", children: a = QS, ...n }) {
  let u = (0, en.useRef)(null), i = (0, en.useRef)(null), c = l.filter(Boolean), f = (o) => o?.getAttribute("aria-expanded") === "true";
  return (0, en.useLayoutEffect)(() => {
    let o = i.current, d = u.current;
    i.current = d, f(d) ? cr(d) : !d && f(o) && cr(document);
  }), (0, en.useEffect)(() => () => {
    let o = i.current;
    f(o) && queueMicrotask(() => cr(document));
  }, []), c.length ? /* @__PURE__ */ (0, st.jsxs)(st.Fragment, { children: [
    /* @__PURE__ */ (0, st.jsx)("button", { ref: u, type: "button", className: e, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: a }),
    /* @__PURE__ */ (0, st.jsx)(vg, { items: c })
  ] }) : null;
}

// design/react/kit/panel.jsx
var Cl = A(x(), 1);
function ce({ label: t, onSubmit: l, children: e }) {
  return /* @__PURE__ */ (0, Cl.jsx)(l ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: l && ((n) => {
    n.preventDefault(), l(n);
  }), children: e });
}
function Oi({ action: t, children: l }) {
  return /* @__PURE__ */ (0, Cl.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, Cl.jsx)("p", { children: l }),
    t
  ] });
}
function sr({ title: t, className: l, children: e }) {
  return /* @__PURE__ */ (0, Cl.jsxs)("div", { className: nt("empty", l), children: [
    /* @__PURE__ */ (0, Cl.jsx)("h2", { children: t }),
    e
  ] });
}
function dr({ count: t, said: l = `${t} picked`, onClear: e, children: a }) {
  return /* @__PURE__ */ (0, Cl.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, Cl.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, Cl.jsx)("span", { className: "said", role: "status", children: t ? l : "" }),
    /* @__PURE__ */ (0, Cl.jsxs)("div", { className: "acts", children: [
      a,
      e && /* @__PURE__ */ (0, Cl.jsx)("button", { type: "button", className: "link", onClick: e, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var yg = A(x(), 1);

// design/react/kit/steps.jsx
var rr = A(x(), 1);

// screens/shell.jsx
var ou = A(x(), 1), ra = /* @__PURE__ */ (0, ou.jsx)("div", { className: "side", "aria-hidden": "true" }), cu = /* @__PURE__ */ (0, ou.jsx)("span", {});
function Rf(t) {
  try {
    localStorage.getItem(`design-size:${t}`) || localStorage.setItem(`design-size:${t}`, "half");
  } catch {
  }
  return t;
}
var nn = () => matchMedia("(max-width: 899px)").matches, ma = (t) => t.down && /* @__PURE__ */ (0, ou.jsxs)(Oi, { children: [
  /* @__PURE__ */ (0, ou.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function fu(t, l, e) {
  let a = history.state;
  location.hash === l ? (location.hash = e, history.replaceState({ list: l }, "")) : history.replaceState(a, "", e), t.draw();
}
function ha(t, l) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", l), t.draw();
}

// screens/decided.jsx
var Q = A(x(), 1), va = { kept: 0, undone: 0 }, su = [], Ae = null, _i = "", Ai = "#decided", mr = (t) => `${Ai}/${encodeURIComponent(t)}`;
function gg() {
  va.kept = va.undone = su.length = 0, Ae = null, _i = "";
}
function pg({ context: t, at: l }) {
  let { now: e, kept: a } = t, n = t.down, u = e?.decided || [], i = u.find((s) => s.id === l.id);
  i?.id === _i && (_i = ""), i && Ae?.id !== i.id && (Ae = { id: i.id, since: Date.now() }), l.id && l.id !== _i && e && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((s) => s.id === l.id) && location.hash === mr(l.id) && ha(t, Ai);
  });
  let c = () => !n && (!Ae || Ce.settled(Ae.since, Date.now())), f = (s) => {
    s.repeat && (s.key === "Enter" || s.key === " ") && s.preventDefault();
  }, o = (s) => () => {
    c() && (Ae && (Ae.since = Date.now()), t.tell(s));
  }, d = (s) => fu(t, Ai, mr(s)), y = (s, v) => o(async () => {
    let g = u.map((N) => N.id), z = g.indexOf(s[0].id);
    for (let N of s)
      await hr.post("look_over", { decided: N.id, how: v }), va[v] += 1, v === "kept" && su.push(N.id);
    if (!l.id || location.hash !== mr(l.id)) return;
    let U = new Set(s.map((N) => N.id)), _ = [...g.slice(z + 1), ...g.slice(0, z)].find((N) => !U.has(N));
    _ ? d(_) : ha(t, Ai);
  }), r = o(async () => {
    let s = su[su.length - 1];
    await hr.post("look_over", { decided: s, how: "again" }), su.pop(), va.kept -= 1, _i = s, d(s);
  }), h = (s, v, g, z) => /* @__PURE__ */ (0, Q.jsx)(C, { "data-f": s, variant: v, disabled: n, onKeyDown: f, onClick: z, children: g }), p = su.length > 0 && /* @__PURE__ */ (0, Q.jsx)(Ut, { "data-f": "oneBack", disabled: n, onKeyDown: f, onClick: r, children: "Back to the one before" }), w = u.filter((s) => !s.undoing), D = va.kept + va.undone, m = null;
  if (i) {
    let s = Ce.preview(e, i), v = a.projects.get(i.project)?.name || "", g = i.chat ? /* @__PURE__ */ (0, Q.jsx)("a", { className: "btn", href: Ce.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => VS(i.chat, Ce.aboutDecided(i.what, ZS[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      c() && (Ae && (Ae.since = Date.now()), t.start(i.project, e.opens[i.stream] ? i.stream : void 0, { words: Ce.aboutDecided(i.what) }));
    });
    m = /* @__PURE__ */ (0, Q.jsxs)(
      ne,
      {
        title: i.what,
        onClose: () => ha(t, Ai),
        foot: /* @__PURE__ */ (0, Q.jsxs)("div", { className: "acts", children: [
          h(`keep:${i.id}`, "needs", "Keep", y([i], "kept")),
          i.undo && h(`undo:${i.id}`, void 0, "Undo", y([i], "undone")),
          g
        ] }),
        children: [
          t.hinted && /* @__PURE__ */ (0, Q.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
          /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: v }),
          /* @__PURE__ */ (0, Q.jsx)("h3", { className: "lp-what", children: i.what }),
          /* @__PURE__ */ (0, Q.jsxs)("dl", { className: "pairs", children: [
            /* @__PURE__ */ (0, Q.jsx)("dt", { children: "Why" }),
            /* @__PURE__ */ (0, Q.jsx)("dd", { children: i.why }),
            /* @__PURE__ */ (0, Q.jsx)("dt", { children: "What it changed" }),
            /* @__PURE__ */ (0, Q.jsx)("dd", { children: i.changed || "ae didn't note this." }),
            /* @__PURE__ */ (0, Q.jsx)("dt", { children: "To undo it" }),
            /* @__PURE__ */ (0, Q.jsx)("dd", { children: i.back })
          ] }),
          s && /* @__PURE__ */ (0, Q.jsxs)("div", { className: "report", children: [
            /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: `Next in ${s.title}` }),
            /* @__PURE__ */ (0, Q.jsx)("ol", { children: s.tickets.map((z, U) => /* @__PURE__ */ (0, Q.jsxs)("li", { className: z.added ? "added" : void 0, children: [
              z.title,
              z.added && /* @__PURE__ */ (0, Q.jsx)("em", { children: "added" })
            ] }, U)) })
          ] }),
          i.undoing && /* @__PURE__ */ (0, Q.jsx)("p", { children: `Undo didn't finish, so work on this ticket waits. ${i.undo ? "Press Undo again, or Keep." : "Keep lets it go on."}` }),
          /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: i.undo ? "Nothing is deleted: a dropped ticket keeps its text." : "ae can't undo this one safely by itself. Talk about it to change it." })
        ]
      },
      i.id
    );
  }
  return /* @__PURE__ */ (0, Q.jsxs)(
    ln,
    {
      name: "decided",
      side: ra,
      bar: cu,
      kind: Rf("decided"),
      banner: ma(t),
      opened: m,
      head: /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
        /* @__PURE__ */ (0, Q.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, Q.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(nn() && i) && /* @__PURE__ */ (0, Q.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, Q.jsx)(wi, { title: `${u.length} left`, children: u.map((s) => /* @__PURE__ */ (0, Q.jsx)(ie, { id: s.id, name: s.what, why: a.projects.get(s.project)?.name || "", tone: "muted", "data-f": `decided:${s.id}`, current: s.id === l.id, onOpen: () => d(s.id) }, s.id)) }) : e && /* @__PURE__ */ (0, Q.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, Q.jsx)("h2", { children: D ? "That was all of it" : "Nothing to look over" }),
          D > 0 && /* @__PURE__ */ (0, Q.jsx)("p", { children: `${va.kept} kept, ${va.undone} undone.` }),
          /* @__PURE__ */ (0, Q.jsx)("a", { className: "btn", href: "#now", "data-f": "home", children: "Back to Now" })
        ] }),
        /* @__PURE__ */ (0, Q.jsxs)("p", { className: "lp-under", children: [
          w.length > 1 && /* @__PURE__ */ (0, Q.jsx)(Ut, { "data-f": "keepAll", disabled: n, onKeyDown: f, onClick: y(w, "kept"), children: `Keep all ${w.length}` }),
          p
        ] })
      ]
    }
  );
}

// screens/health.jsx
var xf = A(Jt(), 1);
import { about as JS, facts as $S, hundredths as Sg, limitOf as WS, PARTS as qf, roughly as vr, SAYS as Tg, sizeOf as FS, WRONG_LIMIT as bg } from "../../health-rules.js";
import * as B from "../health.js";
import { say as IS } from "../../kit.js";
import { many as cn } from "../../rules.js";
var b = A(x(), 1), yr = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, gr = (t, l) => `#health/${encodeURIComponent(t)}${l ? `/${l}` : ""}`, ya = (t) => /* @__PURE__ */ (0, b.jsx)("p", { className: "muted", children: t }), Hf = (t) => /* @__PURE__ */ (0, b.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, b.jsx)(Fa, {}),
  " ",
  t
] });
function PS({ all: t }, l) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, b.jsx)(Pa, {}) } : t.says?.length ? { why: Tg[t.says[0].what](t.says[0], t, B.took)[0], mark: /* @__PURE__ */ (0, b.jsx)(Pa, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${B.took(t.middle)} in the middle of the last ${cn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: l ? "ae isn't running." : "Working it out.", mark: l ? null : /* @__PURE__ */ (0, b.jsx)(Fa, {}) };
}
function t2({ all: t }) {
  let l = t && !t.wrong ? Object.values(t.share).reduce((a, n) => a + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !l) return { why: "Nothing merged here yet" };
  let e = Sg(qf.map(([a]) => t.share[a]), l);
  return { why: qf.map(([, a], n) => [a, e[n]]).sort((a, n) => n[1] - a[1]).slice(0, 2).map(([a, n]) => `${a} ${n}%`).join(", ") };
}
function l2({ trees: t, clearing: l }) {
  if (l) return { why: `Clearing ${cn(l, "worktree")}.`, mark: /* @__PURE__ */ (0, b.jsx)(Fa, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, b.jsx)(Pa, {}) };
  let e = t.worktrees.filter((a) => !a.why).length;
  return { why: t.worktrees.length ? `${cn(t.worktrees.length, "worktree")}, ${e} can go` : "None" };
}
var e2 = { tests: PS, time: t2, trees: l2 }, du = 320, ru = 56, un = 5;
function a2({ runs: t, limit: l }) {
  let e = t.map((c) => c.seconds), a = Math.max(...e, l || 0) || 1, n = (du - 2 * un) / Math.max(1, t.length - 1), u = (c) => (un + (t.length > 1 ? c * n : du - 2 * un)).toFixed(1), i = (c) => (ru - un - c / a * (ru - 2 * un)).toFixed(1);
  return /* @__PURE__ */ (0, b.jsxs)("svg", { className: "spark", viewBox: `0 0 ${du} ${ru}`, role: "img", "aria-label": `${cn(t.length, "run")}, from ${B.took(Math.min(...e))} to ${B.took(Math.max(...e))}. The last took ${B.took(e.at(-1))}.`, children: [
    /* @__PURE__ */ (0, b.jsx)("line", { className: "floor", x1: "0", x2: du, y1: ru - un, y2: ru - un }),
    l > 0 && /* @__PURE__ */ (0, b.jsx)("line", { className: "limit", x1: "0", x2: du, y1: i(l), y2: i(l) }),
    /* @__PURE__ */ (0, b.jsx)("polyline", { points: e.map((c, f) => `${u(f)},${i(c)}`).join(" ") }),
    /* @__PURE__ */ (0, b.jsx)("circle", { cx: u(t.length - 1), cy: i(e.at(-1)), r: "4" }),
    e.map((c, f) => /* @__PURE__ */ (0, b.jsx)("rect", { className: "hit", x: (u(f) - n / 2).toFixed(1), y: "0", width: Math.min(n, du).toFixed(1), height: ru, children: /* @__PURE__ */ (0, b.jsx)("title", { children: `${B.took(c)}, run ${f + 1} of ${t.length}` }) }, f))
  ] });
}
function n2({ context: t, project: l, limit: e, typed: a }) {
  let n = a ?? (e || "");
  return /* @__PURE__ */ (0, b.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = WS(String(n).trim());
    i ? B.setLimit(l, i) : (B.ui.limitWrong = l, IS(bg), t.draw());
  }, children: [
    /* @__PURE__ */ (0, b.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, b.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      B.type(l, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, b.jsx)(C, { type: "submit", disabled: t.down, children: e ? "Change it" : "Set it" }),
    e > 0 && /* @__PURE__ */ (0, b.jsx)(C, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => B.setLimit(l, 0), children: "No limit" }),
    B.ui.limitWrong === l && /* @__PURE__ */ (0, b.jsx)("p", { className: "trouble", role: "alert", children: bg })
  ] });
}
function u2({ context: t, project: l, all: e, typed: a }) {
  let { runs: n, limit: u } = e, i = n.map((f) => f.seconds), c = B.ui.shownRuns === l;
  return /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
    e.says?.length > 0 && /* @__PURE__ */ (0, b.jsxs)("div", { className: "lp-says", children: [
      e.says.map((f) => {
        let [o, d] = Tg[f.what](f, e, B.took);
        return /* @__PURE__ */ (0, b.jsxs)("p", { children: [
          /* @__PURE__ */ (0, b.jsx)("b", { children: o }),
          d
        ] }, f.what);
      }),
      /* @__PURE__ */ (0, b.jsx)(C, { "data-f": "askhealth", disabled: t.down, onClick: () => B.haveLookedInto(l, e), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
      /* @__PURE__ */ (0, b.jsxs)("p", { children: [
        /* @__PURE__ */ (0, b.jsx)("b", { children: B.took(e.middle) }),
        ` is the middle of the last ${cn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, b.jsx)("b", { children: B.took(e.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, b.jsx)(a2, { runs: n, limit: u }),
      ya(`First ${B.took(i[0])}, last ${B.took(i.at(-1))}, fastest ${B.took(Math.min(...i))}, slowest ${B.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${B.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, b.jsxs)("div", { children: [
        /* @__PURE__ */ (0, b.jsxs)(Ut, { muted: !0, "data-f": "eachrun", "aria-expanded": c, onClick: () => {
          B.ui.shownRuns = c ? "" : l, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, b.jsx)(Ia, {})
        ] }),
        c && /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
          ya("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, b.jsx)("ul", { className: "runs", children: [...i].reverse().map((f, o) => /* @__PURE__ */ (0, b.jsxs)("li", { children: [
            /* @__PURE__ */ (0, b.jsx)("span", { children: o ? `${o + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, b.jsx)("span", { children: B.took(f) })
          ] }, o)) })
        ] })
      ] })
    ] }) : ya("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, b.jsx)(n2, { context: t, project: l, limit: u, typed: a })
  ] });
}
function i2({ all: { share: t, pieces: l } }) {
  let e = Object.values(t).reduce((n, u) => n + u, 0);
  if (!l || !e) return ya("Nothing was merged here yet that ae kept all the times of.");
  let a = Sg(qf.map(([n]) => t[n]), e);
  return /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
    /* @__PURE__ */ (0, b.jsx)("p", { children: l > 1 ? `The last ${l} merged pieces of work, from proposed to merged. They took ${vr(e / l)} on average.` : `The one merged piece of work, from proposed to merged. It took ${vr(e)}.` }),
    /* @__PURE__ */ (0, b.jsx)("ul", { className: "shares", children: qf.map(([n, u], i) => /* @__PURE__ */ (0, b.jsxs)("li", { children: [
      /* @__PURE__ */ (0, b.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, b.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, b.jsx)("i", { style: { width: `${t[n] / e * 100}%` } }) }),
      /* @__PURE__ */ (0, b.jsx)("span", { children: `${a[i]}%` }),
      /* @__PURE__ */ (0, b.jsx)("span", { className: "muted", children: vr(t[n] / l) })
    ] }, n)) }),
    ya("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function c2({ context: t, project: l, one: e, on: a, looking: n }) {
  let u = /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
    /* @__PURE__ */ (0, b.jsx)("small", { children: $S(e) }),
    /* @__PURE__ */ (0, b.jsx)("small", { id: `about-${e.id}`, children: e.why || JS(e) })
  ] });
  return e.why ? /* @__PURE__ */ (0, b.jsxs)("li", { children: [
    /* @__PURE__ */ (0, b.jsx)("b", { children: e.name }),
    u
  ] }) : /* @__PURE__ */ (0, b.jsxs)("li", { children: [
    /* @__PURE__ */ (0, b.jsx)(
      da,
      {
        "data-f": `tree${e.id}`,
        "aria-describedby": `about-${e.id}`,
        checked: a.has(e.id),
        disabled: t.down || B.ui.sure === l || n,
        onChange: (i) => B.tick(l, e, i),
        children: /* @__PURE__ */ (0, b.jsx)("b", { children: e.name })
      }
    ),
    u
  ] });
}
function f2({ context: t, project: l, going: e }) {
  let a = e.length === 1, n = e.filter((c) => c.branch_goes), u = e.some((c) => c.origin_goes), i = n.length ? ` ${a ? "Its branch goes" : n.length < e.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, b.jsxs)(ce, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, b.jsxs)("p", { children: [
      /* @__PURE__ */ (0, b.jsx)("b", { children: `Delete ${a ? "this folder" : `these ${e.length} folders`} for good? ` }),
      `${e.map((c) => c.name).join(", ")}, with all that's in ${a ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, b.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, b.jsx)(C, { "data-f": "nevermind", onClick: () => {
        B.ui.sure = "", t.draw(), B.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, b.jsx)(C, { "data-f": "clearsure", disabled: t.down, onClick: () => B.clear(l, e.map((c) => c.id)), children: a ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function o2({ context: t, project: l, trees: e, looking: a, clearing: n, came: u, ticked: i }) {
  let c = u && /* @__PURE__ */ (0, b.jsx)("ul", { className: "bullets", children: u.map((m) => /* @__PURE__ */ (0, b.jsx)("li", { children: m }, m)) });
  if (n) return Hf(`Clearing ${cn(n, "worktree")}. ae looks at each again first.`);
  if (!e) return /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
    c,
    Hf("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let f = a ? Hf("Looking again.") : /* @__PURE__ */ (0, b.jsx)("p", { children: /* @__PURE__ */ (0, b.jsx)(Ut, { "data-f": "treesagain", disabled: t.down, onClick: () => B.lookAgain(l), children: "Look again" }) });
  if (e.wrong) return /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
    c,
    /* @__PURE__ */ (0, b.jsx)("p", { children: `They couldn't be looked at. ${e.wrong}` }),
    f
  ] });
  let { worktrees: o, problems: d } = e, y = o.filter((m) => !m.why), r = o.filter((m) => m.why), h = o.reduce((m, s) => m + s.size, 0), p = o.every((m) => m.whole), w = y.filter((m) => i.has(m.id)), D = (m) => /* @__PURE__ */ (0, b.jsx)(c2, { context: t, project: l, one: m, on: i, looking: a }, m.id);
  return /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
    c,
    /* @__PURE__ */ (0, b.jsx)("p", { children: o.length ? /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
      /* @__PURE__ */ (0, b.jsx)("b", { children: cn(o.length, "worktree") }),
      `, ${FS(h, p)}${p || h >= 1e6 ? " together" : ""}. ${y.length ? `${y.length} can go.` : "None can go now."}`
    ] }) : d.length ? "ae could look at none of them." : "There are none of this project in your projects folder." }),
    o.length + d.length > 0 && f,
    d.length > 0 && /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
      /* @__PURE__ */ (0, b.jsx)("h3", { className: "sub", children: "ae couldn't look at these" }),
      /* @__PURE__ */ (0, b.jsx)("ul", { className: "removable", children: d.map((m) => /* @__PURE__ */ (0, b.jsxs)("li", { children: [
        /* @__PURE__ */ (0, b.jsx)("b", { children: m.name }),
        /* @__PURE__ */ (0, b.jsx)("small", { children: m.why })
      ] }, m.name)) })
    ] }),
    y.length > 0 && /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
      /* @__PURE__ */ (0, b.jsx)("ul", { className: "removable", children: y.map(D) }),
      B.ui.sure === l && w.length ? /* @__PURE__ */ (0, b.jsx)(f2, { context: t, project: l, going: w }) : /* @__PURE__ */ (0, b.jsx)("p", { children: /* @__PURE__ */ (0, b.jsx)(C, { "data-f": "cleartrees", disabled: t.down || !w.length || a, onClick: () => {
        B.ui.sure = l, t.draw(), B.focus("nevermind");
      }, children: w.length ? `Clear the ${w.length} ticked` : "Nothing is ticked" }) }),
      ya("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    r.length > 0 && /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
      /* @__PURE__ */ (0, b.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, b.jsx)("ul", { className: "removable", children: r.map(D) })
    ] })
  ] });
}
function Ng({ context: t, at: l, back: e }) {
  let a = t.kept.projects.get(l.project), n = [...t.kept.projects.values()].filter((d) => B.withRepo(d) || d.id === l.project), u = a && yr[l.open] ? l.open : "";
  a && queueMicrotask(() => B.wanted(l.project, !0));
  let i = () => ha(t, gr(l.project));
  u !== "trees" && (B.ui.sure = "");
  let c = (0, xf.useRef)(null);
  (0, xf.useEffect)(() => {
    if (!a) return;
    let d = c.current;
    c.current = { project: l.project, part: u }, !u && !d?.part && d?.project !== l.project && document.querySelector(`#screens [data-row="${l.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [l.project, u, !!a]);
  let f = u && B.of(l.project), o = null;
  if (u) {
    let { all: d } = f, y = u === "trees" ? /* @__PURE__ */ (0, b.jsx)(o2, { context: t, project: l.project, ...f }) : t.down && (!d || d.wrong) ? ya("ae isn't running.") : d ? d.wrong ? /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
      /* @__PURE__ */ (0, b.jsx)("p", { children: `It couldn't be worked out. ${d.wrong}` }),
      /* @__PURE__ */ (0, b.jsx)(C, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => B.again(l.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, b.jsx)(u2, { context: t, project: l.project, all: d, typed: f.typed }) : /* @__PURE__ */ (0, b.jsx)(i2, { all: d }) : Hf("Working it out.");
    o = /* @__PURE__ */ (0, b.jsxs)(ne, { title: yr[u], aside: a.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, b.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      y
    ] }, `${l.project}/${u}`);
  }
  return /* @__PURE__ */ (0, b.jsxs)(
    ln,
    {
      name: "health",
      side: ra,
      bar: cu,
      kind: Rf("health"),
      banner: ma(t),
      opened: o,
      head: /* @__PURE__ */ (0, b.jsxs)(b.Fragment, { children: [
        /* @__PURE__ */ (0, b.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: e, children: "\u2039" }),
        /* @__PURE__ */ (0, b.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !a && t.ready && ya("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, b.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((d) => {
          let y = B.of(d.id);
          return /* @__PURE__ */ (0, b.jsx)(wi, { title: d.name, children: Object.entries(yr).map(([r, h]) => {
            let p = e2[r](y, t.down);
            return /* @__PURE__ */ (0, b.jsx)(
              ie,
              {
                id: `${d.id}/${r}`,
                name: h,
                why: p.why,
                tone: p.tone || "muted",
                mark: p.mark,
                "data-f": `health:${d.id}:${r}`,
                current: d.id === l.project && r === u,
                onOpen: () => fu(t, gr(l.project), gr(d.id, r))
              },
              r
            );
          }) }, d.id);
        })
      ]
    }
  );
}

// screens/new.jsx
import * as wg from "../../api.js";
import { draft as Yl, drafts as Zt, say as Og } from "../../kit.js";
import { route as s2 } from "../chat-rules.js";
import { talk as d2 } from "../now-rules.js";
var k = A(x(), 1), Di = "new", Yf = "new:where", Ci = "new:tries", mu = "new:for", pr = "new:mode", pa = {
  feature: {
    ask: "What should people be able to do?",
    hint: "One line is enough. The lead asks the rest.",
    none: "Say what people should be able to do.",
    words: "new:idea",
    steps: "Interview, Design (or a worked example, if it's back end only), Can it be built, then a build on Plan and backlog"
  },
  bug: {
    ask: "What goes wrong?",
    hint: "What you did, and what you saw",
    none: "Say what goes wrong.",
    words: "new:what",
    steps: "Investigate, Fix, Review, Your check"
  },
  walk: {
    ask: "Which part? (optional)",
    hint: "Checkout, from the basket to the receipt",
    words: "new:part",
    otherwise: "The whole app",
    steps: "Walk through, Your pick, Tickets"
  }
}, r2 = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], xl = !1, ga = "", Mi = !1, ba = "", Bi = "", br = !1;
async function _g(t, l, e, a, n) {
  xl = !0, t.draw();
  let u = JSON.stringify(a), i = Zt[Ci]?.[u] || crypto.randomUUID();
  Yl(Ci, { ...Zt[Ci], [u]: i });
  let c, f = await t.tell(async () => {
    c = await wg.post(l, { ...e, once: i }), t.merge({ conversations: [c] });
  });
  if (xl = !1, f) {
    let { [u]: o, ...d } = Zt[Ci] || {};
    Yl(Ci, Object.keys(d).length ? d : ""), n();
  }
  t.draw(), f && s2(location.hash).view === "new" && (location.hash = d2(c.id));
}
var Ag = (t) => t.kept.projects.has(Zt[Yf]) ? Zt[Yf] : [...t.kept.projects.keys()][0] || "";
async function Eg(t) {
  let l = String(Zt[Di] || "").trim(), e = Ag(t);
  if (!(xl || !e)) {
    if (Bi = "words", Mi = !l, Mi) {
      t.draw(), Og("There's nothing in it yet."), Sr();
      return;
    }
    Yl(Yf, e), await _g(t, "start_chat", { project: e, words: l }, [e, l], () => Yl(Di, ""));
  }
}
async function zg(t, l) {
  let e = String(Zt[pa[l].words] || "").trim() || pa[l].otherwise || "", a = t.kept.projects.has(Zt[mu]) ? Zt[mu] : "", n = l === "bug" && Zt[pr] || "prove";
  if (!xl) {
    if (Bi = l, ba = !a && "Choose a project." || !e && pa[l].none || "", ba) {
      t.draw(), Og(ba), document.getElementById(`new-${a ? "what" : "project"}-${l}`)?.focus();
      return;
    }
    await _g(t, "start_flow", { project: a, kind: l, words: e, mode: n }, l === "bug" ? [l, n, a, e] : [l, a, e], () => {
      Yl(pa[l].words, ""), Yl(mu, ""), ga = "";
    });
  }
}
function m2({ context: t, kind: l, told: e }) {
  let a = pa[l], n = Zt[pr] || "prove", u = t.kept.projects.has(Zt[mu]) ? Zt[mu] : "", i = (c, f, o) => /* @__PURE__ */ (0, k.jsx)(da, { radio: !0, name: "new-mode", value: c, hint: o, checked: n === c, disabled: xl, onChange: () => {
    Yl(pr, c), t.draw();
  }, children: f });
  return /* @__PURE__ */ (0, k.jsxs)("form", { className: "setup", onSubmit: (c) => {
    c.preventDefault(), zg(t, l);
  }, children: [
    /* @__PURE__ */ (0, k.jsx)("label", { htmlFor: `new-project-${l}`, children: "Project" }),
    /* @__PURE__ */ (0, k.jsxs)("select", { className: "field", id: `new-project-${l}`, value: u, disabled: xl, onChange: (c) => {
      Yl(mu, c.target.value), ba = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, k.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((c) => /* @__PURE__ */ (0, k.jsx)("option", { value: c.id, children: c.name }, c.id))
    ] }),
    /* @__PURE__ */ (0, k.jsx)("label", { htmlFor: `new-what-${l}`, children: a.ask }),
    /* @__PURE__ */ (0, k.jsx)(
      zi,
      {
        rows: 2,
        id: `new-what-${l}`,
        placeholder: a.hint,
        value: Zt[a.words] || "",
        readOnly: xl,
        onChange: (c) => {
          Yl(a.words, c), ba = "", t.draw();
        },
        onKeyDown: (c) => {
          c.key !== "Enter" || c.shiftKey || c.nativeEvent?.isComposing || nn() || (c.preventDefault(), c.repeat || zg(t, l));
        }
      }
    ),
    l === "bug" && /* @__PURE__ */ (0, k.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, k.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, k.jsx)("p", { className: "muted", children: `Steps: ${a.steps}.` }),
    e && /* @__PURE__ */ (0, k.jsx)("p", { className: "trouble", role: "alert", children: e }),
    /* @__PURE__ */ (0, k.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, k.jsx)(C, { type: "submit", variant: "go", "aria-disabled": xl, children: "Start" }) })
  ] });
}
function Cg({ context: t, back: l }) {
  let e = [...t.kept.projects.values()], a = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!ga && Bi === ga, u = Mi && "There's nothing in it yet." || (n ? "" : a), i = /* @__PURE__ */ (0, k.jsx)(ne, { title: "Flows", children: r2.map(([c, f]) => /* @__PURE__ */ (0, k.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, k.jsx)("h2", { children: c }),
    /* @__PURE__ */ (0, k.jsx)("div", { children: f.length ? f.map(([o, d, y]) => /* @__PURE__ */ (0, k.jsxs)("div", { children: [
      /* @__PURE__ */ (0, k.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${o}`,
          disabled: !(o in pa) || !e.length,
          "aria-expanded": o in pa ? ga === o : void 0,
          onClick: () => {
            ga = ga === o ? "" : o, ba = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, k.jsxs)("b", { children: [
              d,
              !(o in pa) && /* @__PURE__ */ (0, k.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, k.jsx)("span", { children: y })
          ]
        }
      ),
      ga === o && /* @__PURE__ */ (0, k.jsx)(m2, { context: t, kind: o, told: Bi === o ? ba || (n ? a : "") : "" })
    ] }, o)) : /* @__PURE__ */ (0, k.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, c)) });
  return /* @__PURE__ */ (0, k.jsxs)(
    ir,
    {
      name: "new",
      side: ra,
      title: "New",
      kind: "writeup",
      onBack: l,
      banner: ma(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: br,
      onTurn: (c) => {
        br = c, t.draw();
      },
      below: ({ size: c }) => /* @__PURE__ */ (0, k.jsxs)(k.Fragment, { children: [
        c === "full" && (t.now ? u : a) && /* @__PURE__ */ (0, k.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : a }),
        t.now && (e.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, k.jsx)("div", { onSubmit: () => {
            String(Zt[Di] || "").trim() || Eg(t);
          }, children: /* @__PURE__ */ (0, k.jsx)(
            Pd,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: Zt[Di] || "",
              disabled: xl,
              onChange: (f) => {
                xl || (Yl(Di, f), Mi = !1, t.draw());
              },
              onSend: () => Eg(t),
              to: /* @__PURE__ */ (0, k.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: Ag(t), disabled: xl, onChange: (f) => {
                Yl(Yf, f.target.value), t.draw();
              }, children: e.map((f) => /* @__PURE__ */ (0, k.jsx)("option", { value: f.id, children: f.name }, f.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, k.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, k.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, k.jsx)(C, { onClick: () => t.newProject(), children: "New project" })
        ] }))
      ] }),
      children: [
        /* @__PURE__ */ (0, k.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, k.jsx)("p", { className: "trouble", children: a }),
        /* @__PURE__ */ (0, k.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, k.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        u && /* @__PURE__ */ (0, k.jsx)("p", { className: "trouble", role: "alert", children: u })
      ]
    }
  );
}
function Dg() {
  ga = "", Mi = !1, br = !1, ba = Bi = "";
}
var Sr = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var Pg = A(Jt(), 1);
import { talk as R2 } from "../lead-chat.js";
import * as Ea from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as z2 } from "../design.js";
import { clock as w2 } from "../../kit.js";
import { talk as Lg } from "../lead-chat.js";
import { talk as Gg } from "../now-rules.js";
import * as yt from "../live-rules.js";

// screens/plan/store.js
var _r = {};
sp(_r, {
  address: () => hu,
  answer: () => Tt,
  ctx: () => At,
  draw: () => G,
  everyList: () => Ri,
  forget: () => Er,
  jot: () => wr,
  jotted: () => Or,
  listOf: () => gu,
  move: () => dt,
  on: () => pl,
  pause: () => vu,
  pick: () => Lf,
  send: () => ut,
  show: () => zr,
  shut: () => De,
  stale: () => Ta,
  step: () => Hi,
  targets: () => fe,
  toggle: () => fn,
  ui: () => E,
  where: () => yu
});
import * as Sa from "../../api.js";
import { say as v2 } from "../../kit.js";
var y2 = 3e4, g2 = 3e3, kl = /* @__PURE__ */ new Map(), Nr = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = Nr(), kf = /* @__PURE__ */ new Map(), pl = "", At = null, Tr = !1, Ui = 0, G = () => At.draw(), Tt = () => kl.get(pl)?.answer || null, hu = (t, l) => `#plan/${encodeURIComponent(t)}${l ? `/${encodeURIComponent(l)}` : ""}`;
async function p2(t) {
  kl.set(t, { ...kl.get(t), asked: Date.now() });
  try {
    let l = await Sa.get("live", { project: t });
    kl.get(t).asked !== -1 && kl.set(t, { asked: Date.now(), answer: l });
  } catch (l) {
    l instanceof Sa.Down || kl.set(t, { asked: Date.now(), answer: { ...kl.get(t).answer || { builds: null }, problem: l.message } });
  }
  G();
}
function Ta(t) {
  let l = kl.get(t);
  l && kl.set(t, { ...l, asked: 0 });
}
function Er() {
  E = Nr(), pl = "", clearTimeout(Ui), Ui = 0;
}
function zr(t, l, e = "") {
  At = t, l !== pl && (E = Nr(), pl = l), e !== E.open && (E.open = e, E.edit = null);
  let a = kl.get(l);
  !At.down && At.ready && (!a || Date.now() - a.asked >= y2) && p2(l);
  let n = Tt(), u = (i) => i === "looking" || i === "planning";
  !Ui && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (Ui = setTimeout(() => {
    Ui = 0, Ta(l), G();
  }, g2));
}
function fn(t) {
  E.open === t ? De() : fu(At, hu(pl), hu(pl, t));
}
var De = () => ha(At, hu(pl));
function wr(t) {
  return kf.has(t) || kf.set(t, { title: "", label: "" }), kf.get(t);
}
var Or = (t) => kf.set(t, { title: "", label: "" });
async function ut(t, l) {
  if (Tr) return !1;
  Tr = !0;
  let e = pl, a = !1;
  try {
    let n = await Sa.post(t, { project: e, ...l });
    kl.set(e, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? l.to : "" }, a = !0;
  } catch (n) {
    E.receipt = { words: n instanceof Sa.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? l.press : "" }, Ta(e);
  }
  return Tr = !1, v2(E.receipt.words), G(), a;
}
async function dt(t, l, e = {}) {
  await ut("live_move", { tickets: t, to: l, ...e }) && (E.picked.clear(), t.includes(E.open) ? De() : G());
}
var vu = async (t, l) => {
  try {
    await Sa.post(l ? "resume" : "pause", t);
  } catch (e) {
    E.receipt = { words: e.message, bad: !0 };
  }
  Ta(pl), G();
}, Mg = () => Tt().running || [], Ri = () => [...Mg().map((t) => [t.id, t.tickets]), ...Tt().builds.map((t) => [t.id, t.tickets]), ["backlog", Tt().backlog]], fe = () => [...Mg(), ...Tt().builds], yu = (t) => Ri().find(([, l]) => l.some((e) => e.id === t))?.[0], gu = (t) => Ri().find(([l]) => l === t)?.[1] || [];
function Hi(t, l) {
  let e = yu(t), a = gu(e), n = a.findIndex((c) => c.id === t), u = n + l;
  if (u < 0 || u >= a.length) return;
  let i = a[l < 0 ? u : u + 1]?.id;
  dt([t], e, i ? { before: i } : {});
}
function Lf(t, l) {
  l ? E.picked.add(t) : E.picked.delete(t), G();
}

// screens/plan/parts.jsx
var pu = A(x(), 1);
function Na(t, l, e, a) {
  let n = e.filter(Boolean).map(([u, i, c]) => ({ label: u, "data-f": c, run: () => {
    i(), G();
  } }));
  return a ? /* @__PURE__ */ (0, pu.jsxs)(an, { label: l, items: n, className: "btn", "data-f": t, children: [
    a,
    /* @__PURE__ */ (0, pu.jsx)(Ia, {})
  ] }) : /* @__PURE__ */ (0, pu.jsx)(an, { label: l, items: n, "data-f": t });
}
var oe = ({ into: t, name: l, f: e, rows: a, onWords: n, ...u }) => /* @__PURE__ */ (0, pu.jsx)(zi, { rows: a, "data-f": e, value: t[l], onChange: (i) => {
  t[l] = i, n ? n() : G();
}, ...u }), Ar = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as Me from "../live-rules.js";
var M = A(x(), 1), b2 = (t) => (l) => {
  l.dataTransfer.setData("text/plain", `ticket:${t}`), l.dataTransfer.effectAllowed = "move";
}, Dr = (t) => {
  let [l, e] = String(t.dataTransfer.getData("text/plain")).split(":");
  return l === "ticket" ? e : "";
}, Bg = (t) => t?.querySelectorAll(".grip").forEach((l) => l.setAttribute("draggable", "true")), Cr = (t, l) => t.currentTarget.parentNode.classList[l ? "add" : "remove"]("drop-here"), Ug = (t) => ({ picked: E.picked.has(t.id), onPick: (l) => Lf(t.id, l), pickLabel: `Select ${t.title}` });
function Rg({ t, list: l }) {
  let e = l === "backlog" ? null : Tt().builds.find((u) => u.id === l), a = [...fe().map((u) => [u.name, () => dt([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => dt([t.id], "new"), `add:${t.id}:new`]], n = !e && !E.selecting && !t.minutes && (fe().length ? Na(`add:${t.id}`, `Add ${t.title} to a build`, a, "Add to\u2026") : /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `start:${t.id}`, onClick: () => dt([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, M.jsx)(
    ie,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, M.jsx)(sa, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [Me.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? Me.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && Ug(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? Lf(t.id, !E.picked.has(t.id)) : fn(t.id);
      },
      draggable: !0,
      onDragStart: b2(t.id),
      onDragOver: (u) => {
        u.preventDefault(), Cr(u, !0);
      },
      onDragLeave: (u) => Cr(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), Cr(u, !1);
        let i = Dr(u);
        i && i !== t.id && dt([i], l, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), Hi(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var S2 = { merged: /* @__PURE__ */ (0, M.jsx)(sa, { state: "done" }), building: /* @__PURE__ */ (0, M.jsx)(Fa, {}), held: /* @__PURE__ */ (0, M.jsx)(Pa, {}) };
function Hg({ t, b: l }) {
  return /* @__PURE__ */ (0, M.jsx)(
    ie,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, M.jsx)(sa, { state: "paused" }) : S2[t.state] || /* @__PURE__ */ (0, M.jsx)(sa, { state: "todo" }),
      why: [Me.state(t, l), Me.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && fn(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && Ug(t),
      current: E.open === t.id,
      onOpen: () => fn(t.id)
    }
  );
}
var qg = ({ t }) => !t.tried && /* @__PURE__ */ (0, M.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `right:${t.id}`, onClick: () => ut("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `wrong:${t.id}`, onClick: () => ut("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), xg = (t) => (l, e, a) => () => {
  E.edit = { ticket: t.id, mode: l, name: e, text: a, was: { title: t.title, text: t.text } }, G();
}, Yg = (t) => Object.entries(Me.LABELS).filter(([l]) => l !== t.type).map(([l, e]) => [`Label: ${e}`, () => ut("live_edit", { ticket: t.id, label: l }), `lb:${l}`]);
function T2(t, l, e) {
  let a = gu(l), n = a.findIndex((d) => d.id === t.id), u = e ? a.slice(n).map((d) => d.id) : [], i = fe().filter((d) => d.id !== l), c = e && Tt().builds.at(-1) === e, f = [
    ...i.map((d) => [d.name, () => dt([t.id], d.id), `to:${d.id}`]),
    e && c && a.length > 1 && ["A follow-up build", () => dt([t.id], "new", { after: l }), "tonext"],
    !e && ["A new build", () => dt([t.id], "new"), "tonew"],
    e && ["Backlog", () => dt([t.id], "backlog", { top: !0 }), "toback"]
  ], o = xg(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => dt([t.id], l, { top: !0 }), "top"],
      n > 0 && ["Move up", () => Hi(t.id, -1), "up"],
      n < a.length - 1 && ["Move down", () => Hi(t.id, 1), "down"],
      ["Split in two", o("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      e && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => dt(u, "new", { after: l }), "here"],
      ...Yg(t),
      ["Drop", () => ut("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `editw:${t.id}`, onClick: o("edit", t.title, t.text), children: "Edit" }),
      Na(`v:${t.id}`, `Move ${t.title}`, f, e ? "Move" : "Add to")
    ] })
  };
}
function N2(t, l) {
  let e = xg(t), a = t.held && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
      a,
      /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, M.jsx)(qg, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        a,
        /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => vu({ task: t.task }, t.paused), "pause"],
        ["Edit words", e("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `stop:${t.id}`, onClick: () => ut("live_stop", { build: l.id, ticket: t.id }), children: `Stop and move to ${l.follow}` })
    };
  let n = [
    ...fe().filter((c) => c.id !== l.id).map((c) => [c.name, () => dt([t.id], c.id), `to:${c.id}`]),
    ["A follow-up build", () => dt([t.id], "new", { after: l.id }), "tonext"],
    ["Backlog", () => dt([t.id], "backlog", { top: !0 }), "toback"]
  ], u = l.tickets.findIndex((c) => c.id === t.id), i = l.tickets.slice(u).filter((c) => ["waiting", "new", "held"].includes(c.state)).map((c) => c.id);
  return {
    words: a,
    more: [
      ["Split in two", e("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => dt(i, "new", { after: l.id }), "here"],
      ...Yg(t),
      ["Drop", () => ut("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `editw:${t.id}`, onClick: e("edit", t.title, t.text), children: "Edit" }),
      Na(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function Mr(t) {
  let l = Tt();
  for (let a of l.running || []) {
    let n = a.tickets.find((u) => u.id === t);
    if (n) return { t: n, running: a, where: a.name };
  }
  for (let a of l.builds) {
    let n = a.tickets.find((u) => u.id === t);
    if (n) return { t: n, build: a, key: a.id, where: a.name };
  }
  let e = l.backlog.find((a) => a.id === t);
  if (e) return { t: e, key: "backlog", where: "Backlog" };
  for (let a of l.finished || []) {
    let n = a.tickets.find((u) => u.id === t);
    if (n) return { t: n, finished: a, where: a.name };
  }
  return null;
}
function kg({ found: t, project: l, talk: e }) {
  let { t: a, running: n, build: u, key: i, finished: c } = t, f = E.edit?.ticket === a.id, o = c ? { words: /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: Me.state({ ...a, state: "merged" }, c) }), more: [], acts: a.tried ? null : /* @__PURE__ */ (0, M.jsx)(qg, { t: a }) } : n ? N2(a, n) : T2(a, i, u);
  return /* @__PURE__ */ (0, M.jsx)(
    ne,
    {
      title: a.title,
      onClose: De,
      actions: !f && o.more.some(Boolean) ? Na(`m:${a.id}`, `More for ${a.title}`, o.more) : null,
      foot: !f && /* @__PURE__ */ (0, M.jsxs)("div", { className: "acts", children: [
        o.acts,
        /* @__PURE__ */ (0, M.jsx)(C, { variant: "quiet", "data-f": "talkpane", onClick: e, children: "Talk to the lead" })
      ] }),
      children: /* @__PURE__ */ (0, M.jsxs)("div", { className: "reading", children: [
        /* @__PURE__ */ (0, M.jsxs)("p", { className: "meta", children: [
          l,
          " \xB7 ",
          t.where
        ] }),
        f ? /* @__PURE__ */ (0, M.jsx)(E2, { t: a }) : /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
          /* @__PURE__ */ (0, M.jsx)("p", { children: a.text || "No words yet." }),
          o.words
        ] })
      ] })
    }
  );
}
function E2({ t }) {
  let l = E.edit.mode === "split", e = E.edit;
  return /* @__PURE__ */ (0, M.jsxs)("form", { className: "lp-more", onSubmit: async (n) => {
    n.preventDefault();
    let u = e.name.trim(), i = e.text.trim();
    if (!u || l && !i) {
      E.receipt = { words: l ? "Both parts need a title." : "A ticket needs a title.", bad: !0 }, G();
      return;
    }
    let c = l ? null : { ...u !== e.was.title && { title: u }, ...i !== e.was.text.trim() && { text: i } };
    if (c && !Object.keys(c).length) {
      E.edit = null, G();
      return;
    }
    await ut(l ? "live_split" : "live_edit", { ticket: t.id, ...l ? { first: u, second: i } : c }) && (E.edit = null, G());
  }, children: [
    /* @__PURE__ */ (0, M.jsxs)("label", { children: [
      /* @__PURE__ */ (0, M.jsx)("span", { className: "muted", children: l ? "First part" : "Title" }),
      /* @__PURE__ */ (0, M.jsx)(oe, { into: e, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, M.jsxs)("label", { children: [
      /* @__PURE__ */ (0, M.jsx)("span", { className: "muted", children: l ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, M.jsx)(oe, { into: e, name: "text", f: "edit:text", rows: l ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, M.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, M.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": "editok", variant: "go", type: "submit", children: l ? "Split" : "Save" }),
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, G();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var T = A(x(), 1);
function Br({ tickets: t, list: l, none: e }) {
  return /* @__PURE__ */ (0, T.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      ref: Bg,
      onDragOver: (a) => a.preventDefault(),
      onDragStart: (a) => {
        if (!a.target.classList?.contains("grip")) return;
        let n = a.target.closest("[data-row]");
        a.dataTransfer.setData("text/plain", `ticket:${n.dataset.row}`), a.dataTransfer.effectAllowed = "move", a.dataTransfer.setDragImage?.(n, 0, 0);
      },
      onDrop: (a) => {
        a.preventDefault();
        let n = Dr(a), u = a.target.closest?.("[data-row]")?.dataset.row;
        n && n !== u && dt([n], l, u ? { before: u } : {});
      },
      children: t.length ? t.map((a) => /* @__PURE__ */ (0, T.jsx)(Rg, { t: a, list: l }, a.id)) : /* @__PURE__ */ (0, T.jsx)("li", { className: "muted", children: e })
    }
  );
}
var qi = () => {
  E.panel = null, G();
}, jg = (t) => /* @__PURE__ */ (0, T.jsx)(C, { "data-f": t, variant: "quiet", onClick: qi, children: "Keep it as it is" }), Xg = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([l, e]) => /* @__PURE__ */ (0, T.jsx)(da, { radio: !0, name: "lp-to", "data-f": `to:${l}`, checked: E.panel.to === l, onChange: () => {
  E.panel.to = l, G();
}, children: e }, l));
function O2({ b: t }) {
  let l = E.panel, e = yt.plural(t.tickets.length);
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: `Nothing has merged. ${e} not started.` }),
    /* @__PURE__ */ (0, T.jsxs)("div", { children: [
      /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: `What's left, ${e}, goes` }),
      Xg("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await ut("live_cancel", { build: t.id, to: l.to }) && qi();
      }, children: "Cancel the build" }),
      jg("keepit")
    ] })
  ] });
}
function _2({ b: t }) {
  let l = E.panel, e = (i) => t.tickets.filter((c) => c.state === i).length, a = e("merged"), n = e("building"), u = t.tickets.length - a - n;
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: a ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: [a ? `${yt.plural(a)} merged, and stay merged.` : "Nothing has merged.", n ? `${yt.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${yt.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, T.jsxs)("div", { children: [
      /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: `What's left, ${yt.plural(n + u)}, goes` }),
      Xg(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await ut("live_finish", { build: t.id, to: l.to }) && qi();
      }, children: a ? "Finish here" : "Cancel the build" }),
      jg("keepit")
    ] })
  ] });
}
function A2({ b: t }) {
  let l = E.edit;
  return /* @__PURE__ */ (0, T.jsxs)(ce, { onSubmit: async (e) => {
    e.preventDefault(), await ut("live_rename", { build: t.id, name: l.name, outcome: l.outcome }) && (E.edit = null, G());
  }, children: [
    /* @__PURE__ */ (0, T.jsx)(oe, { into: l, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, T.jsx)(oe, { into: l, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, G();
      }, children: "Not now" })
    ] })
  ] });
}
function Qg({ b: t }) {
  let l = Tt().backlog, e = t.review ? t.review.look : t.look;
  if (!l.length || e === "looking" || e === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, T.jsx)(Ut, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, G();
  }, children: "+ Add from the backlog" }) });
  let a = E.picking.ids;
  return /* @__PURE__ */ (0, T.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, T.jsx)("ul", { children: l.map((n) => /* @__PURE__ */ (0, T.jsx)("li", { children: /* @__PURE__ */ (0, T.jsxs)(da, { "data-f": `p:${n.id}`, checked: a.has(n.id), onChange: (u) => {
      u ? a.add(n.id) : a.delete(n.id), G();
    }, children: [
      /* @__PURE__ */ (0, T.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, T.jsxs)("span", { className: "muted", children: [
        " ",
        yt.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = l.filter((u) => a.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? dt(n, t.id) : G();
      }, children: a.size ? `Add ${a.size}` : "Add" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, G();
      }, children: "Not now" })
    ] })
  ] });
}
function Vg(t, l) {
  let e = !l && !Tt().running?.length, a = () => ut("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `start:${t.id}`, variant: e ? "needs" : void 0, onClick: () => ut("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `review:${t.id}`, variant: "go", onClick: a, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `plan:${t.id}`, variant: "needs", onClick: a, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `retry:${t.id}`, onClick: a, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", G(), Ar(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function Zg({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, T.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (l) => {
    l.preventDefault();
    let e = E.words.trim();
    if (!e) {
      Ar(`reply:${t.id}`)?.focus();
      return;
    }
    await ut("live_answer", { build: t.id, words: e }) && (E.answering = null, E.words = "", G());
  }, children: [
    /* @__PURE__ */ (0, T.jsx)(oe, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var Kg = (t) => () => {
  let l = At.kept.design_sets.get(t.design.set);
  l && z2(l, t.design.key);
}, Jg = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], C2 = (t, l) => /* @__PURE__ */ (0, T.jsx)(Ut, { "data-f": l, onClick: () => {
  location.hash = Gg(t);
}, children: "Open its chat" }), D2 = "The design is being changed. This build waits for your sign-off.", $g = (t) => t.redesign && /* @__PURE__ */ (0, T.jsxs)("p", { className: "muted", children: [
  D2,
  " ",
  C2(t.design_chat, `signat:${t.id}`)
] });
function Wg({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let l = fe().filter((e) => e.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: yt.redesign(l) }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `redo:${t.id}`, onClick: async () => {
        await ut("live_redesign", { build: t.id }) && qi();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: qi, children: "Keep the design" })
    ] })
  ] });
}
function M2({ b: t }) {
  if (!t.gone?.length) return null;
  let l = yt.without(t), e = t.gone.length === 1 && Tt().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((c) => c.id === t.gone[0].id)), a = async (u) => {
    await ut("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, G());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, T.jsx)(Oe, {}),
      " ",
      l.asks
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: l.agreed }),
    t.without && /* @__PURE__ */ (0, T.jsxs)("p", { children: [
      /* @__PURE__ */ (0, T.jsx)("b", { children: "Recommended: change the outcome " }),
      `to \u201C${t.without.replace(/\.$/, "")}\u201D${e ? `, and build ${t.gone[0].title} next.` : "."}`
    ] }),
    n ? /* @__PURE__ */ (0, T.jsxs)("form", { onSubmit: (u) => {
      u.preventDefault(), a(n.outcome);
    }, children: [
      /* @__PURE__ */ (0, T.jsx)(oe, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, G();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? a(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, G());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `putback:${t.id}`, onClick: () => ut("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => Lg(pl, At), children: "Talk about it" })
    ] })
  ] });
}
function B2({ b: t }) {
  if (!t.ask) return null;
  let l = t.tickets.filter((a) => a.state === "held"), e = Tt().builds[0];
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, T.jsx)(Oe, {}),
      " ",
      `${t.name} takes ${yt.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: `${yt.plural(l.length)} more than you agreed to: ${l.map((a) => a.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => ut("live_keep", { build: t.id }), children: `Keep, about ${yt.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `putnext:${t.id}`, onClick: () => dt(l.map((a) => a.id), e ? e.id : "new", e ? { top: !0 } : { after: t.id }), children: e ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => Lg(pl, At), children: "Talk about it" })
    ] })
  ] });
}
var U2 = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, T.jsx)(Oe, {});
function Fg({ b: t, index: l }) {
  let e = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, T.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "section-head", children: [
      !e && /* @__PURE__ */ (0, T.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, T.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, T.jsx)(U2, { b: t }),
        " ",
        yt.status(t, l, w2)
      ] }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, T.jsx)(Ut, { "data-f": `design:${t.id}`, onClick: Kg(t), children: "Design" }),
        !t.redesign && Vg(t, l),
        Na(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          Jg(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    e ? /* @__PURE__ */ (0, T.jsx)(A2, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: yt.reason(t) }),
    $g(t),
    /* @__PURE__ */ (0, T.jsx)(Zg, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(Wg, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, T.jsx)(O2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(Br, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, T.jsx)(Qg, { b: t })
  ] });
}
var Ur = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `review:${t.id}`, variant: "go", onClick: () => ut("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function Ig({ b: t }) {
  let l = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, e = t.tickets.some((a) => a.state === "merged");
  return /* @__PURE__ */ (0, T.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, T.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, T.jsx)("span", { className: "lp-count", children: yt.running(t) }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `restart:${t.id}`, onClick: () => ut("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        Ur(t) || ["question", "plan", "failed"].includes(l.look) && Vg(l, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `pause:${t.id}`, onClick: () => vu({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        Na(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => vu({ stream: t.stream }, t.paused), `pause:${t.id}`],
          At.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = Gg(At.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", Kg(t), `open:${t.id}`],
          Jg(t),
          [e ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    l.why && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: yt.reason(l) }),
    $g(t),
    /* @__PURE__ */ (0, T.jsx)(Zg, { b: l }),
    /* @__PURE__ */ (0, T.jsx)(Wg, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, T.jsx)(_2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(M2, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, T.jsx)(B2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((a) => /* @__PURE__ */ (0, T.jsx)(Hg, { t: a, b: t }, a.id)) }),
    /* @__PURE__ */ (0, T.jsx)(Qg, { b: t })
  ] });
}

// screens/plan/screen.jsx
var O = A(x(), 1);
function H2({ project: t }) {
  let l = (0, Pg.useReducer)((a) => a + 1, 0)[1], e = wr(t);
  return /* @__PURE__ */ (0, O.jsxs)("form", { className: "lp-adder", onSubmit: async (a) => {
    a.preventDefault();
    let n = e.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await ut("live_add", { title: n, ...e.label && { label: e.label } }) && (Or(t), G());
  }, children: [
    /* @__PURE__ */ (0, O.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, O.jsx)(oe, { into: e, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: l }),
      /* @__PURE__ */ (0, O.jsx)(C, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, O.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !e.title, children: Object.entries(Ea.LABELS).map(([a, n]) => /* @__PURE__ */ (0, O.jsx)(C, { "data-f": `new:${a}`, "aria-pressed": e.label === a, onClick: () => {
      e.label = e.label === a ? "" : a, G();
    }, children: n }, a)) })
  ] });
}
function q2() {
  let t = Tt()?.builds ? Ri().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], l = t.map((n) => n.id), e = l.length ? yu(l[0]) : "", a = !e || e === "backlog" ? [] : gu(e).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, O.jsx)(dr, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
    /* @__PURE__ */ (0, O.jsx)(C, { "data-f": "selnew", variant: "go", onClick: () => dt(l, "new", e === "backlog" ? {} : { after: e }), children: e === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    fe().filter((n) => l.some((u) => yu(u) !== n.id)).map((n) => /* @__PURE__ */ (0, O.jsx)(C, { "data-f": `sel-to:${n.id}`, onClick: () => dt(l, n.id), children: `To ${n.name}` }, n.id)),
    l.some((n) => yu(n) !== "backlog") && /* @__PURE__ */ (0, O.jsx)(C, { "data-f": "selback", onClick: () => dt(l, "backlog", { top: !0 }), children: "To backlog" }),
    a.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "selallnew", onClick: () => {
      a.forEach((n) => E.picked.add(n.id)), G();
    }, children: `Select all ${a.length} new features` }),
    /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), G();
    }, children: "Clear" })
  ] }) });
}
function x2({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, O.jsx)("section", { className: "group", children: t.map((l) => /* @__PURE__ */ (0, O.jsxs)("div", { "data-build": l.id, children: [
    /* @__PURE__ */ (0, O.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${l.id}`, "aria-expanded": E.shown === l.id, onClick: () => {
      E.shown = E.shown === l.id ? "" : l.id, G();
    }, children: `${l.name}, finished. ${l.note}` }),
    E.shown === l.id && /* @__PURE__ */ (0, O.jsx)("ul", { children: l.tickets.map((e) => /* @__PURE__ */ (0, O.jsx)(ie, { id: e.id, name: e.title, "data-f": `t:${e.id}`, mark: /* @__PURE__ */ (0, O.jsx)(sa, { state: "done" }), why: Ea.state({ ...e, state: "merged" }, l), tone: "muted", current: E.open === e.id, onOpen: () => fn(e.id) }, e.id)) })
  ] }, l.id)) }) : null;
}
function Y2() {
  let t = Tt(), l = t.running || [], e = t.finished || [];
  return !t.builds.length && !l.length && !t.backlog.length && !t.dropped.length && !e.length ? /* @__PURE__ */ (0, O.jsx)(sr, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
    l.map((a) => /* @__PURE__ */ (0, O.jsx)(Ig, { b: a }, `running-${a.id}`)),
    t.builds.map((a, n) => /* @__PURE__ */ (0, O.jsx)(Fg, { b: a, index: n }, `build-${a.id}`)),
    /* @__PURE__ */ (0, O.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, O.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, O.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, O.jsx)("span", { className: "lp-count", children: `${Ea.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, O.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, O.jsx)(Br, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, O.jsx)(x2, { done: e }, "finished"),
    t.dropped.length > 0 && /* @__PURE__ */ (0, O.jsxs)("section", { className: "group", children: [
      /* @__PURE__ */ (0, O.jsx)("button", { type: "button", className: "group-head", "data-f": "dropped", "aria-expanded": E.dropped, onClick: () => {
        E.dropped = !E.dropped, G();
      }, children: `Dropped, ${t.dropped.length}` }),
      E.dropped && /* @__PURE__ */ (0, O.jsx)("ul", { children: t.dropped.map((a) => /* @__PURE__ */ (0, O.jsxs)("li", { className: "lp-dropped", children: [
        /* @__PURE__ */ (0, O.jsx)("span", { children: a.title }),
        /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": `back:${a.id}`, onClick: () => ut("live_put_back", { ticket: a.id }), children: "Put back" })
      ] }, a.id)) })
    ] }, "dropped")
  ] });
}
function k2() {
  let t = Tt(), l = Ea.waiting(t.builds, t.running || []);
  return l.length ? /* @__PURE__ */ (0, O.jsxs)(C, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % l.length, G(), document.getElementById("screens")?.querySelector(`[data-build="${l[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, O.jsx)(Oe, {}),
    ` ${l.length} ${l.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function L2({ project: t, name: l, needs: e }) {
  if (!nn()) return /* @__PURE__ */ (0, O.jsx)("h1", { children: l });
  let a = [...At.kept.projects.values()].map((n) => ({
    label: n.name,
    href: hu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: e(n.id) ? /* @__PURE__ */ (0, O.jsx)(Oe, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, O.jsx)("h1", { children: /* @__PURE__ */ (0, O.jsxs)(an, { label: `Project: ${l}`, items: a, className: "lp-pick", "data-f": "pick", children: [
    l,
    /* @__PURE__ */ (0, O.jsx)(Ia, {})
  ] }) });
}
function tp({ project: t, needs: l }) {
  let e = At.kept.projects.get(t)?.name || "", a = Tt(), n = E.receipt, u = !!a?.builds, i = () => R2(t, At), c = u && E.open ? Mr(E.open) : null;
  return u && E.open && !c && queueMicrotask(() => {
    E.open && Tt()?.builds && !Mr(E.open) && De();
  }), /* @__PURE__ */ (0, O.jsxs)(
    ln,
    {
      name: `plan:${t}`,
      side: ra,
      bar: cu,
      kind: "ticket",
      head: /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
        /* @__PURE__ */ (0, O.jsx)(L2, { project: t, name: e, needs: l }),
        /* @__PURE__ */ (0, O.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, O.jsx)("span", { className: "spacer" }),
        u && (a.builds.length > 0 || a.backlog.length > 0) && /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), G();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, O.jsx)(k2, {}),
        /* @__PURE__ */ (0, O.jsx)(C, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: nn() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (At.down || n) && /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
        ma(At),
        n && /* @__PURE__ */ (0, O.jsxs)(Oi, { action: n.press ? /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "undo", onClick: () => ut("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, O.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, O.jsx)("span", { children: n.words }),
          n.joined && Ur(a?.running?.find((f) => f.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, O.jsx)(q2, {}),
      opened: c ? /* @__PURE__ */ (0, O.jsx)(kg, { found: c, project: e, talk: i }, c.t.id) : null,
      children: [
        a?.problem && /* @__PURE__ */ (0, O.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, O.jsxs)("span", { children: [
          a.problem,
          " ",
          /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "again", onClick: () => {
            Ta(t), G();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
          /* @__PURE__ */ (0, O.jsx)(H2, { project: t }),
          /* @__PURE__ */ (0, O.jsx)(Y2, {})
        ] }) : !a && /* @__PURE__ */ (0, O.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/index.jsx
var Su = A(x(), 1), G2 = ["decided", "health", "new", "plan"], a3 = Sr, n3 = Ta, bu = null, Gf = null, xi = "";
function u3(t, l, e) {
  let a = G2.includes(l.view) ? l.view : "";
  if (bu || (bu = document.getElementById("screens")), a !== xi && (xi === "plan" && (Er(), document.body.classList.remove("selecting")), xi === "decided" && gg(), xi === "new" && Dg(), xi = a), bu.hidden = !a, !a && !Gf) return;
  Gf || (Gf = (0, ep.createRoot)(bu)), a === "plan" && zr(t, l.project, l.open);
  let n = a && /* @__PURE__ */ (0, Su.jsx)("div", { className: "app", children: a === "plan" ? /* @__PURE__ */ (0, Su.jsx)(tp, { project: l.project, needs: e.needs }) : a === "health" ? /* @__PURE__ */ (0, Su.jsx)(Ng, { context: t, at: l, back: e.back }) : a === "decided" ? /* @__PURE__ */ (0, Su.jsx)(pg, { context: t, at: l }) : /* @__PURE__ */ (0, Su.jsx)(Cg, { context: t, back: e.newBack }) });
  globalThis.redraw.around(bu, () => (0, lp.flushSync)(() => Gf.render(n || null)));
}
function i3(t, l) {
  let { ui: e } = _r;
  if (l.view === "plan") {
    if (e.edit || e.panel || e.picking || e.answering) e.edit = e.panel = e.picking = e.answering = null;
    else if (e.open) {
      De();
      return;
    } else if (e.picked.size) e.picked.clear();
    else return;
    t.draw();
    return;
  }
  bu?.querySelector(".pane .head .back")?.click?.();
}
export {
  G2 as VIEWS,
  u3 as draw,
  i3 as escape,
  a3 as focusNew,
  n3 as stale
};
/*! Bundled license information:

react/cjs/react.production.js:
  (**
   * @license React
   * react.production.js
   *
   * Copyright (c) Meta Platforms, Inc. and affiliates.
   *
   * This source code is licensed under the MIT license found in the
   * LICENSE file in the root directory of this source tree.
   *)

react-dom/cjs/react-dom.production.js:
  (**
   * @license React
   * react-dom.production.js
   *
   * Copyright (c) Meta Platforms, Inc. and affiliates.
   *
   * This source code is licensed under the MIT license found in the
   * LICENSE file in the root directory of this source tree.
   *)

scheduler/cjs/scheduler.production.js:
  (**
   * @license React
   * scheduler.production.js
   *
   * Copyright (c) Meta Platforms, Inc. and affiliates.
   *
   * This source code is licensed under the MIT license found in the
   * LICENSE file in the root directory of this source tree.
   *)

react-dom/cjs/react-dom-client.production.js:
  (**
   * @license React
   * react-dom-client.production.js
   *
   * Copyright (c) Meta Platforms, Inc. and affiliates.
   *
   * This source code is licensed under the MIT license found in the
   * LICENSE file in the root directory of this source tree.
   *)

react/cjs/react-jsx-runtime.production.js:
  (**
   * @license React
   * react-jsx-runtime.production.js
   *
   * Copyright (c) Meta Platforms, Inc. and affiliates.
   *
   * This source code is licensed under the MIT license found in the
   * LICENSE file in the root directory of this source tree.
   *)
*/
