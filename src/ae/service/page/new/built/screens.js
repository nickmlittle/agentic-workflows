var bb = Object.create;
var Fs = Object.defineProperty;
var Nb = Object.getOwnPropertyDescriptor;
var Sb = Object.getOwnPropertyNames;
var wb = Object.getPrototypeOf, Tb = Object.prototype.hasOwnProperty;
var Aa = (t, e) => () => {
  try {
    return e || t((e = { exports: {} }).exports, e), e.exports;
  } catch (a) {
    throw e = 0, a;
  }
}, Eb = (t, e) => {
  for (var a in e)
    Fs(t, a, { get: e[a], enumerable: !0 });
}, zb = (t, e, a, l) => {
  if (e && typeof e == "object" || typeof e == "function")
    for (let n of Sb(e))
      !Tb.call(t, n) && n !== a && Fs(t, n, { get: () => e[n], enumerable: !(l = Nb(e, n)) || l.enumerable });
  return t;
};
var O = (t, e, a) => (a = t != null ? bb(wb(t)) : {}, zb(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  e || !t || !t.__esModule ? Fs(a, "default", { value: t, enumerable: !0 }) : a,
  t
));

// node_modules/react/cjs/react.production.js
var Th = Aa((V) => {
  "use strict";
  var tf = /* @__PURE__ */ Symbol.for("react.transitional.element"), kb = /* @__PURE__ */ Symbol.for("react.portal"), Ob = /* @__PURE__ */ Symbol.for("react.fragment"), Cb = /* @__PURE__ */ Symbol.for("react.strict_mode"), _b = /* @__PURE__ */ Symbol.for("react.profiler"), Ab = /* @__PURE__ */ Symbol.for("react.consumer"), Mb = /* @__PURE__ */ Symbol.for("react.context"), Db = /* @__PURE__ */ Symbol.for("react.forward_ref"), Bb = /* @__PURE__ */ Symbol.for("react.suspense"), Rb = /* @__PURE__ */ Symbol.for("react.memo"), ph = /* @__PURE__ */ Symbol.for("react.lazy"), Ub = /* @__PURE__ */ Symbol.for("react.activity"), Hb = /* @__PURE__ */ Symbol.for("react.view_transition"), rh = Symbol.iterator;
  function xb(t) {
    return t === null || typeof t != "object" ? null : (t = rh && t[rh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var vh = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, gh = Object.assign, yh = {};
  function Fn(t, e, a) {
    this.props = t, this.context = e, this.refs = yh, this.updater = a || vh;
  }
  Fn.prototype.isReactComponent = {};
  Fn.prototype.setState = function(t, e) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, e, "setState");
  };
  Fn.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function bh() {
  }
  bh.prototype = Fn.prototype;
  function ef(t, e, a) {
    this.props = t, this.context = e, this.refs = yh, this.updater = a || vh;
  }
  var af = ef.prototype = new bh();
  af.constructor = ef;
  gh(af, Fn.prototype);
  af.isPureReactComponent = !0;
  var dh = Array.isArray;
  function Ps() {
  }
  var wt = { H: null, A: null, T: null, S: null }, Nh = Object.prototype.hasOwnProperty;
  function lf(t, e, a) {
    var l = a.ref;
    return {
      $$typeof: tf,
      type: t,
      key: e,
      ref: l !== void 0 ? l : null,
      props: a
    };
  }
  function qb(t, e) {
    return lf(t.type, e, t.props);
  }
  function nf(t) {
    return typeof t == "object" && t !== null && t.$$typeof === tf;
  }
  function Lb(t) {
    var e = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(a) {
      return e[a];
    });
  }
  var mh = /\/+/g;
  function Is(t, e) {
    return typeof t == "object" && t !== null && t.key != null ? Lb("" + t.key) : e.toString(36);
  }
  function jb(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(Ps, Ps) : (t.status = "pending", t.then(
          function(e) {
            t.status === "pending" && (t.status = "fulfilled", t.value = e);
          },
          function(e) {
            t.status === "pending" && (t.status = "rejected", t.reason = e);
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
  function Wn(t, e, a, l, n) {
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
            case tf:
            case kb:
              i = !0;
              break;
            case ph:
              return i = t._init, Wn(
                i(t._payload),
                e,
                a,
                l,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = l === "" ? "." + Is(t, 0) : l, dh(n) ? (a = "", i != null && (a = i.replace(mh, "$&/") + "/"), Wn(n, e, a, "", function(s) {
        return s;
      })) : n != null && (nf(n) && (n = qb(
        n,
        a + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          mh,
          "$&/"
        ) + "/") + i
      )), e.push(n)), 1;
    i = 0;
    var o = l === "" ? "." : l + ":";
    if (dh(t))
      for (var c = 0; c < t.length; c++)
        l = t[c], u = o + Is(l, c), i += Wn(
          l,
          e,
          a,
          u,
          n
        );
    else if (c = xb(t), typeof c == "function")
      for (t = c.call(t), c = 0; !(l = t.next()).done; )
        l = l.value, u = o + Is(l, c++), i += Wn(
          l,
          e,
          a,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return Wn(
          jb(t),
          e,
          a,
          l,
          n
        );
      throw e = String(t), Error(
        "Objects are not valid as a React child (found: " + (e === "[object Object]" ? "object with keys {" + Object.keys(t).join(", ") + "}" : e) + "). If you meant to render a collection of children, use an array instead."
      );
    }
    return i;
  }
  function Do(t, e, a) {
    if (t == null) return t;
    var l = [], n = 0;
    return Wn(t, l, "", "", function(u) {
      return e.call(a, u, n++);
    }), l;
  }
  function Yb(t) {
    if (t._status === -1) {
      var e = t._result, a = e();
      a.then(
        function(l) {
          (t._status === 0 || t._status === -1) && (t._status = 1, t._result = l, a.status === void 0 && (a.status = "fulfilled", a.value = l));
        },
        function(l) {
          (t._status === 0 || t._status === -1) && (t._status = 2, t._result = l, a.status === void 0 && (a.status = "rejected", a.reason = l));
        }
      ), t._status === -1 && (t._status = 0, t._result = a);
    }
    if (t._status === 1) return t._result.default;
    throw t._result;
  }
  var hh = typeof reportError == "function" ? reportError : function(t) {
    if (typeof window == "object" && typeof window.ErrorEvent == "function") {
      var e = new window.ErrorEvent("error", {
        bubbles: !0,
        cancelable: !0,
        message: typeof t == "object" && t !== null && typeof t.message == "string" ? String(t.message) : String(t),
        error: t
      });
      if (!window.dispatchEvent(e)) return;
    } else if (typeof process == "object" && typeof process.emit == "function") {
      process.emit("uncaughtException", t);
      return;
    }
    console.error(t);
  };
  function Sh(t) {
    var e = wt.T, a = {};
    a.types = e !== null ? e.types : null, wt.T = a;
    try {
      var l = t(), n = wt.S;
      n !== null && n(a, l), typeof l == "object" && l !== null && typeof l.then == "function" && l.then(Ps, hh);
    } catch (u) {
      hh(u);
    } finally {
      e !== null && a.types !== null && (e.types = a.types), wt.T = e;
    }
  }
  function wh(t) {
    var e = wt.T;
    if (e !== null) {
      var a = e.types;
      a === null ? e.types = [t] : a.indexOf(t) === -1 && a.push(t);
    } else Sh(wh.bind(null, t));
  }
  var Gb = {
    map: Do,
    forEach: function(t, e, a) {
      Do(
        t,
        function() {
          e.apply(this, arguments);
        },
        a
      );
    },
    count: function(t) {
      var e = 0;
      return Do(t, function() {
        e++;
      }), e;
    },
    toArray: function(t) {
      return Do(t, function(e) {
        return e;
      }) || [];
    },
    only: function(t) {
      if (!nf(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  V.Activity = Ub;
  V.Children = Gb;
  V.Component = Fn;
  V.Fragment = Ob;
  V.Profiler = _b;
  V.PureComponent = ef;
  V.StrictMode = Cb;
  V.Suspense = Bb;
  V.ViewTransition = Hb;
  V.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = wt;
  V.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return wt.H.useMemoCache(t);
    }
  };
  V.addTransitionType = wh;
  V.cache = function(t) {
    return function() {
      return t.apply(null, arguments);
    };
  };
  V.cacheSignal = function() {
    return null;
  };
  V.cloneElement = function(t, e, a) {
    if (t == null)
      throw Error(
        "The argument must be a React element, but you passed " + t + "."
      );
    var l = gh({}, t.props), n = t.key;
    if (e != null)
      for (u in e.key !== void 0 && (n = "" + e.key), e)
        !Nh.call(e, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && e.ref === void 0 || (l[u] = e[u]);
    var u = arguments.length - 2;
    if (u === 1) l.children = a;
    else if (1 < u) {
      for (var i = Array(u), o = 0; o < u; o++)
        i[o] = arguments[o + 2];
      l.children = i;
    }
    return lf(t.type, n, l);
  };
  V.createContext = function(t) {
    return t = {
      $$typeof: Mb,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: Ab,
      _context: t
    }, t;
  };
  V.createElement = function(t, e, a) {
    var l, n = {}, u = null;
    if (e != null)
      for (l in e.key !== void 0 && (u = "" + e.key), e)
        Nh.call(e, l) && l !== "key" && l !== "__self" && l !== "__source" && (n[l] = e[l]);
    var i = arguments.length - 2;
    if (i === 1) n.children = a;
    else if (1 < i) {
      for (var o = Array(i), c = 0; c < i; c++)
        o[c] = arguments[c + 2];
      n.children = o;
    }
    if (t && t.defaultProps)
      for (l in i = t.defaultProps, i)
        n[l] === void 0 && (n[l] = i[l]);
    return lf(t, u, n);
  };
  V.createRef = function() {
    return { current: null };
  };
  V.forwardRef = function(t) {
    return { $$typeof: Db, render: t };
  };
  V.isValidElement = nf;
  V.lazy = function(t) {
    return {
      $$typeof: ph,
      _payload: { _status: -1, _result: t },
      _init: Yb
    };
  };
  V.memo = function(t, e) {
    return {
      $$typeof: Rb,
      type: t,
      compare: e === void 0 ? null : e
    };
  };
  V.startTransition = Sh;
  V.unstable_useCacheRefresh = function() {
    return wt.H.useCacheRefresh();
  };
  V.use = function(t) {
    return wt.H.use(t);
  };
  V.useActionState = function(t, e, a) {
    return wt.H.useActionState(t, e, a);
  };
  V.useCallback = function(t, e) {
    return wt.H.useCallback(t, e);
  };
  V.useContext = function(t) {
    return wt.H.useContext(t);
  };
  V.useDebugValue = function() {
  };
  V.useDeferredValue = function(t, e) {
    return wt.H.useDeferredValue(t, e);
  };
  V.useEffect = function(t, e) {
    return wt.H.useEffect(t, e);
  };
  V.useEffectEvent = function(t) {
    return wt.H.useEffectEvent(t);
  };
  V.useId = function() {
    return wt.H.useId();
  };
  V.useImperativeHandle = function(t, e, a) {
    return wt.H.useImperativeHandle(t, e, a);
  };
  V.useInsertionEffect = function(t, e) {
    return wt.H.useInsertionEffect(t, e);
  };
  V.useLayoutEffect = function(t, e) {
    return wt.H.useLayoutEffect(t, e);
  };
  V.useMemo = function(t, e) {
    return wt.H.useMemo(t, e);
  };
  V.useOptimistic = function(t, e) {
    return wt.H.useOptimistic(t, e);
  };
  V.useReducer = function(t, e, a) {
    return wt.H.useReducer(t, e, a);
  };
  V.useRef = function(t) {
    return wt.H.useRef(t);
  };
  V.useState = function(t) {
    return wt.H.useState(t);
  };
  V.useSyncExternalStore = function(t, e, a) {
    return wt.H.useSyncExternalStore(
      t,
      e,
      a
    );
  };
  V.useTransition = function() {
    return wt.H.useTransition();
  };
  V.version = "19.3.1";
});

// node_modules/react/index.js
var jt = Aa((t3, Eh) => {
  "use strict";
  Eh.exports = Th();
});

// node_modules/react-dom/cjs/react-dom.production.js
var Oh = Aa((de) => {
  "use strict";
  var Qb = jt();
  function kh(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function Ol() {
  }
  var Se = {
    d: {
      f: Ol,
      r: function() {
        throw Error(kh(522));
      },
      D: Ol,
      C: Ol,
      L: Ol,
      m: Ol,
      X: Ol,
      S: Ol,
      M: Ol
    },
    p: 0,
    findDOMNode: null
  }, Xb = /* @__PURE__ */ Symbol.for("react.portal"), Vb = /* @__PURE__ */ Symbol.for("react.recoverable"), zh = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function Zb(t, e, a) {
    var l = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: Xb,
      key: l == null ? null : l === zh ? zh : "" + l,
      children: t,
      containerInfo: e,
      implementation: a
    };
  }
  var oi = Qb.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function Bo(t, e) {
    if (t === "font") return "";
    if (typeof e == "string")
      return e === "use-credentials" ? e : "";
  }
  de.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = Se;
  de.browser = function(t) {
    return { $$typeof: Vb, _reason: t };
  };
  de.createPortal = function(t, e) {
    var a = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!e || e.nodeType !== 1 && e.nodeType !== 9 && e.nodeType !== 11)
      throw Error(kh(299));
    return Zb(t, e, null, a);
  };
  de.flushSync = function(t) {
    var e = oi.T, a = Se.p;
    try {
      if (oi.T = null, Se.p = 2, t) return t();
    } finally {
      oi.T = e, Se.p = a, Se.d.f();
    }
  };
  de.preconnect = function(t, e) {
    typeof t == "string" && (e ? (e = e.crossOrigin, e = typeof e == "string" ? e === "use-credentials" ? e : "" : void 0) : e = null, Se.d.C(t, e));
  };
  de.prefetchDNS = function(t) {
    typeof t == "string" && Se.d.D(t);
  };
  de.preinit = function(t, e) {
    if (typeof t == "string" && e && typeof e.as == "string") {
      var a = e.as, l = Bo(a, e.crossOrigin), n = typeof e.integrity == "string" ? e.integrity : void 0, u = typeof e.fetchPriority == "string" ? e.fetchPriority : void 0;
      a === "style" ? Se.d.S(
        t,
        typeof e.precedence == "string" ? e.precedence : void 0,
        {
          crossOrigin: l,
          integrity: n,
          fetchPriority: u
        }
      ) : a === "script" && Se.d.X(t, {
        crossOrigin: l,
        integrity: n,
        fetchPriority: u,
        nonce: typeof e.nonce == "string" ? e.nonce : void 0
      });
    }
  };
  de.preinitModule = function(t, e) {
    if (typeof t == "string")
      if (typeof e == "object" && e !== null) {
        if (e.as == null || e.as === "script") {
          var a = Bo(
            e.as,
            e.crossOrigin
          );
          Se.d.M(t, {
            crossOrigin: a,
            integrity: typeof e.integrity == "string" ? e.integrity : void 0,
            nonce: typeof e.nonce == "string" ? e.nonce : void 0,
            fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
          });
        }
      } else e == null && Se.d.M(t);
  };
  de.preload = function(t, e) {
    if (typeof t == "string" && typeof e == "object" && e !== null && typeof e.as == "string") {
      var a = e.as, l = Bo(a, e.crossOrigin);
      Se.d.L(t, a, {
        crossOrigin: l,
        integrity: typeof e.integrity == "string" ? e.integrity : void 0,
        nonce: typeof e.nonce == "string" ? e.nonce : void 0,
        type: typeof e.type == "string" ? e.type : void 0,
        fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0,
        referrerPolicy: typeof e.referrerPolicy == "string" ? e.referrerPolicy : void 0,
        imageSrcSet: typeof e.imageSrcSet == "string" ? e.imageSrcSet : void 0,
        imageSizes: typeof e.imageSizes == "string" ? e.imageSizes : void 0,
        media: typeof e.media == "string" ? e.media : void 0
      });
    }
  };
  de.preloadModule = function(t, e) {
    if (typeof t == "string")
      if (e) {
        var a = Bo(e.as, e.crossOrigin);
        Se.d.m(t, {
          as: typeof e.as == "string" && e.as !== "script" ? e.as : void 0,
          crossOrigin: a,
          integrity: typeof e.integrity == "string" ? e.integrity : void 0,
          nonce: typeof e.nonce == "string" ? e.nonce : void 0,
          fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
        });
      } else Se.d.m(t);
  };
  de.requestFormReset = function(t) {
    Se.d.r(t);
  };
  de.unstable_batchedUpdates = function(t, e) {
    return t(e);
  };
  de.useFormState = function(t, e, a) {
    return oi.H.useFormState(t, e, a);
  };
  de.useFormStatus = function() {
    return oi.H.useHostTransitionStatus();
  };
  de.version = "19.3.1";
});

// node_modules/react-dom/index.js
var Ro = Aa((a3, _h) => {
  "use strict";
  function Ch() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Ch);
      } catch (t) {
        console.error(t);
      }
  }
  Ch(), _h.exports = Oh();
});

// node_modules/scheduler/cjs/scheduler.production.js
var Lh = Aa((_t) => {
  "use strict";
  function of(t, e) {
    var a = t.length;
    t.push(e);
    t: for (; 0 < a; ) {
      var l = a - 1 >>> 1, n = t[l];
      if (0 < Uo(n, e))
        t[l] = e, t[a] = n, a = l;
      else break t;
    }
  }
  function Ma(t) {
    return t.length === 0 ? null : t[0];
  }
  function xo(t) {
    if (t.length === 0) return null;
    var e = t[0], a = t.pop();
    if (a !== e) {
      t[0] = a;
      t: for (var l = 0, n = t.length, u = n >>> 1; l < u; ) {
        var i = 2 * (l + 1) - 1, o = t[i], c = i + 1, s = t[c];
        if (0 > Uo(o, a))
          c < n && 0 > Uo(s, o) ? (t[l] = s, t[c] = a, l = c) : (t[l] = o, t[i] = a, l = i);
        else if (c < n && 0 > Uo(s, a))
          t[l] = s, t[c] = a, l = c;
        else break t;
      }
    }
    return e;
  }
  function Uo(t, e) {
    var a = t.sortIndex - e.sortIndex;
    return a !== 0 ? a : t.id - e.id;
  }
  _t.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? (Ah = performance, _t.unstable_now = function() {
    return Ah.now();
  }) : (uf = Date, Mh = uf.now(), _t.unstable_now = function() {
    return uf.now() - Mh;
  });
  var Ah, uf, Mh, Pa = [], Cl = [], $b = 1, Pe = null, me = 3, cf = !1, ci = !1, si = !1, sf = !1, Rh = typeof setTimeout == "function" ? setTimeout : null, Uh = typeof clearTimeout == "function" ? clearTimeout : null, Dh = typeof setImmediate < "u" ? setImmediate : null;
  function Ho(t) {
    for (var e = Ma(Cl); e !== null; ) {
      if (e.callback === null) xo(Cl);
      else if (e.startTime <= t)
        xo(Cl), e.sortIndex = e.expirationTime, of(Pa, e);
      else break;
      e = Ma(Cl);
    }
  }
  function ff(t) {
    if (si = !1, Ho(t), !ci)
      if (Ma(Pa) !== null)
        ci = !0, In || (In = !0, ri());
      else {
        var e = Ma(Cl);
        e !== null && rf(ff, e.startTime - t);
      }
  }
  var In = !1, fi = -1, Hh = 5, xh = -1;
  function qh() {
    return sf ? !0 : !(_t.unstable_now() - xh < Hh);
  }
  function Bh() {
    if (sf = !1, In) {
      var t = _t.unstable_now();
      xh = t;
      var e = !0;
      try {
        t: {
          ci = !1, si && (si = !1, Uh(fi), fi = -1), cf = !0;
          var a = me;
          try {
            e: {
              for (Ho(t), Pe = Ma(Pa); Pe !== null && !(Pe.expirationTime > t && qh()); ) {
                var l = Pe.callback;
                if (typeof l == "function") {
                  Pe.callback = null, me = Pe.priorityLevel;
                  var n = l(
                    Pe.expirationTime <= t
                  );
                  if (t = _t.unstable_now(), typeof n == "function") {
                    Pe.callback = n, Ho(t), e = !0;
                    break e;
                  }
                  Pe === Ma(Pa) && xo(Pa), Ho(t);
                } else xo(Pa);
                Pe = Ma(Pa);
              }
              if (Pe !== null) e = !0;
              else {
                var u = Ma(Cl);
                u !== null && rf(
                  ff,
                  u.startTime - t
                ), e = !1;
              }
            }
            break t;
          } finally {
            Pe = null, me = a, cf = !1;
          }
          e = void 0;
        }
      } finally {
        e ? ri() : In = !1;
      }
    }
  }
  var ri;
  typeof Dh == "function" ? ri = function() {
    Dh(Bh);
  } : ri = function() {
    Rh(Bh, 0);
  };
  var l3, n3;
  function rf(t, e) {
    fi = Rh(function() {
      t(_t.unstable_now());
    }, e);
  }
  _t.unstable_IdlePriority = 5;
  _t.unstable_ImmediatePriority = 1;
  _t.unstable_LowPriority = 4;
  _t.unstable_NormalPriority = 3;
  _t.unstable_Profiling = null;
  _t.unstable_UserBlockingPriority = 2;
  _t.unstable_cancelCallback = function(t) {
    t.callback = null;
  };
  _t.unstable_forceFrameRate = function(t) {
    0 > t || 125 < t ? console.error(
      "forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"
    ) : Hh = 0 < t ? Math.floor(1e3 / t) : 5;
  };
  _t.unstable_getCurrentPriorityLevel = function() {
    return me;
  };
  _t.unstable_next = function(t) {
    switch (me) {
      case 1:
      case 2:
      case 3:
        var e = 3;
        break;
      default:
        e = me;
    }
    var a = me;
    me = e;
    try {
      return t();
    } finally {
      me = a;
    }
  };
  _t.unstable_requestPaint = function() {
    sf = !0;
  };
  _t.unstable_runWithPriority = function(t, e) {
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
    var a = me;
    me = t;
    try {
      return e();
    } finally {
      me = a;
    }
  };
  _t.unstable_scheduleCallback = function(t, e, a) {
    var l = _t.unstable_now();
    switch (typeof a == "object" && a !== null ? (a = a.delay, a = typeof a == "number" && 0 < a ? l + a : l) : a = l, t) {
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
    return n = a + n, t = {
      id: $b++,
      callback: e,
      priorityLevel: t,
      startTime: a,
      expirationTime: n,
      sortIndex: -1
    }, a > l ? (t.sortIndex = a, of(Cl, t), Ma(Pa) === null && t === Ma(Cl) && (si ? (Uh(fi), fi = -1) : si = !0, rf(ff, a - l))) : (t.sortIndex = n, of(Pa, t), ci || cf || (ci = !0, In || (In = !0, ri()))), t;
  };
  _t.unstable_shouldYield = qh;
  _t.unstable_wrapCallback = function(t) {
    var e = me;
    return function() {
      var a = me;
      me = e;
      try {
        return t.apply(this, arguments);
      } finally {
        me = a;
      }
    };
  };
});

// node_modules/scheduler/index.js
var Yh = Aa((i3, jh) => {
  "use strict";
  jh.exports = Lh();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var O0 = Aa((ys) => {
  "use strict";
  var Zt = Yh(), kv = jt(), Kb = Ro();
  function S(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function Ov(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function Ii(t) {
    for (var e = t, a = e; a && !a.alternate; )
      e = a, (e.flags & 4098) !== 0 && (t = e.return), a = e.return;
    for (; e.return; ) e = e.return;
    return e.tag === 3 ? t : null;
  }
  function Cv(t) {
    if (t.tag === 13) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function _v(t) {
    if (t.tag === 31) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Gh(t) {
    if (Ii(t) !== t)
      throw Error(S(188));
  }
  function Jb(t) {
    var e = t.alternate;
    if (!e) {
      if (e = Ii(t), e === null) throw Error(S(188));
      return e !== t ? null : t;
    }
    for (var a = t, l = e; ; ) {
      var n = a.return;
      if (n === null) break;
      var u = n.alternate;
      if (u === null) {
        if (l = n.return, l !== null) {
          a = l;
          continue;
        }
        break;
      }
      if (n.child === u.child) {
        for (u = n.child; u; ) {
          if (u === a) return Gh(n), t;
          if (u === l) return Gh(n), e;
          u = u.sibling;
        }
        throw Error(S(188));
      }
      if (a.return !== l.return) a = n, l = u;
      else {
        for (var i = !1, o = n.child; o; ) {
          if (o === a) {
            i = !0, a = n, l = u;
            break;
          }
          if (o === l) {
            i = !0, l = n, a = u;
            break;
          }
          o = o.sibling;
        }
        if (!i) {
          for (o = u.child; o; ) {
            if (o === a) {
              i = !0, a = u, l = n;
              break;
            }
            if (o === l) {
              i = !0, l = u, a = n;
              break;
            }
            o = o.sibling;
          }
          if (!i) throw Error(S(189));
        }
      }
      if (a.alternate !== l) throw Error(S(190));
    }
    if (a.tag !== 3) throw Error(S(188));
    return a.stateNode.current === a ? t : e;
  }
  function Av(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t;
    for (t = t.child; t !== null; ) {
      if (e = Av(t), e !== null) return e;
      t = t.sibling;
    }
    return null;
  }
  function Ue(t, e, a, l, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && a(t, l, n, u) || (t.tag !== 22 || t.memoizedState === null) && (e || t.tag !== 5 && t.tag !== 27) && Ue(
        t.child,
        e,
        a,
        l,
        n,
        u
      ))
        return !0;
      t = t.sibling;
    }
    return !1;
  }
  function xn(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function Qh(t) {
    var e = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (e = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return e;
  }
  function Mv(t) {
    var e = [null, null], a = xn(t);
    return a === null || Dv(
      e,
      t,
      a.child,
      { foundSelf: !1 }
    ), e;
  }
  function Dv(t, e, a, l) {
    for (; a !== null; ) {
      if (a === e) l.foundSelf = !0;
      else if (a.tag === 5 || a.tag === 27 || a.tag === 6) {
        if (l.foundSelf) return t[1] = a, !0;
        t[0] = a;
      } else if ((a.tag !== 22 || a.memoizedState === null) && Dv(
        t,
        e,
        a.child,
        l
      ))
        return !0;
      a = a.sibling;
    }
    return !1;
  }
  function Vt(t) {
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
  var uu = null, Qf = null;
  function Wb(t, e, a) {
    return t === a ? !0 : t === e ? (uu = t, !0) : !1;
  }
  function Fb(t, e, a) {
    return t === a ? (Qf = t, !1) : t === e ? (Qf !== null && (uu = t), !0) : !1;
  }
  function Xh(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function Xf(t, e, a) {
    for (var l = 0, n = t; n; n = a(n)) l++;
    n = 0;
    for (var u = e; u; u = a(u)) n++;
    for (; 0 < l - n; ) t = a(t), l--;
    for (; 0 < n - l; ) e = a(e), n--;
    for (; l--; ) {
      if (t === e || e !== null && t === e.alternate)
        return t;
      t = a(t), e = a(e);
    }
    return null;
  }
  var yt = Object.assign, Ib = /* @__PURE__ */ Symbol.for("react.element"), qo = /* @__PURE__ */ Symbol.for("react.transitional.element"), yi = /* @__PURE__ */ Symbol.for("react.portal"), iu = /* @__PURE__ */ Symbol.for("react.fragment"), Bv = /* @__PURE__ */ Symbol.for("react.strict_mode"), Vf = /* @__PURE__ */ Symbol.for("react.profiler"), Rv = /* @__PURE__ */ Symbol.for("react.consumer"), xa = /* @__PURE__ */ Symbol.for("react.context"), td = /* @__PURE__ */ Symbol.for("react.forward_ref"), Zf = /* @__PURE__ */ Symbol.for("react.suspense"), $f = /* @__PURE__ */ Symbol.for("react.suspense_list"), ed = /* @__PURE__ */ Symbol.for("react.memo"), Dl = /* @__PURE__ */ Symbol.for("react.lazy"), Kf = /* @__PURE__ */ Symbol.for("react.activity"), Pb = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), tN = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Jf = /* @__PURE__ */ Symbol.for("react.view_transition"), eN = /* @__PURE__ */ Symbol.for("react.recoverable"), Vh = Symbol.iterator;
  function di(t) {
    return t === null || typeof t != "object" ? null : (t = Vh && t[Vh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var aN = /* @__PURE__ */ Symbol.for("react.client.reference");
  function Wf(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === aN ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case iu:
        return "Fragment";
      case Vf:
        return "Profiler";
      case Bv:
        return "StrictMode";
      case Zf:
        return "Suspense";
      case $f:
        return "SuspenseList";
      case Kf:
        return "Activity";
      case Jf:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case yi:
          return "Portal";
        case xa:
          return t.displayName || "Context";
        case Rv:
          return (t._context.displayName || "Context") + ".Consumer";
        case td:
          var e = t.render;
          return t = t.displayName, t || (t = e.displayName || e.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case ed:
          return e = t.displayName || null, e !== null ? e : Wf(t.type) || "Memo";
        case Dl:
          e = t._payload, t = t._init;
          try {
            return Wf(t(e));
          } catch {
          }
      }
    return null;
  }
  var bi = Array.isArray, Q = kv.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, st = Kb.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, En = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, Ff = [], ou = -1;
  function Xa(t) {
    return { current: t };
  }
  function ue(t) {
    0 > ou || (t.current = Ff[ou], Ff[ou] = null, ou--);
  }
  function zt(t, e) {
    ou++, Ff[ou] = t.current, t.current = e;
  }
  var Ya = Xa(null), Hi = Xa(null), Yl = Xa(null), Ec = Xa(null);
  function zc(t, e) {
    switch (zt(Yl, e), zt(Hi, t), zt(Ya, null), e.nodeType) {
      case 9:
      case 11:
        t = (t = e.documentElement) && (t = t.namespaceURI) ? uv(t) : 0;
        break;
      default:
        if (t = e.tagName, e = e.namespaceURI)
          e = uv(e), t = a0(e, t);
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
    ue(Ya), zt(Ya, t);
  }
  function Ou() {
    ue(Ya), ue(Hi), ue(Yl);
  }
  function If(t) {
    var e = t.memoizedState;
    e !== null && (xu._currentValue = e.memoizedState, zt(Ec, t)), e = Ya.current;
    var a = a0(e, t.type);
    e !== a && (zt(Hi, t), zt(Ya, a));
  }
  function kc(t) {
    Hi.current === t && (ue(Ya), ue(Hi)), Ec.current === t && (ue(Ec), xu._currentValue = En);
  }
  var df, Zh;
  function Al(t) {
    if (df === void 0)
      try {
        throw Error();
      } catch (a) {
        var e = a.stack.trim().match(/\n( *(at )?)/);
        df = e && e[1] || "", Zh = -1 < a.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < a.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + df + t + Zh;
  }
  var mf = !1;
  function hf(t, e) {
    if (!t || mf) return "";
    mf = !0;
    var a = Error.prepareStackTrace;
    Error.prepareStackTrace = void 0;
    try {
      var l = {
        DetermineComponentFrameRoot: function() {
          try {
            if (e) {
              var m = function() {
                throw Error();
              };
              if (Object.defineProperty(m.prototype, "props", {
                set: function() {
                  throw Error();
                }
              }), typeof Reflect == "object" && Reflect.construct) {
                try {
                  Reflect.construct(m, []);
                } catch (b) {
                  var d = b;
                }
                Reflect.construct(t, [], m);
              } else {
                try {
                  m.call();
                } catch (b) {
                  d = b;
                }
                m = !1;
                try {
                  var p = Object.getOwnPropertyDescriptor(
                    t.prototype,
                    "props"
                  );
                  Object.defineProperty(t.prototype, "props", {
                    configurable: !0,
                    set: function() {
                      throw Error();
                    }
                  }), m = !0, new t();
                } finally {
                  m && (p !== void 0 ? Object.defineProperty(t.prototype, "props", p) : delete t.prototype.props);
                }
              }
            } else {
              try {
                throw Error();
              } catch (b) {
                d = b;
              }
              (m = t()) && typeof m.catch == "function" && m.catch(function() {
              });
            }
          } catch (b) {
            if (b && d && typeof b.stack == "string")
              return [b.stack, d.stack];
          }
          return [null, null];
        }
      };
      l.DetermineComponentFrameRoot.displayName = "DetermineComponentFrameRoot";
      var n = Object.getOwnPropertyDescriptor(
        l.DetermineComponentFrameRoot,
        "name"
      );
      n && n.configurable && Object.defineProperty(
        l.DetermineComponentFrameRoot,
        "name",
        { value: "DetermineComponentFrameRoot" }
      );
      var u = l.DetermineComponentFrameRoot(), i = u[0], o = u[1];
      if (i && o) {
        var c = i.split(`
`), s = o.split(`
`);
        for (n = l = 0; l < c.length && !c[l].includes("DetermineComponentFrameRoot"); )
          l++;
        for (; n < s.length && !s[n].includes(
          "DetermineComponentFrameRoot"
        ); )
          n++;
        if (l === c.length || n === s.length)
          for (l = c.length - 1, n = s.length - 1; 1 <= l && 0 <= n && c[l] !== s[n]; )
            n--;
        for (; 1 <= l && 0 <= n; l--, n--)
          if (c[l] !== s[n]) {
            if (l !== 1 || n !== 1)
              do
                if (l--, n--, 0 > n || c[l] !== s[n]) {
                  var f = `
` + c[l].replace(" at new ", " at ");
                  return t.displayName && f.includes("<anonymous>") && (f = f.replace("<anonymous>", t.displayName)), f;
                }
              while (1 <= l && 0 <= n);
            break;
          }
      }
    } finally {
      mf = !1, Error.prepareStackTrace = a;
    }
    return (a = t ? t.displayName || t.name : "") ? Al(a) : "";
  }
  function lN(t, e) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return Al(t.type);
      case 16:
        return Al("Lazy");
      case 13:
        return t.child !== e && e !== null ? Al("Suspense Fallback") : Al("Suspense");
      case 19:
        return Al("SuspenseList");
      case 0:
      case 15:
        return hf(t.type, !1);
      case 11:
        return hf(t.type.render, !1);
      case 1:
        return hf(t.type, !0);
      case 31:
        return Al("Activity");
      case 30:
        return Al("ViewTransition");
      default:
        return "";
    }
  }
  function $h(t) {
    try {
      var e = "", a = null;
      do
        e += lN(t, a), a = t, t = t.return;
      while (t);
      return e;
    } catch (l) {
      return `
Error generating stack: ` + l.message + `
` + l.stack;
    }
  }
  var Pf = Object.prototype.hasOwnProperty, ad = Zt.unstable_scheduleCallback, pf = Zt.unstable_cancelCallback, nN = Zt.unstable_shouldYield, uN = Zt.unstable_requestPaint, Xe = Zt.unstable_now, iN = Zt.unstable_getCurrentPriorityLevel, Uv = Zt.unstable_ImmediatePriority, Hv = Zt.unstable_UserBlockingPriority, Oc = Zt.unstable_NormalPriority, oN = Zt.unstable_LowPriority, xv = Zt.unstable_IdlePriority, cN = Zt.log, sN = Zt.unstable_setDisableYieldValue, Pi = null, Ve = null;
  function Ul(t) {
    if (typeof cN == "function" && sN(t), Ve && typeof Ve.setStrictMode == "function")
      try {
        Ve.setStrictMode(Pi, t);
      } catch {
      }
  }
  var Ze = Math.clz32 ? Math.clz32 : dN, fN = Math.log, rN = Math.LN2;
  function dN(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (fN(t) / rN | 0) | 0;
  }
  var Lo = 256, jo = 262144, Yo = 4194304;
  function bn(t) {
    var e = t & 42;
    if (e !== 0) return e;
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
  function Pc(t, e, a) {
    var l = t.pendingLanes;
    if (l === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var o = l & 134217727;
    return o !== 0 ? (l = o & ~u, l !== 0 ? n = bn(l) : (i &= o, i !== 0 ? n = bn(i) : a || (a = o & ~t, a !== 0 && (n = bn(a))))) : (o = l & ~u, o !== 0 ? n = bn(o) : i !== 0 ? n = bn(i) : a || (a = l & ~t, a !== 0 && (n = bn(a)))), n === 0 ? 0 : e !== 0 && e !== n && (e & u) === 0 && (u = n & -n, a = e & -e, u >= a || u === 32 && (a & 4194048) !== 0) ? e : n;
  }
  function to(t, e) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & e) === 0;
  }
  function qv(t, e) {
    (e & 8) !== 0 && (e |= e & 32);
    var a = t.entangledLanes;
    if (a !== 0)
      for (t = t.entanglements, a &= e; 0 < a; ) {
        var l = 31 - Ze(a), n = 1 << l;
        e |= t[l], a &= ~n;
      }
    return e;
  }
  function mN(t, e) {
    switch (t) {
      case 1:
      case 2:
      case 4:
      case 8:
      case 64:
        return e + 250;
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
        return e + 5e3;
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
  function Lv() {
    var t = Yo;
    return Yo <<= 1, (Yo & 62914560) === 0 && (Yo = 4194304), t;
  }
  function vf(t) {
    for (var e = [], a = 0; 31 > a; a++) e.push(t);
    return e;
  }
  function eo(t, e) {
    t.pendingLanes |= e, e !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function hN(t, e, a, l, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = a, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= a, t.entangledLanes &= a, t.errorRecoveryDisabledLanes &= a, t.shellSuspendCounter = 0;
    var o = t.entanglements, c = t.expirationTimes, s = t.hiddenUpdates;
    for (a = i & ~a; 0 < a; ) {
      var f = 31 - Ze(a), m = 1 << f;
      o[f] = 0, c[f] = -1;
      var d = s[f];
      if (d !== null)
        for (s[f] = null, f = 0; f < d.length; f++) {
          var p = d[f];
          p !== null && (p.lane &= -536870913);
        }
      a &= ~m;
    }
    l !== 0 && jv(t, l, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~e));
  }
  function jv(t, e, a) {
    t.pendingLanes |= e, t.suspendedLanes &= ~e;
    var l = 31 - Ze(e);
    t.entangledLanes |= e, t.entanglements[l] = t.entanglements[l] | 1073741824 | a & 261930;
  }
  function Yv(t, e) {
    var a = t.entangledLanes |= e;
    for (t = t.entanglements; a; ) {
      var l = 31 - Ze(a), n = 1 << l;
      n & e | t[l] & e && (t[l] |= e), a &= ~n;
    }
  }
  function Gv(t, e) {
    var a = e & -e;
    return a = (a & 42) !== 0 ? 1 : ld(a), (a & (t.suspendedLanes | e)) !== 0 ? 0 : a;
  }
  function ld(t) {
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
  function nd(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function Qv() {
    var t = st.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : E0(t.type));
  }
  function Kh(t, e) {
    var a = st.p;
    try {
      return st.p = t, e();
    } finally {
      st.p = a;
    }
  }
  var dl = Math.random().toString(36).slice(2), le = "__reactFiber$" + dl, He = "__reactProps$" + dl, ju = "__reactContainer$" + dl, Jh = "__reactEvents$" + dl, pN = "__reactListeners$" + dl, vN = "__reactHandles$" + dl, Wh = "__reactResources$" + dl, ao = "__reactMarker$" + dl, Cc = "__reactLoad$" + dl;
  function ts(t) {
    delete t[le], delete t[He], delete t[pN], delete t[vN];
  }
  function wn(t) {
    var e;
    if (e = t[le]) return e;
    for (var a = t.parentNode; a; ) {
      if (e = a[ju] || a[le]) {
        if (a = e.alternate, e.child !== null || a !== null && a.child !== null)
          for (t = mv(t); t !== null; ) {
            if (a = t[le]) return a;
            t = mv(t);
          }
        return e;
      }
      t = a, a = t.parentNode;
    }
    return null;
  }
  function Yu(t) {
    if (t = t[le] || t[ju]) {
      var e = t.tag;
      if (e === 5 || e === 6 || e === 13 || e === 31 || e === 26 || e === 27 || e === 3)
        return t;
    }
    return null;
  }
  function Ni(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t.stateNode;
    throw Error(S(33));
  }
  function gu(t) {
    var e = t[Wh];
    return e || (e = t[Wh] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), e;
  }
  function Ft(t) {
    t[ao] = !0;
  }
  function Xv(t) {
    t[Cc] = void 0;
  }
  var Vv = /* @__PURE__ */ new Set(), Zv = {};
  function qn(t, e) {
    Cu(t, e), Cu(t + "Capture", e);
  }
  function Cu(t, e) {
    for (Zv[t] = e, t = 0; t < e.length; t++)
      Vv.add(e[t]);
  }
  var gN = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), Fh = {}, Ih = {};
  function yN(t) {
    return Pf.call(Ih, t) ? !0 : Pf.call(Fh, t) ? !1 : gN.test(t) ? Ih[t] = !0 : (Fh[t] = !0, !1);
  }
  var ot = !1;
  function Ph() {
    var t = ot;
    return ot = !1, t;
  }
  function uc(t, e, a) {
    if (yN(e))
      if (a === null) t.removeAttribute(e);
      else {
        switch (typeof a) {
          case "undefined":
          case "function":
          case "symbol":
            t.removeAttribute(e);
            return;
          case "boolean":
            var l = e.toLowerCase().slice(0, 5);
            if (l !== "data-" && l !== "aria-") {
              t.removeAttribute(e);
              return;
            }
        }
        t.setAttribute(e, a);
      }
  }
  function Go(t, e, a) {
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
      t.setAttribute(e, a);
    }
  }
  function tl(t, e, a, l) {
    if (l === null) t.removeAttribute(a);
    else {
      switch (typeof l) {
        case "undefined":
        case "function":
        case "symbol":
        case "boolean":
          t.removeAttribute(a);
          return;
      }
      t.setAttributeNS(e, a, l);
    }
  }
  function je(t) {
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
  function $v(t) {
    var e = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (e === "checkbox" || e === "radio");
  }
  function bN(t, e, a) {
    var l = Object.getOwnPropertyDescriptor(
      t.constructor.prototype,
      e
    );
    if (!t.hasOwnProperty(e) && typeof l < "u" && typeof l.get == "function" && typeof l.set == "function") {
      var n = l.get, u = l.set;
      return Object.defineProperty(t, e, {
        configurable: !0,
        get: function() {
          return n.call(this);
        },
        set: function(i) {
          a = "" + i, u.call(this, i);
        }
      }), Object.defineProperty(t, e, {
        enumerable: l.enumerable
      }), {
        getValue: function() {
          return a;
        },
        setValue: function(i) {
          a = "" + i;
        },
        stopTracking: function() {
          t._valueTracker = null, delete t[e];
        }
      };
    }
  }
  function tr(t) {
    if (!t._valueTracker) {
      var e = $v(t) ? "checked" : "value";
      t._valueTracker = bN(
        t,
        e,
        "" + t[e]
      );
    }
  }
  function Kv(t) {
    if (!t) return !1;
    var e = t._valueTracker;
    if (!e) return !0;
    var a = e.getValue(), l = "";
    return t && (l = $v(t) ? t.checked ? "true" : "false" : t.value), t = l, t !== a ? (e.setValue(t), !0) : !1;
  }
  var NN = /[\n"\\]/g;
  function na(t) {
    return t.replace(
      NN,
      function(e) {
        return "\\" + e.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function er(t, e, a, l, n, u, i, o) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), e != null ? i === "number" ? (e === 0 && t.value === "" || t.value != e) && (t.value = "" + je(e)) : t.value !== "" + je(e) && (t.value = "" + je(e)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), e != null ? i === "number" && t.value == e ? gf(t, je(t.value)) : gf(t, je(e)) : a != null ? gf(t, je(a)) : l != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), o != null && typeof o != "function" && typeof o != "symbol" && typeof o != "boolean" ? t.name = "" + je(o) : t.removeAttribute("name");
  }
  function Jv(t, e, a, l, n, u, i, o) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), e != null || a != null) {
      if (!(u !== "submit" && u !== "reset" || e != null)) {
        tr(t);
        return;
      }
      a = a != null ? "" + je(a) : "", e = e != null ? "" + je(e) : a, o || e === t.value || (t.value = e), t.defaultValue = e;
    }
    l = l ?? n, l = typeof l != "function" && typeof l != "symbol" && !!l, t.checked = o ? t.checked : !!l, t.defaultChecked = !!l, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), tr(t);
  }
  function gf(t, e) {
    t.defaultValue !== "" + e && (t.defaultValue = "" + e);
  }
  function yu(t, e, a, l) {
    if (t = t.options, e) {
      e = {};
      for (var n = 0; n < a.length; n++)
        e["$" + a[n]] = !0;
      for (a = 0; a < t.length; a++)
        n = e.hasOwnProperty("$" + t[a].value), t[a].selected !== n && (t[a].selected = n), n && l && (t[a].defaultSelected = !0);
    } else {
      for (a = "" + je(a), e = null, n = 0; n < t.length; n++) {
        if (t[n].value === a) {
          t[n].selected = !0, l && (t[n].defaultSelected = !0);
          return;
        }
        e !== null || t[n].disabled || (e = t[n]);
      }
      e !== null && (e.selected = !0);
    }
  }
  function Wv(t, e, a) {
    if (e != null && (e = "" + je(e), e !== t.value && (t.value = e), a == null)) {
      t.defaultValue !== e && (t.defaultValue = e);
      return;
    }
    t.defaultValue = a != null ? "" + je(a) : "";
  }
  function Fv(t, e, a, l) {
    if (e == null) {
      if (l != null) {
        if (a != null) throw Error(S(92));
        if (bi(l)) {
          if (1 < l.length) throw Error(S(93));
          l = l[0];
        }
        a = l;
      }
      a == null && (a = ""), e = a;
    }
    a = je(e), t.defaultValue = a, l = t.textContent, l === a && l !== "" && l !== null && (t.value = l), tr(t);
  }
  function _u(t, e) {
    if (e) {
      var a = t.firstChild;
      if (a && a === t.lastChild && a.nodeType === 3) {
        a.nodeValue = e;
        return;
      }
    }
    t.textContent = e;
  }
  var SN = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function tp(t, e, a) {
    var l = e.indexOf("--") === 0;
    a == null || typeof a == "boolean" || a === "" ? l ? t.setProperty(e, "") : e === "float" ? t.cssFloat = "" : t[e] = "" : l ? t.setProperty(e, a) : typeof a != "number" || a === 0 || SN.has(e) ? e === "float" ? t.cssFloat = a : t[e] = ("" + a).trim() : t[e] = a + "px";
  }
  function Iv(t, e, a) {
    if (e != null && typeof e != "object")
      throw Error(S(62));
    if (t = t.style, a != null) {
      for (var l in a)
        !a.hasOwnProperty(l) || e != null && e.hasOwnProperty(l) || (l.indexOf("--") === 0 ? t.setProperty(l, "") : l === "float" ? t.cssFloat = "" : t[l] = "", ot = !0);
      for (var n in e)
        l = e[n], e.hasOwnProperty(n) && a[n] !== l && (tp(t, n, l), ot = !0);
    } else
      for (var u in e)
        e.hasOwnProperty(u) && tp(t, u, e[u]);
  }
  function ud(t) {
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
  var wN = /* @__PURE__ */ new Map([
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
  ]), TN = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function ic(t) {
    return TN.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function qa() {
  }
  var ar = null;
  function id(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var cu = null, bu = null;
  function ep(t) {
    var e = Yu(t);
    if (e && (t = e.stateNode)) {
      var a = t[He] || null;
      t: switch (t = e.stateNode, e.type) {
        case "input":
          if (er(
            t,
            a.value,
            a.defaultValue,
            a.defaultValue,
            a.checked,
            a.defaultChecked,
            a.type,
            a.name
          ), e = a.name, a.type === "radio" && e != null) {
            for (a = t; a.parentNode; ) a = a.parentNode;
            for (a = a.querySelectorAll(
              'input[name="' + na(
                "" + e
              ) + '"][type="radio"]'
            ), e = 0; e < a.length; e++) {
              var l = a[e];
              if (l !== t && l.form === t.form) {
                var n = l[He] || null;
                if (!n) throw Error(S(90));
                er(
                  l,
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
            for (e = 0; e < a.length; e++)
              l = a[e], l.form === t.form && Kv(l);
          }
          break t;
        case "textarea":
          Wv(t, a.value, a.defaultValue);
          break t;
        case "select":
          e = a.value, e != null && yu(t, !!a.multiple, e, !1);
      }
    }
  }
  var yf = !1;
  function Pv(t, e, a) {
    if (yf) return t(e, a);
    yf = !0;
    try {
      var l = t(e);
      return l;
    } finally {
      if (yf = !1, (cu !== null || bu !== null) && (hs(), cu && (e = cu, t = bu, bu = cu = null, ep(e), t)))
        for (e = 0; e < t.length; e++) ep(t[e]);
    }
  }
  function xi(t, e) {
    var a = t.stateNode;
    if (a === null) return null;
    var l = a[He] || null;
    if (l === null) return null;
    a = l[e];
    t: switch (e) {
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
        (l = !l.disabled) || (t = t.type, l = !(t === "button" || t === "input" || t === "select" || t === "textarea")), t = !l;
        break t;
      default:
        t = !1;
    }
    if (t) return null;
    if (a && typeof a != "function")
      throw Error(
        S(231, e, typeof a)
      );
    return a;
  }
  var il = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), lr = !1;
  if (il)
    try {
      Pn = {}, Object.defineProperty(Pn, "passive", {
        get: function() {
          lr = !0;
        }
      }), window.addEventListener("test", Pn, Pn), window.removeEventListener("test", Pn, Pn);
    } catch {
      lr = !1;
    }
  var Pn, Hl = null, od = null, oc = null;
  function tg() {
    if (oc) return oc;
    var t, e = od, a = e.length, l, n = "value" in Hl ? Hl.value : Hl.textContent, u = n.length;
    for (t = 0; t < a && e[t] === n[t]; t++) ;
    var i = a - t;
    for (l = 1; l <= i && e[a - l] === n[u - l]; l++) ;
    return oc = n.slice(t, 1 < l ? 1 - l : void 0);
  }
  function cc(t) {
    var e = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && e === 13 && (t = 13)) : t = e, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function Qo() {
    return !0;
  }
  function ap() {
    return !1;
  }
  function ze(t) {
    function e(a, l, n, u, i) {
      this._reactName = a, this._targetInst = n, this.type = l, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var o in t)
        t.hasOwnProperty(o) && (a = t[o], this[o] = a ? a(u) : u[o]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? Qo : ap, this.isPropagationStopped = ap, this;
    }
    return yt(e.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var a = this.nativeEvent;
        a && (a.preventDefault ? a.preventDefault() : typeof a.returnValue != "unknown" && (a.returnValue = !1), this.isDefaultPrevented = Qo);
      },
      stopPropagation: function() {
        var a = this.nativeEvent;
        a && (a.stopPropagation ? a.stopPropagation() : typeof a.cancelBubble != "unknown" && (a.cancelBubble = !0), this.isPropagationStopped = Qo);
      },
      persist: function() {
      },
      isPersistent: Qo
    }), e;
  }
  var an = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, es = ze(an), lo = yt({}, an, { view: 0, detail: 0 }), EN = ze(lo), bf, Nf, mi, as = yt({}, lo, {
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
    getModifierState: cd,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== mi && (mi && t.type === "mousemove" ? (bf = t.screenX - mi.screenX, Nf = t.screenY - mi.screenY) : Nf = bf = 0, mi = t), bf);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : Nf;
    }
  }), lp = ze(as), zN = yt({}, as, { dataTransfer: 0 }), kN = ze(zN), ON = yt({}, lo, { relatedTarget: 0 }), Sf = ze(ON), CN = yt({}, an, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), _N = ze(CN), AN = yt({}, an, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), MN = ze(AN), DN = yt({}, an, { data: 0 }), np = ze(DN), BN = {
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
  }, RN = {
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
  }, UN = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function HN(t) {
    var e = this.nativeEvent;
    return e.getModifierState ? e.getModifierState(t) : (t = UN[t]) ? !!e[t] : !1;
  }
  function cd() {
    return HN;
  }
  var xN = yt({}, lo, {
    key: function(t) {
      if (t.key) {
        var e = BN[t.key] || t.key;
        if (e !== "Unidentified") return e;
      }
      return t.type === "keypress" ? (t = cc(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? RN[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: cd,
    charCode: function(t) {
      return t.type === "keypress" ? cc(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? cc(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), qN = ze(xN), LN = yt({}, as, {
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
  }), up = ze(LN), jN = yt({}, an, { submitter: 0 }), YN = ze(jN), GN = yt({}, lo, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: cd
  }), QN = ze(GN), XN = yt({}, an, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), VN = ze(XN), ZN = yt({}, as, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), $N = ze(ZN), KN = yt({}, an, {
    newState: 0,
    oldState: 0,
    source: 0
  }), JN = ze(KN), WN = [9, 13, 27, 32], sd = il && "CompositionEvent" in window, Ti = null;
  il && "documentMode" in document && (Ti = document.documentMode);
  var FN = il && "TextEvent" in window && !Ti, eg = il && (!sd || Ti && 8 < Ti && 11 >= Ti), ip = " ", op = !1;
  function ag(t, e) {
    switch (t) {
      case "keyup":
        return WN.indexOf(e.keyCode) !== -1;
      case "keydown":
        return e.keyCode !== 229;
      case "keypress":
      case "mousedown":
      case "focusout":
        return !0;
      default:
        return !1;
    }
  }
  function lg(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var su = !1;
  function IN(t, e) {
    switch (t) {
      case "compositionend":
        return lg(e);
      case "keypress":
        return e.which !== 32 ? null : (op = !0, ip);
      case "textInput":
        return t = e.data, t === ip && op ? null : t;
      default:
        return null;
    }
  }
  function PN(t, e) {
    if (su)
      return t === "compositionend" || !sd && ag(t, e) ? (t = tg(), oc = od = Hl = null, su = !1, t) : null;
    switch (t) {
      case "paste":
        return null;
      case "keypress":
        if (!(e.ctrlKey || e.altKey || e.metaKey) || e.ctrlKey && e.altKey) {
          if (e.char && 1 < e.char.length)
            return e.char;
          if (e.which) return String.fromCharCode(e.which);
        }
        return null;
      case "compositionend":
        return eg && e.locale !== "ko" ? null : e.data;
      default:
        return null;
    }
  }
  var tS = {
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
  function cp(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e === "input" ? !!tS[t.type] : e === "textarea";
  }
  function ng(t, e, a, l) {
    cu ? bu ? bu.push(l) : bu = [l] : cu = l, e = Wc(e, "onChange"), 0 < e.length && (a = new es(
      "onChange",
      "change",
      null,
      a,
      l
    ), t.push({ event: a, listeners: e }));
  }
  var Ei = null, qi = null;
  function eS(t) {
    Py(t, 0);
  }
  function ls(t) {
    var e = Ni(t);
    if (Kv(e)) return t;
  }
  function sp(t, e) {
    if (t === "change") return e;
  }
  var ug = !1;
  il && (il ? (Vo = "oninput" in document, Vo || (wf = document.createElement("div"), wf.setAttribute("oninput", "return;"), Vo = typeof wf.oninput == "function"), Xo = Vo) : Xo = !1, ug = Xo && (!document.documentMode || 9 < document.documentMode));
  var Xo, Vo, wf;
  function fp() {
    Ei && (Ei.detachEvent("onpropertychange", ig), qi = Ei = null);
  }
  function ig(t) {
    if (t.propertyName === "value" && ls(qi)) {
      var e = [];
      ng(
        e,
        qi,
        t,
        id(t)
      ), Pv(eS, e);
    }
  }
  function aS(t, e, a) {
    t === "focusin" ? (fp(), Ei = e, qi = a, Ei.attachEvent("onpropertychange", ig)) : t === "focusout" && fp();
  }
  function lS(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return ls(qi);
  }
  function nS(t, e) {
    if (t === "click") return ls(e);
  }
  function uS(t, e) {
    if (t === "input" || t === "change")
      return ls(e);
  }
  function iS(t, e) {
    return t === e && (t !== 0 || 1 / t === 1 / e) || t !== t && e !== e;
  }
  var Ke = typeof Object.is == "function" ? Object.is : iS;
  function Li(t, e) {
    if (Ke(t, e)) return !0;
    if (typeof t != "object" || t === null || typeof e != "object" || e === null)
      return !1;
    var a = Object.keys(t), l = Object.keys(e);
    if (a.length !== l.length) return !1;
    for (l = 0; l < a.length; l++) {
      var n = a[l];
      if (!Pf.call(e, n) || !Ke(t[n], e[n]))
        return !1;
    }
    return !0;
  }
  function nr(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function rp(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function dp(t, e) {
    var a = rp(t);
    t = 0;
    for (var l; a; ) {
      if (a.nodeType === 3) {
        if (l = t + a.textContent.length, t <= e && l >= e)
          return { node: a, offset: e - t };
        t = l;
      }
      t: {
        for (; a; ) {
          if (a.nextSibling) {
            a = a.nextSibling;
            break t;
          }
          a = a.parentNode;
        }
        a = void 0;
      }
      a = rp(a);
    }
  }
  function og(t, e) {
    return t && e ? t === e ? !0 : t && t.nodeType === 3 ? !1 : e && e.nodeType === 3 ? og(t, e.parentNode) : "contains" in t ? t.contains(e) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(e) & 16) : !1 : !1;
  }
  function cg(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var e = nr(t.document); e instanceof t.HTMLIFrameElement; ) {
      try {
        var a = typeof e.contentWindow.location.href == "string";
      } catch {
        a = !1;
      }
      if (a) t = e.contentWindow;
      else break;
      e = nr(t.document);
    }
    return e;
  }
  function fd(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e && (e === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || e === "textarea" || t.contentEditable === "true");
  }
  var oS = il && "documentMode" in document && 11 >= document.documentMode, fu = null, ur = null, zi = null, ir = !1;
  function mp(t, e, a) {
    var l = a.window === a ? a.document : a.nodeType === 9 ? a : a.ownerDocument;
    ir || fu == null || fu !== nr(l) || (l = fu, "selectionStart" in l && fd(l) ? l = { start: l.selectionStart, end: l.selectionEnd } : (l = (l.ownerDocument && l.ownerDocument.defaultView || window).getSelection(), l = {
      anchorNode: l.anchorNode,
      anchorOffset: l.anchorOffset,
      focusNode: l.focusNode,
      focusOffset: l.focusOffset
    }), zi && Li(zi, l) || (zi = l, l = Wc(ur, "onSelect"), 0 < l.length && (e = new es(
      "onSelect",
      "select",
      null,
      e,
      a
    ), t.push({ event: e, listeners: l }), e.target = fu)));
  }
  function gn(t, e) {
    var a = {};
    return a[t.toLowerCase()] = e.toLowerCase(), a["Webkit" + t] = "webkit" + e, a["Moz" + t] = "moz" + e, a;
  }
  var ru = {
    animationend: gn("Animation", "AnimationEnd"),
    animationiteration: gn("Animation", "AnimationIteration"),
    animationstart: gn("Animation", "AnimationStart"),
    transitionrun: gn("Transition", "TransitionRun"),
    transitionstart: gn("Transition", "TransitionStart"),
    transitioncancel: gn("Transition", "TransitionCancel"),
    transitionend: gn("Transition", "TransitionEnd")
  }, Tf = {}, sg = {};
  il && (sg = document.createElement("div").style, "AnimationEvent" in window || (delete ru.animationend.animation, delete ru.animationiteration.animation, delete ru.animationstart.animation), "TransitionEvent" in window || delete ru.transitionend.transition);
  function Ln(t) {
    if (Tf[t]) return Tf[t];
    if (!ru[t]) return t;
    var e = ru[t], a;
    for (a in e)
      if (e.hasOwnProperty(a) && a in sg)
        return Tf[t] = e[a];
    return t;
  }
  var fg = Ln("animationend"), rg = Ln("animationiteration"), dg = Ln("animationstart"), cS = Ln("transitionrun"), sS = Ln("transitionstart"), fS = Ln("transitioncancel"), mg = Ln("transitionend"), hg = /* @__PURE__ */ new Map(), or = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  or.push("scrollEnd");
  function wa(t, e) {
    hg.set(t, e), qn(e, [t]);
  }
  var rS = 0;
  function ol(t, e) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (e.autoName !== null) return e.autoName;
    t = Sa.identifierPrefix;
    var a = rS++;
    return t = "_" + t + "t_" + a.toString(32) + "_", e.autoName = t;
  }
  function hp(t) {
    if (t == null || typeof t == "string")
      return t;
    var e = null, a = ku;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = t[a[l]];
        if (n != null) {
          if (n === "none") return "none";
          e = e == null ? n : e + (" " + n);
        }
      }
    return e ?? t.default;
  }
  function ml(t, e) {
    return t = hp(t), e = hp(e), e == null ? t === "auto" ? null : t : e === "auto" ? null : e;
  }
  var _c = typeof reportError == "function" ? reportError : function(t) {
    if (typeof window == "object" && typeof window.ErrorEvent == "function") {
      var e = new window.ErrorEvent("error", {
        bubbles: !0,
        cancelable: !0,
        message: typeof t == "object" && t !== null && typeof t.message == "string" ? String(t.message) : String(t),
        error: t
      });
      if (!window.dispatchEvent(e)) return;
    } else if (typeof process == "object" && typeof process.emit == "function") {
      process.emit("uncaughtException", t);
      return;
    }
    console.error(t);
  }, ea = [], du = 0, rd = 0;
  function ns() {
    for (var t = du, e = rd = du = 0; e < t; ) {
      var a = ea[e];
      ea[e++] = null;
      var l = ea[e];
      ea[e++] = null;
      var n = ea[e];
      ea[e++] = null;
      var u = ea[e];
      if (ea[e++] = null, l !== null && n !== null) {
        var i = l.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), l.pending = n;
      }
      u !== 0 && pg(a, n, u);
    }
  }
  function us(t, e, a, l) {
    ea[du++] = t, ea[du++] = e, ea[du++] = a, ea[du++] = l, rd |= l, t.lanes |= l, t = t.alternate, t !== null && (t.lanes |= l);
  }
  function dd(t, e, a, l) {
    return us(t, e, a, l), Ac(t);
  }
  function jn(t, e) {
    return us(t, null, null, e), Ac(t);
  }
  function pg(t, e, a) {
    t.lanes |= a;
    var l = t.alternate;
    l !== null && (l.lanes |= a);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= a, l = u.alternate, l !== null && (l.childLanes |= a), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && e !== null && (n = 31 - Ze(a), t = u.hiddenUpdates, l = t[n], l === null ? t[n] = [e] : l.push(e), e.lane = a | 536870912), u) : null;
  }
  function Ac(t) {
    if (50 < Ui)
      throw Ui = 0, yc = null, Error(S(185));
    for (var e = t.return; e !== null; )
      t = e, e = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var mu = {};
  function dS(t, e, a, l) {
    this.tag = t, this.key = a, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = e, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = l, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function Be(t, e, a, l) {
    return new dS(t, e, a, l);
  }
  function md(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function nl(t, e) {
    var a = t.alternate;
    return a === null ? (a = Be(
      t.tag,
      e,
      t.key,
      t.mode
    ), a.elementType = t.elementType, a.type = t.type, a.stateNode = t.stateNode, a.alternate = t, t.alternate = a) : (a.pendingProps = e, a.type = t.type, a.flags = 0, a.subtreeFlags = 0, a.deletions = null), a.flags = t.flags & 1206910976, a.childLanes = t.childLanes, a.lanes = t.lanes, a.child = t.child, a.memoizedProps = t.memoizedProps, a.memoizedState = t.memoizedState, a.updateQueue = t.updateQueue, e = t.dependencies, a.dependencies = e === null ? null : { lanes: e.lanes, firstContext: e.firstContext }, a.sibling = t.sibling, a.index = t.index, a.ref = t.ref, a.refCleanup = t.refCleanup, a;
  }
  function vg(t, e) {
    t.flags &= 1206910978;
    var a = t.alternate;
    return a === null ? (t.childLanes = 0, t.lanes = e, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = a.childLanes, t.lanes = a.lanes, t.child = a.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = a.memoizedProps, t.memoizedState = a.memoizedState, t.updateQueue = a.updateQueue, t.type = a.type, e = a.dependencies, t.dependencies = e === null ? null : {
      lanes: e.lanes,
      firstContext: e.firstContext
    }), t;
  }
  function sc(t, e, a, l, n, u) {
    var i = 0;
    if (l = t, typeof l == "function") md(l) && (i = 1);
    else if (typeof l == "string")
      i = qw(
        t,
        a,
        Ya.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (l) {
        case Kf:
          return t = Be(31, a, e, n), t.elementType = Kf, t.lanes = u, t;
        case iu:
          return zn(a.children, n, u, e);
        case Bv:
          i = 8, n |= 24;
          break;
        case Vf:
          return t = Be(12, a, e, n | 2), t.elementType = Vf, t.lanes = u, t;
        case Zf:
          return t = Be(13, a, e, n), t.elementType = Zf, t.lanes = u, t;
        case $f:
          return t = Be(19, a, e, n), t.elementType = $f, t.lanes = u, t;
        case Pb:
        case Jf:
          return t = n | 32, t = Be(30, a, e, t), t.elementType = Jf, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof l == "object" && l !== null)
            switch (l.$$typeof) {
              case xa:
                i = 10;
                break t;
              case Rv:
                i = 9;
                break t;
              case td:
                i = 11;
                break t;
              case ed:
                i = 14;
                break t;
              case Dl:
                i = 16, l = null;
                break t;
            }
          i = 29, a = Error(
            S(130, t === null ? "null" : typeof t, "")
          ), l = null;
      }
    return e = Be(i, a, e, n), e.elementType = t, e.type = l, e.lanes = u, e;
  }
  function zn(t, e, a, l) {
    return t = Be(7, t, l, e), t.lanes = a, t;
  }
  function Ef(t, e, a) {
    return t = Be(6, t, null, e), t.lanes = a, t;
  }
  function gg(t) {
    var e = Be(18, null, null, 0);
    return e.stateNode = t, e;
  }
  function zf(t, e, a) {
    return e = Be(
      4,
      t.children !== null ? t.children : [],
      t.key,
      e
    ), e.lanes = a, e.stateNode = {
      containerInfo: t.containerInfo,
      pendingChildren: null,
      implementation: t.implementation
    }, e;
  }
  var pp = /* @__PURE__ */ new WeakMap();
  function ua(t, e) {
    if (typeof t == "object" && t !== null) {
      var a = pp.get(t);
      return a !== void 0 ? a : (e = {
        value: t,
        source: e,
        stack: $h(e)
      }, pp.set(t, e), e);
    }
    return {
      value: t,
      source: e,
      stack: $h(e)
    };
  }
  var hu = [], pu = 0, Mc = null, ji = 0, aa = [], la = 0, Fl = null, La = 1, ja = "";
  function al(t, e) {
    hu[pu++] = ji, hu[pu++] = Mc, Mc = t, ji = e;
  }
  function yg(t, e, a) {
    aa[la++] = La, aa[la++] = ja, aa[la++] = Fl, Fl = t;
    var l = La;
    t = ja;
    var n = 32 - Ze(l) - 1;
    l &= ~(1 << n), a += 1;
    var u = 32 - Ze(e) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (l & (1 << i) - 1).toString(32), l >>= i, n -= i, La = 1 << 32 - Ze(e) + n | a << n | l, ja = u + t;
    } else
      La = 1 << u | a << n | l, ja = t;
  }
  function is(t) {
    t.return !== null && (al(t, 1), yg(t, 1, 0));
  }
  function hd(t) {
    for (; t === Mc; )
      Mc = hu[--pu], hu[pu] = null, ji = hu[--pu], hu[pu] = null;
    for (; t === Fl; )
      Fl = aa[--la], aa[la] = null, ja = aa[--la], aa[la] = null, La = aa[--la], aa[la] = null;
  }
  function bg(t, e) {
    aa[la++] = La, aa[la++] = ja, aa[la++] = Fl, La = e.id, ja = e.overflow, Fl = t;
  }
  var It = null, Et = null, W = !1, Gl = null, ia = !1, cr = Error(S(519));
  function Il(t) {
    var e = Error(
      S(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw Yi(ua(e, t)), cr;
  }
  function vp(t) {
    var e = t.stateNode, a = t.type, l = t.memoizedProps;
    switch (e[le] = t, e[He] = l, a) {
      case "dialog":
        tt("cancel", e), tt("close", e);
        break;
      case "iframe":
      case "object":
      case "embed":
        tt("load", e);
        break;
      case "video":
      case "audio":
        for (a = 0; a < Vi.length; a++)
          tt(Vi[a], e);
        break;
      case "source":
        tt("error", e);
        break;
      case "img":
      case "image":
      case "link":
        tt("error", e), tt("load", e);
        break;
      case "details":
        tt("toggle", e);
        break;
      case "input":
        tt("invalid", e), Jv(
          e,
          l.value,
          l.defaultValue,
          l.checked,
          l.defaultChecked,
          l.type,
          l.name,
          !0
        );
        break;
      case "select":
        tt("invalid", e);
        break;
      case "textarea":
        tt("invalid", e), Fv(e, l.value, l.defaultValue, l.children);
    }
    a = l.children, typeof a != "string" && typeof a != "number" && typeof a != "bigint" || e.textContent === "" + a || l.suppressHydrationWarning === !0 || e0(e.textContent, a) ? (l.popover != null && (tt("beforetoggle", e), tt("toggle", e)), l.onScroll != null && tt("scroll", e), l.onScrollEnd != null && tt("scrollend", e), l.onClick != null && (e.onclick = qa), e = !0) : e = !1, e || Il(t, !0);
  }
  function Dc(t) {
    for (It = t.return; It; )
      switch (It.tag) {
        case 5:
        case 31:
        case 13:
          ia = !1;
          return;
        case 27:
        case 3:
          ia = !0;
          return;
        default:
          It = It.return;
      }
  }
  function tu(t) {
    if (t !== It) return !1;
    if (!W) return Dc(t), W = !0, !1;
    var e = t.tag, a;
    if ((a = e !== 3 && e !== 27) && ((a = e === 5) && (a = t.type, a = !(a !== "form" && a !== "button") || Zr(t.type, t.memoizedProps)), a = !a), a && Et && Il(t), Dc(t), e === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(317));
      Et = dv(t);
    } else if (e === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(317));
      Et = dv(t);
    } else
      e === 27 ? (e = Et, ln(t.type) ? (t = Wr, Wr = null, Et = t) : Et = e) : Et = It ? oa(t.stateNode.nextSibling) : null;
    return !0;
  }
  function _n() {
    Et = It = null, W = !1;
  }
  function kf() {
    var t = Gl;
    return t !== null && (Me === null ? Me = t : Me.push.apply(
      Me,
      t
    ), Gl = null), t;
  }
  function Yi(t) {
    Gl === null ? Gl = [t] : Gl.push(t);
  }
  var sr = Xa(null), Yn = null, ll = null;
  function xl(t, e, a) {
    zt(sr, e._currentValue), e._currentValue = a;
  }
  function ul(t) {
    t._currentValue = sr.current, ue(sr);
  }
  function fc(t, e, a) {
    for (; t !== null; ) {
      var l = t.alternate;
      if ((t.childLanes & e) !== e ? (t.childLanes |= e, l !== null && (l.childLanes |= e)) : l !== null && (l.childLanes & e) !== e && (l.childLanes |= e), t === a) break;
      t = t.return;
    }
  }
  function fr(t, e, a, l) {
    var n = t.child;
    for (n !== null && (n.return = t); n !== null; ) {
      var u = n.dependencies;
      if (u !== null) {
        var i = n.child;
        u = u.firstContext;
        t: for (; u !== null; ) {
          var o = u;
          u = n;
          for (var c = 0; c < e.length; c++)
            if (o.context === e[c]) {
              u.lanes |= a, o = u.alternate, o !== null && (o.lanes |= a), fc(
                u.return,
                a,
                t
              ), l || (i = null);
              break t;
            }
          u = o.next;
        }
      } else if (n.tag === 18) {
        if (i = n.return, i === null) throw Error(S(341));
        i.lanes |= a, u = i.alternate, u !== null && (u.lanes |= a), fc(i, a, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= a, i = n.alternate, i !== null && (i.lanes |= a), fc(
          n.return,
          a,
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
  function An(t, e, a, l) {
    t = null;
    for (var n = e, u = !1; n !== null; ) {
      if (!u) {
        if ((n.flags & 524288) !== 0) u = !0;
        else if ((n.flags & 262144) !== 0) break;
      }
      if (n.tag === 10) {
        var i = n.alternate;
        if (i === null) throw Error(S(387));
        if (i = i.memoizedProps, i !== null) {
          var o = n.type;
          Ke(n.pendingProps.value, i.value) || (t !== null ? t.push(o) : t = [o]);
        }
      } else if (n === Ec.current) {
        if (i = n.alternate, i === null) throw Error(S(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(xu) : t = [xu]);
      }
      n = n.return;
    }
    return t !== null && fr(
      e,
      t,
      a,
      l
    ), e.flags |= 262144, t !== null;
  }
  function Bc(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!Ke(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function Mn(t) {
    Yn = t, ll = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function ne(t) {
    return Ng(Yn, t);
  }
  function Zo(t, e) {
    return Yn === null && Mn(t), Ng(t, e);
  }
  function Ng(t, e) {
    var a = e._currentValue;
    if (e = { context: e, memoizedValue: a, next: null }, ll === null) {
      if (t === null) throw Error(S(308));
      ll = e, t.dependencies = { lanes: 0, firstContext: e }, t.flags |= 524288;
    } else ll = ll.next = e;
    return a;
  }
  var mS = typeof AbortController < "u" ? AbortController : function() {
    var t = [], e = this.signal = {
      aborted: !1,
      addEventListener: function(a, l) {
        t.push(l);
      }
    };
    this.abort = function() {
      e.aborted = !0, t.forEach(function(a) {
        return a();
      });
    };
  }, hS = Zt.unstable_scheduleCallback, pS = Zt.unstable_NormalPriority, Gt = {
    $$typeof: xa,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function pd() {
    return {
      controller: new mS(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function no(t) {
    t.refCount--, t.refCount === 0 && hS(pS, function() {
      t.controller.abort();
    });
  }
  function gp(t, e) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var a = t.transitionTypes;
      for (a === null && (a = t.transitionTypes = []), t = 0; t < e.length; t++) {
        var l = e[t];
        a.indexOf(l) === -1 && a.push(l);
      }
    }
  }
  var Si = null;
  function vS(t) {
    var e = t.transitionTypes;
    return t.transitionTypes = null, e;
  }
  var ki = null, rr = 0, Dn = 0, Nu = null;
  function gS(t, e) {
    if (ki === null) {
      var a = ki = [];
      rr = 0, Dn = Qd(), Nu = {
        status: "pending",
        value: void 0,
        then: function(l) {
          a.push(l);
        }
      };
    }
    return rr++, e.then(yp, yp), e;
  }
  function yp() {
    if (--rr === 0 && (Si = null, ki !== null)) {
      Nu !== null && (Nu.status = "fulfilled");
      var t = ki;
      ki = null, Dn = 0, Nu = null;
      for (var e = 0; e < t.length; e++) (0, t[e])();
    }
  }
  function yS(t, e) {
    var a = [], l = {
      status: "pending",
      value: null,
      reason: null,
      then: function(n) {
        a.push(n);
      }
    };
    return t.then(
      function() {
        l.status = "fulfilled", l.value = e;
        for (var n = 0; n < a.length; n++) (0, a[n])(e);
      },
      function(n) {
        for (l.status = "rejected", l.reason = n, n = 0; n < a.length; n++)
          (0, a[n])(void 0);
      }
    ), l;
  }
  var bp = Q.S;
  Q.S = function(t, e) {
    if (qy = Xe(), typeof e == "object" && e !== null && typeof e.then == "function" && gS(t, e), Si !== null)
      for (var a = Ru; a !== null; )
        gp(a, Si), a = a.next;
    if (a = t.types, a !== null) {
      for (var l = Ru; l !== null; )
        gp(l, a), l = l.next;
      if (Dn !== 0) {
        l = Si, l === null && (l = Si = []);
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.indexOf(u) === -1 && l.push(u);
        }
      }
    }
    bp !== null && bp(t, e);
  };
  var kn = Xa(null);
  function vd() {
    var t = kn.current;
    return t !== null ? t : gt.pooledCache;
  }
  function rc(t, e) {
    e === null ? zt(kn, kn.current) : zt(kn, e.pool);
  }
  function Sg() {
    var t = vd();
    return t === null ? null : { parent: Gt._currentValue, pool: t };
  }
  var Gu = Error(S(460)), gd = Error(S(474)), os = Error(S(542)), Rc = { then: function() {
  } };
  function Np(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function wg(t, e, a) {
    switch (a = t[a], a === void 0 ? t.push(e) : a !== e && (e.then(qa, qa), e = a), e.status) {
      case "fulfilled":
        return e.value;
      case "rejected":
        throw t = e.reason, wp(t), t === void 0 && !("reason" in e) ? Error(S(600)) : t;
      default:
        if (typeof e.status == "string") e.then(qa, qa);
        else {
          if (t = gt, t !== null && 100 < t.shellSuspendCounter)
            throw Error(S(482));
          t = e, t.status = "pending", t.then(
            function(l) {
              if (e.status === "pending") {
                var n = e;
                n.status = "fulfilled", n.value = l;
              }
            },
            function(l) {
              if (e.status === "pending") {
                var n = e;
                n.status = "rejected", n.reason = l;
              }
            }
          );
        }
        switch (e.status) {
          case "fulfilled":
            return e.value;
          case "rejected":
            throw t = e.reason, wp(t), t;
        }
        throw On = e, Gu;
    }
  }
  function Nn(t) {
    try {
      var e = t._init;
      return e(t._payload);
    } catch (a) {
      throw a !== null && typeof a == "object" && typeof a.then == "function" ? (On = a, Gu) : a;
    }
  }
  var On = null;
  function Sp() {
    if (On === null) throw Error(S(459));
    var t = On;
    return On = null, t;
  }
  function wp(t) {
    if (t === Gu || t === os)
      throw Error(S(483));
  }
  var Su = null, Gi = 0;
  function $o(t) {
    var e = Gi;
    return Gi += 1, Su === null && (Su = []), wg(Su, t, e);
  }
  function _l(t, e) {
    e = e.props.ref, t.ref = e !== void 0 ? e : null;
  }
  function Ko(t, e) {
    throw e.$$typeof === Ib ? Error(S(525)) : (t = Object.prototype.toString.call(e), Error(
      S(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(e).join(", ") + "}" : t
      )
    ));
  }
  function Tg(t) {
    function e(h, r) {
      if (t) {
        var v = h.deletions;
        v === null ? (h.deletions = [r], h.flags |= 16) : v.push(r);
      }
    }
    function a(h, r) {
      if (!t) return null;
      for (; r !== null; )
        e(h, r), r = r.sibling;
      return null;
    }
    function l(h) {
      for (var r = /* @__PURE__ */ new Map(); h !== null; )
        h.key === null ? r.set(h.index, h) : r.set(h.key, h), h = h.sibling;
      return r;
    }
    function n(h, r) {
      return h = nl(h, r), h.index = 0, h.sibling = null, h;
    }
    function u(h, r, v) {
      return h.index = v, t ? (v = h.alternate, v !== null ? (v = v.index, v < r ? (h.flags |= 2, r) : v) : (h.flags |= 134217730, r)) : (h.flags |= 1048576, r);
    }
    function i(h) {
      return t && h.alternate === null && (h.flags |= 134217730), h;
    }
    function o(h, r, v, y) {
      return r === null || r.tag !== 6 ? (r = Ef(v, h.mode, y), r.return = h, r) : (r = n(r, v), r.return = h, r);
    }
    function c(h, r, v, y) {
      var C = v.type;
      return C === iu ? (h = f(
        h,
        r,
        v.props.children,
        y,
        v.key
      ), _l(h, v), h) : r !== null && (r.elementType === C || typeof C == "object" && C !== null && C.$$typeof === Dl && Nn(C) === r.type) ? (r = n(r, v.props), _l(r, v), r.return = h, r) : (r = sc(
        v.type,
        v.key,
        v.props,
        null,
        h.mode,
        y
      ), _l(r, v), r.return = h, r);
    }
    function s(h, r, v, y) {
      return r === null || r.tag !== 4 || r.stateNode.containerInfo !== v.containerInfo || r.stateNode.implementation !== v.implementation ? (r = zf(v, h.mode, y), r.return = h, r) : (r = n(r, v.children || []), r.return = h, r);
    }
    function f(h, r, v, y, C) {
      return r === null || r.tag !== 7 ? (r = zn(
        v,
        h.mode,
        y,
        C
      ), r.return = h, r) : (r = n(r, v), r.return = h, r);
    }
    function m(h, r, v) {
      if (typeof r == "string" && r !== "" || typeof r == "number" || typeof r == "bigint")
        return r = Ef(
          "" + r,
          h.mode,
          v
        ), r.return = h, r;
      if (typeof r == "object" && r !== null) {
        switch (r.$$typeof) {
          case qo:
            return v = sc(
              r.type,
              r.key,
              r.props,
              null,
              h.mode,
              v
            ), _l(v, r), v.return = h, v;
          case yi:
            return r = zf(
              r,
              h.mode,
              v
            ), r.return = h, r;
          case Dl:
            return r = Nn(r), m(h, r, v);
        }
        if (bi(r) || di(r))
          return r = zn(
            r,
            h.mode,
            v,
            null
          ), r.return = h, r;
        if (typeof r.then == "function")
          return m(h, $o(r), v);
        if (r.$$typeof === xa)
          return m(
            h,
            Zo(h, r),
            v
          );
        Ko(h, r);
      }
      return null;
    }
    function d(h, r, v, y) {
      var C = r !== null ? r.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return C !== null ? null : o(h, r, "" + v, y);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case qo:
            return v.key === C ? c(h, r, v, y) : null;
          case yi:
            return v.key === C ? s(h, r, v, y) : null;
          case Dl:
            return v = Nn(v), d(h, r, v, y);
        }
        if (bi(v) || di(v))
          return C !== null ? null : f(h, r, v, y, null);
        if (typeof v.then == "function")
          return d(
            h,
            r,
            $o(v),
            y
          );
        if (v.$$typeof === xa)
          return d(
            h,
            r,
            Zo(h, v),
            y
          );
        Ko(h, v);
      }
      return null;
    }
    function p(h, r, v, y, C) {
      if (typeof y == "string" && y !== "" || typeof y == "number" || typeof y == "bigint")
        return h = h.get(v) || null, o(r, h, "" + y, C);
      if (typeof y == "object" && y !== null) {
        switch (y.$$typeof) {
          case qo:
            return h = h.get(
              y.key === null ? v : y.key
            ) || null, c(r, h, y, C);
          case yi:
            return h = h.get(
              y.key === null ? v : y.key
            ) || null, s(r, h, y, C);
          case Dl:
            return y = Nn(y), p(
              h,
              r,
              v,
              y,
              C
            );
        }
        if (bi(y) || di(y))
          return h = h.get(v) || null, f(r, h, y, C, null);
        if (typeof y.then == "function")
          return p(
            h,
            r,
            v,
            $o(y),
            C
          );
        if (y.$$typeof === xa)
          return p(
            h,
            r,
            v,
            Zo(r, y),
            C
          );
        Ko(r, y);
      }
      return null;
    }
    function b(h, r, v, y) {
      for (var C = null, x = null, k = r, D = r = 0, lt = null; k !== null && D < v.length; D++) {
        k.index > D ? (lt = k, k = null) : lt = k.sibling;
        var M = d(
          h,
          k,
          v[D],
          y
        );
        if (M === null) {
          k === null && (k = lt);
          break;
        }
        t && k && M.alternate === null && e(h, k), r = u(M, r, D), x === null ? C = M : x.sibling = M, x = M, k = lt;
      }
      if (D === v.length)
        return a(h, k), W && al(h, D), C;
      if (k === null) {
        for (; D < v.length; D++)
          k = m(h, v[D], y), k !== null && (r = u(
            k,
            r,
            D
          ), x === null ? C = k : x.sibling = k, x = k);
        return W && al(h, D), C;
      }
      for (k = l(k); D < v.length; D++)
        lt = p(
          k,
          h,
          D,
          v[D],
          y
        ), lt !== null && (t && (M = lt.alternate, M !== null && k.delete(M.key === null ? D : M.key)), r = u(
          lt,
          r,
          D
        ), x === null ? C = lt : x.sibling = lt, x = lt);
      return t && k.forEach(function(P) {
        return e(h, P);
      }), W && al(h, D), C;
    }
    function w(h, r, v, y) {
      if (v == null) throw Error(S(151));
      for (var C = null, x = null, k = r, D = r = 0, lt = null, M = v.next(); k !== null && !M.done; D++, M = v.next()) {
        k.index > D ? (lt = k, k = null) : lt = k.sibling;
        var P = d(h, k, M.value, y);
        if (P === null) {
          k === null && (k = lt);
          break;
        }
        t && k && P.alternate === null && e(h, k), r = u(P, r, D), x === null ? C = P : x.sibling = P, x = P, k = lt;
      }
      if (M.done)
        return a(h, k), W && al(h, D), C;
      if (k === null) {
        for (; !M.done; D++, M = v.next())
          M = m(h, M.value, y), M !== null && (r = u(M, r, D), x === null ? C = M : x.sibling = M, x = M);
        return W && al(h, D), C;
      }
      for (k = l(k); !M.done; D++, M = v.next())
        M = p(k, h, D, M.value, y), M !== null && (t && (lt = M.alternate, lt !== null && k.delete(
          lt.key === null ? D : lt.key
        )), r = u(M, r, D), x === null ? C = M : x.sibling = M, x = M);
      return t && k.forEach(function(te) {
        return e(h, te);
      }), W && al(h, D), C;
    }
    function R(h, r, v, y) {
      if (typeof v == "object" && v !== null && v.type === iu && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case qo:
            t: {
              for (var C = v.key; r !== null; ) {
                if (r.key === C) {
                  if (C = v.type, C === iu) {
                    if (r.tag === 7) {
                      a(
                        h,
                        r.sibling
                      ), y = n(
                        r,
                        v.props.children
                      ), _l(y, v), y.return = h, h = y;
                      break t;
                    }
                  } else if (r.elementType === C || typeof C == "object" && C !== null && C.$$typeof === Dl && Nn(C) === r.type) {
                    a(
                      h,
                      r.sibling
                    ), y = n(r, v.props), _l(y, v), y.return = h, h = y;
                    break t;
                  }
                  a(h, r);
                  break;
                } else e(h, r);
                r = r.sibling;
              }
              v.type === iu ? (y = zn(
                v.props.children,
                h.mode,
                y,
                v.key
              ), _l(y, v), y.return = h, h = y) : (y = sc(
                v.type,
                v.key,
                v.props,
                null,
                h.mode,
                y
              ), _l(y, v), y.return = h, h = y);
            }
            return i(h);
          case yi:
            t: {
              for (C = v.key; r !== null; ) {
                if (r.key === C)
                  if (r.tag === 4 && r.stateNode.containerInfo === v.containerInfo && r.stateNode.implementation === v.implementation) {
                    a(
                      h,
                      r.sibling
                    ), y = n(r, v.children || []), y.return = h, h = y;
                    break t;
                  } else {
                    a(h, r);
                    break;
                  }
                else e(h, r);
                r = r.sibling;
              }
              y = zf(v, h.mode, y), y.return = h, h = y;
            }
            return i(h);
          case Dl:
            return v = Nn(v), R(
              h,
              r,
              v,
              y
            );
        }
        if (bi(v))
          return b(
            h,
            r,
            v,
            y
          );
        if (di(v)) {
          if (C = di(v), typeof C != "function") throw Error(S(150));
          return v = C.call(v), w(
            h,
            r,
            v,
            y
          );
        }
        if (typeof v.then == "function")
          return R(
            h,
            r,
            $o(v),
            y
          );
        if (v.$$typeof === xa)
          return R(
            h,
            r,
            Zo(h, v),
            y
          );
        Ko(h, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, r !== null && r.tag === 6 ? (a(h, r.sibling), y = n(r, v), y.return = h, h = y) : (a(h, r), y = Ef(v, h.mode, y), y.return = h, h = y), i(h)) : a(h, r);
    }
    return function(h, r, v, y) {
      try {
        Gi = 0;
        var C = R(
          h,
          r,
          v,
          y
        );
        return Su = null, C;
      } catch (k) {
        if (k === Gu || k === os) throw k;
        var x = Be(29, k, null, h.mode);
        return x.lanes = y, x.return = h, x;
      }
    };
  }
  var Bn = Tg(!0), Eg = Tg(!1), Bl = !1;
  function yd(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function dr(t, e) {
    t = t.updateQueue, e.updateQueue === t && (e.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function Ql(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function Xl(t, e, a) {
    var l = t.updateQueue;
    if (l === null) return null;
    if (l = l.shared, (ct & 2) !== 0) {
      var n = l.pending;
      return n === null ? e.next = e : (e.next = n.next, n.next = e), l.pending = e, e = Ac(t), pg(t, null, a), e;
    }
    return us(t, l, e, a), Ac(t);
  }
  function Oi(t, e, a) {
    if (e = e.updateQueue, e !== null && (e = e.shared, (a & 4194048) !== 0)) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Yv(t, a);
    }
  }
  function Of(t, e) {
    var a = t.updateQueue, l = t.alternate;
    if (l !== null && (l = l.updateQueue, a === l)) {
      var n = null, u = null;
      if (a = a.firstBaseUpdate, a !== null) {
        do {
          var i = {
            lane: a.lane,
            tag: a.tag,
            payload: a.payload,
            callback: null,
            next: null
          };
          u === null ? n = u = i : u = u.next = i, a = a.next;
        } while (a !== null);
        u === null ? n = u = e : u = u.next = e;
      } else n = u = e;
      a = {
        baseState: l.baseState,
        firstBaseUpdate: n,
        lastBaseUpdate: u,
        shared: l.shared,
        callbacks: l.callbacks
      }, t.updateQueue = a;
      return;
    }
    t = a.lastBaseUpdate, t === null ? a.firstBaseUpdate = e : t.next = e, a.lastBaseUpdate = e;
  }
  var mr = !1;
  function Ci() {
    if (mr) {
      var t = Nu;
      if (t !== null) throw t;
    }
  }
  function _i(t, e, a, l) {
    mr = !1;
    var n = t.updateQueue;
    Bl = !1;
    var u = n.firstBaseUpdate, i = n.lastBaseUpdate, o = n.shared.pending;
    if (o !== null) {
      n.shared.pending = null;
      var c = o, s = c.next;
      c.next = null, i === null ? u = s : i.next = s, i = c;
      var f = t.alternate;
      f !== null && (f = f.updateQueue, o = f.lastBaseUpdate, o !== i && (o === null ? f.firstBaseUpdate = s : o.next = s, f.lastBaseUpdate = c));
    }
    if (u !== null) {
      var m = n.baseState;
      i = 0, f = s = c = null, o = u;
      do {
        var d = o.lane & -536870913, p = d !== o.lane;
        if (p ? (at & d) === d : (l & d) === d) {
          d !== 0 && d === Dn && (mr = !0), f !== null && (f = f.next = {
            lane: 0,
            tag: o.tag,
            payload: o.payload,
            callback: null,
            next: null
          });
          t: {
            var b = t, w = o;
            d = e;
            var R = a;
            switch (w.tag) {
              case 1:
                if (b = w.payload, typeof b == "function") {
                  m = b.call(R, m, d);
                  break t;
                }
                m = b;
                break t;
              case 3:
                b.flags = b.flags & -65537 | 128;
              case 0:
                if (b = w.payload, d = typeof b == "function" ? b.call(R, m, d) : b, d == null) break t;
                m = yt({}, m, d);
                break t;
              case 2:
                Bl = !0;
            }
          }
          d = o.callback, d !== null && (t.flags |= 64, p && (t.flags |= 8192), p = n.callbacks, p === null ? n.callbacks = [d] : p.push(d));
        } else
          p = {
            lane: d,
            tag: o.tag,
            payload: o.payload,
            callback: o.callback,
            next: null
          }, f === null ? (s = f = p, c = m) : f = f.next = p, i |= d;
        if (o = o.next, o === null) {
          if (o = n.shared.pending, o === null)
            break;
          p = o, o = p.next, p.next = null, n.lastBaseUpdate = p, n.shared.pending = null;
        }
      } while (!0);
      f === null && (c = m), n.baseState = c, n.firstBaseUpdate = s, n.lastBaseUpdate = f, u === null && (n.shared.lanes = 0), en |= i, t.lanes = i, t.memoizedState = m;
    }
  }
  function zg(t, e) {
    if (typeof t != "function")
      throw Error(S(191, t));
    t.call(e);
  }
  function kg(t, e) {
    var a = t.callbacks;
    if (a !== null)
      for (t.callbacks = null, t = 0; t < a.length; t++)
        zg(a[t], e);
  }
  var Pl = Xa(null), Uc = Xa(0);
  function Tp(t, e) {
    t = rl, zt(Uc, t), zt(Pl, e), rl = t | e.baseLanes;
  }
  function hr() {
    zt(Uc, rl), zt(Pl, Pl.current);
  }
  function bd() {
    rl = Uc.current, ue(Pl), ue(Uc);
  }
  var ce = Xa(null), he = null;
  function Vl(t) {
    var e = t.alternate;
    zt(ie, ie.current & 1), zt(ce, t), he === null && (e === null || Pl.current !== null || e.memoizedState !== null) && (he = t);
  }
  function pr(t) {
    zt(ie, ie.current), zt(ce, t), he === null && (he = t);
  }
  function Og(t) {
    t.tag === 22 ? (zt(ie, ie.current), zt(ce, t), he === null && (he = t)) : Zl();
  }
  function Zl() {
    zt(ie, ie.current), zt(ce, ce.current);
  }
  function Ye(t) {
    ue(ce), he === t && (he = null), ue(ie);
  }
  var ie = Xa(0);
  function Qi(t, e) {
    zt(ce, ce.current), zt(ie, e);
  }
  function Nd(t) {
    ue(ie), ue(ce), he === t && (he = null);
  }
  function Hc(t) {
    for (var e = t; e !== null; ) {
      if (e.tag === 13) {
        var a = e.memoizedState;
        if (a !== null && (a = a.dehydrated, a === null || Jr(a) || $d(a)))
          return e;
      } else if (e.tag === 19 && e.memoizedProps.revealOrder !== "independent") {
        if ((e.flags & 128) !== 0) return e;
      } else if (e.child !== null) {
        e.child.return = e, e = e.child;
        continue;
      }
      if (e === t) break;
      for (; e.sibling === null; ) {
        if (e.return === null || e.return === t) return null;
        e = e.return;
      }
      e.sibling.return = e.return, e = e.sibling;
    }
    return null;
  }
  var cl = 0, K = null, vt = null, Yt = null, xc = !1, wu = !1, Rn = !1, qc = 0, Xi = 0, Tu = null, bS = 0;
  function Ht() {
    throw Error(S(321));
  }
  function Sd(t, e) {
    if (e === null) return !1;
    for (var a = 0; a < e.length && a < t.length; a++)
      if (!Ke(t[a], e[a])) return !1;
    return !0;
  }
  function wd(t, e, a, l, n, u) {
    return cl = u, K = e, e.memoizedState = null, e.updateQueue = null, e.lanes = 0, Q.H = t === null || t.memoizedState === null ? ny : uy, Rn = !1, u = a(l, n), Rn = !1, wu && (u = _g(
      e,
      a,
      l,
      n
    )), Cg(t), u;
  }
  function Cg(t) {
    Q.H = Lc;
    var e = vt !== null && vt.next !== null;
    if (cl = 0, Yt = vt = K = null, xc = !1, Xi = 0, Tu = null, e) throw Error(S(300));
    t === null || Qt || (t = t.dependencies, t !== null && Bc(t) && (Qt = !0));
  }
  function _g(t, e, a, l) {
    K = t;
    var n = 0;
    do {
      if (wu && (Tu = null), Xi = 0, wu = !1, 25 <= n) throw Error(S(301));
      if (n += 1, Yt = vt = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      Q.H = OS, u = e(a, l);
    } while (wu);
    return u;
  }
  function NS() {
    var t = Q.H, e = t.useState()[0];
    return e = typeof e.then == "function" ? uo(e) : e, t = t.useState()[0], (vt !== null ? vt.memoizedState : null) !== t && (K.flags |= 1024), e;
  }
  function Td() {
    var t = qc !== 0;
    return qc = 0, t;
  }
  function Ed(t, e, a) {
    e.updateQueue = t.updateQueue, e.flags &= -2053, t.lanes &= ~a;
  }
  function zd(t) {
    if (xc) {
      for (t = t.memoizedState; t !== null; ) {
        var e = t.queue;
        e !== null && (e.pending = null), t = t.next;
      }
      xc = !1;
    }
    cl = 0, Yt = vt = K = null, wu = !1, Xi = qc = 0, Tu = null;
  }
  function Ee() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Yt === null ? K.memoizedState = Yt = t : Yt = Yt.next = t, Yt;
  }
  function qt() {
    if (vt === null) {
      var t = K.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = vt.next;
    var e = Yt === null ? K.memoizedState : Yt.next;
    if (e !== null)
      Yt = e, vt = t;
    else {
      if (t === null)
        throw K.alternate === null ? Error(S(467)) : Error(S(310));
      vt = t, t = {
        memoizedState: vt.memoizedState,
        baseState: vt.baseState,
        baseQueue: vt.baseQueue,
        queue: vt.queue,
        next: null
      }, Yt === null ? K.memoizedState = Yt = t : Yt = Yt.next = t;
    }
    return Yt;
  }
  function cs() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function uo(t) {
    var e = Xi;
    return Xi += 1, Tu === null && (Tu = []), t = wg(Tu, t, e), e = K, (Yt === null ? e.memoizedState : Yt.next) === null && (e = e.alternate, Q.H = e === null || e.memoizedState === null ? ny : uy), t;
  }
  function ss(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return uo(t);
      if (t.$$typeof === eN) return;
      if (t.$$typeof === xa) return ne(t);
    }
    throw Error(S(438, String(t)));
  }
  function kd(t) {
    var e = null, a = K.updateQueue;
    if (a !== null && (e = a.memoCache), e == null) {
      var l = K.alternate;
      l !== null && (l = l.updateQueue, l !== null && (l = l.memoCache, l != null && (e = {
        data: l.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (e == null && (e = { data: [], index: 0 }), a === null && (a = cs(), K.updateQueue = a), a.memoCache = e, a = e.data[e.index], a === void 0)
      for (a = e.data[e.index] = Array(t), l = 0; l < t; l++)
        a[l] = tN;
    return e.index++, a;
  }
  function sl(t, e) {
    return typeof e == "function" ? e(t) : e;
  }
  function dc(t) {
    var e = qt();
    return Od(e, vt, t);
  }
  function Od(t, e, a) {
    var l = t.queue;
    if (l === null) throw Error(S(311));
    l.lastRenderedReducer = a;
    var n = t.baseQueue, u = l.pending;
    if (u !== null) {
      if (n !== null) {
        var i = n.next;
        n.next = u.next, u.next = i;
      }
      e.baseQueue = n = u, l.pending = null;
    }
    if (u = t.baseState, n === null) t.memoizedState = u;
    else {
      e = n.next;
      var o = i = null, c = null, s = e, f = !1;
      do {
        var m = s.lane & -536870913;
        if (m !== s.lane ? (at & m) === m : (cl & m) === m) {
          var d = s.revertLane;
          if (d === 0)
            c !== null && (c = c.next = {
              lane: 0,
              revertLane: 0,
              gesture: null,
              action: s.action,
              hasEagerState: s.hasEagerState,
              eagerState: s.eagerState,
              next: null
            }), m === Dn && (f = !0);
          else if ((cl & d) === d) {
            s = s.next, d === Dn && (f = !0);
            continue;
          } else
            m = {
              lane: 0,
              revertLane: s.revertLane,
              gesture: null,
              action: s.action,
              hasEagerState: s.hasEagerState,
              eagerState: s.eagerState,
              next: null
            }, c === null ? (o = c = m, i = u) : c = c.next = m, K.lanes |= d, en |= d;
          m = s.action, Rn && a(u, m), u = s.hasEagerState ? s.eagerState : a(u, m);
        } else
          d = {
            lane: m,
            revertLane: s.revertLane,
            gesture: s.gesture,
            action: s.action,
            hasEagerState: s.hasEagerState,
            eagerState: s.eagerState,
            next: null
          }, c === null ? (o = c = d, i = u) : c = c.next = d, K.lanes |= m, en |= m;
        s = s.next;
      } while (s !== null && s !== e);
      if (c === null ? i = u : c.next = o, !Ke(u, t.memoizedState) && (Qt = !0, f && (a = Nu, a !== null)))
        throw a;
      t.memoizedState = u, t.baseState = i, t.baseQueue = c, l.lastRenderedState = u;
    }
    return n === null && (l.lanes = 0), [t.memoizedState, l.dispatch];
  }
  function Cf(t) {
    var e = qt(), a = e.queue;
    if (a === null) throw Error(S(311));
    a.lastRenderedReducer = t;
    var l = a.dispatch, n = a.pending, u = e.memoizedState;
    if (n !== null) {
      a.pending = null;
      var i = n = n.next;
      do
        u = t(u, i.action), i = i.next;
      while (i !== n);
      Ke(u, e.memoizedState) || (Qt = !0), e.memoizedState = u, e.baseQueue === null && (e.baseState = u), a.lastRenderedState = u;
    }
    return [u, l];
  }
  function Ag(t, e, a) {
    var l = K, n = qt(), u = W;
    if (u) {
      if (a === void 0) throw Error(S(407));
      a = a();
    } else a = e();
    var i = !Ke(
      (vt || n).memoizedState,
      a
    );
    if (i && (n.memoizedState = a, Qt = !0), n = n.queue, Cd(Bg.bind(null, l, n, t), [
      t
    ]), t = n.getSnapshot !== e || i || Yt !== null && (Yt.memoizedState.tag & 1) !== 0, Au(
      t ? 9 : 8,
      { destroy: void 0 },
      Dg.bind(null, l, n, a, e),
      null
    ), t) {
      if (l.flags |= 2048, gt === null) throw Error(S(349));
      u || (cl & 127) !== 0 || Mg(l, e, a);
    }
    return a;
  }
  function Mg(t, e, a) {
    t.flags |= 16384, t = { getSnapshot: e, value: a }, e = K.updateQueue, e === null ? (e = cs(), K.updateQueue = e, e.stores = [t]) : (a = e.stores, a === null ? e.stores = [t] : a.push(t));
  }
  function Dg(t, e, a, l) {
    e.value = a, e.getSnapshot = l, Rg(e) && Ug(t);
  }
  function Bg(t, e, a) {
    return a(function() {
      Rg(e) && Ug(t);
    });
  }
  function Rg(t) {
    var e = t.getSnapshot;
    t = t.value;
    try {
      var a = e();
      return !Ke(t, a);
    } catch {
      return !0;
    }
  }
  function Ug(t) {
    var e = jn(t, 2);
    e !== null && Re(e, t, 2);
  }
  function vr(t) {
    var e = Ee();
    if (typeof t == "function") {
      var a = t;
      if (t = a(), Rn) {
        Ul(!0);
        try {
          a();
        } finally {
          Ul(!1);
        }
      }
    }
    return e.memoizedState = e.baseState = t, e.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: sl,
      lastRenderedState: t
    }, e;
  }
  function Hg(t, e, a, l) {
    return t.baseState = a, Od(
      t,
      vt,
      typeof l == "function" ? l : sl
    );
  }
  function SS(t, e, a, l, n) {
    if (rs(t)) throw Error(S(485));
    if (t = e.action, t !== null) {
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
      Q.T !== null ? a(!0) : u.isTransition = !1, l(u), a = e.pending, a === null ? (u.next = e.pending = u, xg(e, u)) : (u.next = a.next, e.pending = a.next = u);
    }
  }
  function xg(t, e) {
    var a = e.action, l = e.payload, n = t.state;
    if (e.isTransition) {
      var u = Q.T, i = {};
      i.types = u !== null ? u.types : null, Q.T = i;
      try {
        var o = a(n, l), c = Q.S;
        c !== null && c(i, o), Ep(t, e, o);
      } catch (s) {
        gr(t, e, s);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), Q.T = u;
      }
    } else
      try {
        u = a(n, l), Ep(t, e, u);
      } catch (s) {
        gr(t, e, s);
      }
  }
  function Ep(t, e, a) {
    a !== null && typeof a == "object" && typeof a.then == "function" ? a.then(
      function(l) {
        zp(t, e, l);
      },
      function(l) {
        return gr(t, e, l);
      }
    ) : zp(t, e, a);
  }
  function zp(t, e, a) {
    e.status = "fulfilled", e.value = a, qg(e), t.state = a, e = t.pending, e !== null && (a = e.next, a === e ? t.pending = null : (a = a.next, e.next = a, xg(t, a)));
  }
  function gr(t, e, a) {
    var l = t.pending;
    if (t.pending = null, l !== null) {
      l = l.next;
      do
        e.status = "rejected", e.reason = a, qg(e), e = e.next;
      while (e !== l);
    }
    t.action = null;
  }
  function qg(t) {
    t = t.listeners;
    for (var e = 0; e < t.length; e++) (0, t[e])();
  }
  function Lg(t, e) {
    return e;
  }
  function kp(t, e) {
    if (W) {
      var a = gt.formState;
      if (a !== null) {
        t: {
          var l = K;
          if (W) {
            if (Et) {
              e: {
                for (var n = Et, u = ia; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break e;
                  }
                  if (n = oa(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break e;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                Et = oa(
                  n.nextSibling
                ), l = n.data === "F!";
                break t;
              }
            }
            Il(l);
          }
          l = !1;
        }
        l && (e = a[0]);
      }
    }
    return a = Ee(), a.memoizedState = a.baseState = e, l = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: Lg,
      lastRenderedState: e
    }, a.queue = l, a = ey.bind(
      null,
      K,
      l
    ), l.dispatch = a, l = vr(!1), u = Dd.bind(
      null,
      K,
      !1,
      l.queue
    ), l = Ee(), n = {
      state: e,
      dispatch: null,
      action: t,
      pending: null
    }, l.queue = n, a = SS.bind(
      null,
      K,
      n,
      u,
      a
    ), n.dispatch = a, l.memoizedState = t, [e, a, !1];
  }
  function Op(t) {
    var e = qt();
    return jg(e, vt, t);
  }
  function jg(t, e, a) {
    if (e = Od(
      t,
      e,
      Lg
    )[0], t = dc(sl)[0], typeof e == "object" && e !== null && typeof e.then == "function")
      try {
        var l = uo(e);
      } catch (i) {
        throw i === Gu ? os : i;
      }
    else l = e;
    e = qt();
    var n = e.queue, u = n.dispatch;
    return a !== e.memoizedState && (K.flags |= 2048, Au(
      9,
      { destroy: void 0 },
      wS.bind(null, n, a),
      null
    )), [l, u, t];
  }
  function wS(t, e) {
    t.action = e;
  }
  function Cp(t) {
    var e = qt(), a = vt;
    if (a !== null)
      return jg(e, a, t);
    qt(), e = e.memoizedState, a = qt();
    var l = a.queue.dispatch;
    return a.memoizedState = t, [e, l, !1];
  }
  function Au(t, e, a, l) {
    return t = { tag: t, create: a, deps: l, inst: e, next: null }, e = K.updateQueue, e === null && (e = cs(), K.updateQueue = e), a = e.lastEffect, a === null ? e.lastEffect = t.next = t : (l = a.next, a.next = t, t.next = l, e.lastEffect = t), t;
  }
  function Yg() {
    return qt().memoizedState;
  }
  function mc(t, e, a, l) {
    var n = Ee();
    K.flags |= t, n.memoizedState = Au(
      1 | e,
      { destroy: void 0 },
      a,
      l === void 0 ? null : l
    );
  }
  function fs(t, e, a, l) {
    var n = qt();
    l = l === void 0 ? null : l;
    var u = n.memoizedState.inst;
    vt !== null && l !== null && Sd(l, vt.memoizedState.deps) ? n.memoizedState = Au(e, u, a, l) : (K.flags |= t, n.memoizedState = Au(
      1 | e,
      u,
      a,
      l
    ));
  }
  function _p(t, e) {
    mc(8390656, 8, t, e);
  }
  function Cd(t, e) {
    fs(2048, 8, t, e);
  }
  function TS(t) {
    K.flags |= 4;
    var e = K.updateQueue;
    if (e === null)
      e = cs(), K.updateQueue = e, e.events = [t];
    else {
      var a = e.events;
      a === null ? e.events = [t] : a.push(t);
    }
  }
  function Gg(t) {
    var e = qt().memoizedState;
    return TS({ ref: e, nextImpl: t }), function() {
      if ((ct & 2) !== 0) throw Error(S(440));
      return e.impl.apply(void 0, arguments);
    };
  }
  function Qg(t, e) {
    return fs(4, 2, t, e);
  }
  function Xg(t, e) {
    return fs(4, 4, t, e);
  }
  function Vg(t, e) {
    if (typeof e == "function") {
      t = t();
      var a = e(t);
      return function() {
        typeof a == "function" ? a() : e(null);
      };
    }
    if (e != null)
      return t = t(), e.current = t, function() {
        e.current = null;
      };
  }
  function Zg(t, e, a) {
    a = a != null ? a.concat([t]) : null, fs(4, 4, Vg.bind(null, e, t), a);
  }
  function _d() {
  }
  function $g(t, e) {
    var a = qt();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    return e !== null && Sd(e, l[1]) ? l[0] : (a.memoizedState = [t, e], t);
  }
  function Kg(t, e) {
    var a = qt();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    if (e !== null && Sd(e, l[1]))
      return l[0];
    if (l = t(), Rn) {
      Ul(!0);
      try {
        t();
      } finally {
        Ul(!1);
      }
    }
    return a.memoizedState = [l, e], l;
  }
  function Ad(t, e, a) {
    return a === void 0 || (cl & 1073741824) !== 0 && (at & 261930) === 0 ? t.memoizedState = e : (t.memoizedState = a, t = jy(), K.lanes |= t, en |= t, a);
  }
  function Jg(t, e, a, l) {
    return Ke(a, e) ? a : Pl.current !== null ? (t = Ad(t, a, l), Ke(t, e) || (Qt = !0), t) : (cl & 106) === 0 || (cl & 1073741824) !== 0 && (at & 261930) === 0 ? (Qt = !0, t.memoizedState = a) : (t = jy(), K.lanes |= t, en |= t, e);
  }
  function Wg(t, e, a, l, n) {
    var u = st.p;
    st.p = u !== 0 && 8 > u ? u : 8;
    var i = Q.T, o = {};
    o.types = i !== null ? i.types : null, Q.T = o, Dd(t, !1, e, a);
    try {
      var c = n(), s = Q.S;
      if (s !== null && s(o, c), c !== null && typeof c == "object" && typeof c.then == "function") {
        var f = yS(
          c,
          l
        );
        Ai(
          t,
          e,
          f,
          $e(t)
        );
      } else
        Ai(
          t,
          e,
          l,
          $e(t)
        );
    } catch (m) {
      Ai(
        t,
        e,
        { then: function() {
        }, status: "rejected", reason: m },
        $e()
      );
    } finally {
      st.p = u, i !== null && o.types !== null && (i.types = o.types), Q.T = i;
    }
  }
  function ES() {
  }
  function yr(t, e, a, l) {
    if (t.tag !== 5) throw Error(S(476));
    var n = Fg(t).queue;
    Wg(
      t,
      n,
      e,
      En,
      a === null ? ES : function() {
        return Ig(t), a(l);
      }
    );
  }
  function Fg(t) {
    var e = t.memoizedState;
    if (e !== null) return e;
    e = {
      memoizedState: En,
      baseState: En,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: sl,
        lastRenderedState: En
      },
      next: null
    };
    var a = {};
    return e.next = {
      memoizedState: a,
      baseState: a,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: sl,
        lastRenderedState: a
      },
      next: null
    }, t.memoizedState = e, t = t.alternate, t !== null && (t.memoizedState = e), e;
  }
  function Ig(t) {
    var e = Fg(t);
    e.next === null && (e = t.alternate.memoizedState), Ai(
      t,
      e.next.queue,
      {},
      $e()
    );
  }
  function Md() {
    return ne(xu);
  }
  function Pg() {
    return qt().memoizedState;
  }
  function ty() {
    return qt().memoizedState;
  }
  function zS(t) {
    for (var e = t.return; e !== null; ) {
      switch (e.tag) {
        case 24:
        case 3:
          var a = $e();
          t = Ql(a);
          var l = Xl(e, t, a);
          l !== null && (Re(l, e, a), Oi(l, e, a)), e = { cache: pd() }, t.payload = e;
          return;
      }
      e = e.return;
    }
  }
  function kS(t, e, a) {
    var l = $e();
    a = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, rs(t) ? ay(e, a) : (a = dd(t, e, a, l), a !== null && (Re(a, t, l), ly(a, e, l)));
  }
  function ey(t, e, a) {
    var l = $e();
    Ai(t, e, a, l);
  }
  function Ai(t, e, a, l) {
    var n = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (rs(t)) ay(e, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = e.lastRenderedReducer, u !== null))
        try {
          var i = e.lastRenderedState, o = u(i, a);
          if (n.hasEagerState = !0, n.eagerState = o, Ke(o, i))
            return us(t, e, n, 0), gt === null && ns(), !1;
        } catch {
        }
      if (a = dd(t, e, n, l), a !== null)
        return Re(a, t, l), ly(a, e, l), !0;
    }
    return !1;
  }
  function Dd(t, e, a, l) {
    if (l = {
      lane: 2,
      revertLane: Qd(),
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, rs(t)) {
      if (e) throw Error(S(479));
    } else
      e = dd(
        t,
        a,
        l,
        2
      ), e !== null && Re(e, t, 2);
  }
  function rs(t) {
    var e = t.alternate;
    return t === K || e !== null && e === K;
  }
  function ay(t, e) {
    wu = xc = !0;
    var a = t.pending;
    a === null ? e.next = e : (e.next = a.next, a.next = e), t.pending = e;
  }
  function ly(t, e, a) {
    if ((a & 4194048) !== 0) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Yv(t, a);
    }
  }
  var Lc = {
    readContext: ne,
    use: ss,
    useCallback: Ht,
    useContext: Ht,
    useEffect: Ht,
    useImperativeHandle: Ht,
    useLayoutEffect: Ht,
    useInsertionEffect: Ht,
    useMemo: Ht,
    useReducer: Ht,
    useRef: Ht,
    useState: Ht,
    useDebugValue: Ht,
    useDeferredValue: Ht,
    useTransition: Ht,
    useSyncExternalStore: Ht,
    useId: Ht,
    useHostTransitionStatus: Ht,
    useFormState: Ht,
    useActionState: Ht,
    useOptimistic: Ht,
    useMemoCache: Ht,
    useCacheRefresh: Ht,
    useEffectEvent: Ht
  }, ny = {
    readContext: ne,
    use: ss,
    useCallback: function(t, e) {
      return Ee().memoizedState = [
        t,
        e === void 0 ? null : e
      ], t;
    },
    useContext: ne,
    useEffect: _p,
    useImperativeHandle: function(t, e, a) {
      a = a != null ? a.concat([t]) : null, mc(
        4194308,
        4,
        Vg.bind(null, e, t),
        a
      );
    },
    useLayoutEffect: function(t, e) {
      return mc(4194308, 4, t, e);
    },
    useInsertionEffect: function(t, e) {
      mc(4, 2, t, e);
    },
    useMemo: function(t, e) {
      var a = Ee();
      e = e === void 0 ? null : e;
      var l = t();
      if (Rn) {
        Ul(!0);
        try {
          t();
        } finally {
          Ul(!1);
        }
      }
      return a.memoizedState = [l, e], l;
    },
    useReducer: function(t, e, a) {
      var l = Ee();
      if (a !== void 0) {
        var n = a(e);
        if (Rn) {
          Ul(!0);
          try {
            a(e);
          } finally {
            Ul(!1);
          }
        }
      } else n = e;
      return l.memoizedState = l.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, l.queue = t, t = t.dispatch = kS.bind(
        null,
        K,
        t
      ), [l.memoizedState, t];
    },
    useRef: function(t) {
      var e = Ee();
      return t = { current: t }, e.memoizedState = t;
    },
    useState: function(t) {
      t = vr(t);
      var e = t.queue, a = ey.bind(null, K, e);
      return e.dispatch = a, [t.memoizedState, a];
    },
    useDebugValue: _d,
    useDeferredValue: function(t, e) {
      var a = Ee();
      return Ad(a, t, e);
    },
    useTransition: function() {
      var t = vr(!1);
      return t = Wg.bind(
        null,
        K,
        t.queue,
        !0,
        !1
      ), Ee().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, e, a) {
      var l = K, n = Ee();
      if (W) {
        if (a === void 0)
          throw Error(S(407));
        a = a();
      } else {
        if (a = e(), gt === null)
          throw Error(S(349));
        (at & 127) !== 0 || Mg(l, e, a);
      }
      n.memoizedState = a;
      var u = { value: a, getSnapshot: e };
      return n.queue = u, _p(Bg.bind(null, l, u, t), [
        t
      ]), l.flags |= 2048, Au(
        9,
        { destroy: void 0 },
        Dg.bind(
          null,
          l,
          u,
          a,
          e
        ),
        null
      ), a;
    },
    useId: function() {
      var t = Ee(), e = gt.identifierPrefix;
      if (W) {
        var a = ja, l = La;
        a = (l & ~(1 << 32 - Ze(l) - 1)).toString(32) + a, e = "_" + e + "R_" + a, a = qc++, 0 < a && (e += "H" + a.toString(32)), e += "_";
      } else
        a = bS++, e = "_" + e + "r_" + a.toString(32) + "_";
      return t.memoizedState = e;
    },
    useHostTransitionStatus: Md,
    useFormState: kp,
    useActionState: kp,
    useOptimistic: function(t) {
      var e = Ee();
      e.memoizedState = e.baseState = t;
      var a = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: null,
        lastRenderedState: null
      };
      return e.queue = a, e = Dd.bind(
        null,
        K,
        !0,
        a
      ), a.dispatch = e, [t, e];
    },
    useMemoCache: kd,
    useCacheRefresh: function() {
      return Ee().memoizedState = zS.bind(
        null,
        K
      );
    },
    useEffectEvent: function(t) {
      var e = Ee(), a = { impl: t };
      return e.memoizedState = a, function() {
        if ((ct & 2) !== 0)
          throw Error(S(440));
        return a.impl.apply(void 0, arguments);
      };
    }
  }, uy = {
    readContext: ne,
    use: ss,
    useCallback: $g,
    useContext: ne,
    useEffect: Cd,
    useImperativeHandle: Zg,
    useInsertionEffect: Qg,
    useLayoutEffect: Xg,
    useMemo: Kg,
    useReducer: dc,
    useRef: Yg,
    useState: function() {
      return dc(sl);
    },
    useDebugValue: _d,
    useDeferredValue: function(t, e) {
      var a = qt();
      return Jg(
        a,
        vt.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = dc(sl)[0], e = qt().memoizedState;
      return [
        typeof t == "boolean" ? t : uo(t),
        e
      ];
    },
    useSyncExternalStore: Ag,
    useId: Pg,
    useHostTransitionStatus: Md,
    useFormState: Op,
    useActionState: Op,
    useOptimistic: function(t, e) {
      var a = qt();
      return Hg(a, vt, t, e);
    },
    useMemoCache: kd,
    useCacheRefresh: ty,
    useEffectEvent: Gg
  }, OS = {
    readContext: ne,
    use: ss,
    useCallback: $g,
    useContext: ne,
    useEffect: Cd,
    useImperativeHandle: Zg,
    useInsertionEffect: Qg,
    useLayoutEffect: Xg,
    useMemo: Kg,
    useReducer: Cf,
    useRef: Yg,
    useState: function() {
      return Cf(sl);
    },
    useDebugValue: _d,
    useDeferredValue: function(t, e) {
      var a = qt();
      return vt === null ? Ad(a, t, e) : Jg(
        a,
        vt.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = Cf(sl)[0], e = qt().memoizedState;
      return [
        typeof t == "boolean" ? t : uo(t),
        e
      ];
    },
    useSyncExternalStore: Ag,
    useId: Pg,
    useHostTransitionStatus: Md,
    useFormState: Cp,
    useActionState: Cp,
    useOptimistic: function(t, e) {
      var a = qt();
      return vt !== null ? Hg(a, vt, t, e) : (a.baseState = t, [t, a.queue.dispatch]);
    },
    useMemoCache: kd,
    useCacheRefresh: ty,
    useEffectEvent: Gg
  };
  function _f(t, e, a, l) {
    e = t.memoizedState, a = a(l, e), a = a == null ? e : yt({}, e, a), t.memoizedState = a, t.lanes === 0 && (t.updateQueue.baseState = a);
  }
  var br = {
    enqueueSetState: function(t, e, a) {
      t = t._reactInternals;
      var l = $e(), n = Ql(l);
      n.payload = e, a != null && (n.callback = a), e = Xl(t, n, l), e !== null && (Re(e, t, l), Oi(e, t, l));
    },
    enqueueReplaceState: function(t, e, a) {
      t = t._reactInternals;
      var l = $e(), n = Ql(l);
      n.tag = 1, n.payload = e, a != null && (n.callback = a), e = Xl(t, n, l), e !== null && (Re(e, t, l), Oi(e, t, l));
    },
    enqueueForceUpdate: function(t, e) {
      t = t._reactInternals;
      var a = $e(), l = Ql(a);
      l.tag = 2, e != null && (l.callback = e), e = Xl(t, l, a), e !== null && (Re(e, t, a), Oi(e, t, a));
    }
  };
  function Ap(t, e, a, l, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(l, u, i) : e.prototype && e.prototype.isPureReactComponent ? !Li(a, l) || !Li(n, u) : !0;
  }
  function Mp(t, e, a, l) {
    t = e.state, typeof e.componentWillReceiveProps == "function" && e.componentWillReceiveProps(a, l), typeof e.UNSAFE_componentWillReceiveProps == "function" && e.UNSAFE_componentWillReceiveProps(a, l), e.state !== t && br.enqueueReplaceState(e, e.state, null);
  }
  function Un(t, e) {
    var a = e;
    if ("ref" in e) {
      a = {};
      for (var l in e)
        l !== "ref" && (a[l] = e[l]);
    }
    if (t = t.defaultProps) {
      a === e && (a = yt({}, a));
      for (var n in t)
        a[n] === void 0 && (a[n] = t[n]);
    }
    return a;
  }
  function iy(t) {
    _c(t);
  }
  function oy(t) {
    console.error(t);
  }
  function cy(t) {
    _c(t);
  }
  function jc(t, e) {
    try {
      var a = t.onUncaughtError;
      a(e.value, { componentStack: e.stack });
    } catch (l) {
      setTimeout(function() {
        throw l;
      });
    }
  }
  function Dp(t, e, a) {
    try {
      var l = t.onCaughtError;
      l(a.value, {
        componentStack: a.stack,
        errorBoundary: e.tag === 1 ? e.stateNode : null
      });
    } catch (n) {
      setTimeout(function() {
        throw n;
      });
    }
  }
  function Nr(t, e, a) {
    return a = Ql(a), a.tag = 3, a.payload = { element: null }, a.callback = function() {
      jc(t, e);
    }, a;
  }
  function sy(t) {
    return t = Ql(t), t.tag = 3, t;
  }
  function fy(t, e, a, l) {
    var n = a.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = l.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        Dp(e, a, l);
      };
    }
    var i = a.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      Dp(e, a, l), typeof n != "function" && ($l === null ? $l = /* @__PURE__ */ new Set([this]) : $l.add(this));
      var o = l.stack;
      this.componentDidCatch(l.value, {
        componentStack: o !== null ? o : ""
      });
    });
  }
  function CS(t, e, a, l, n) {
    if (a.flags |= 32768, l !== null && typeof l == "object" && typeof l.then == "function") {
      if (e = a.alternate, e !== null && An(
        e,
        a,
        n,
        !0
      ), a = ce.current, a !== null) {
        switch (a.tag) {
          case 31:
          case 13:
          case 19:
            return he === null ? Kc() : a.alternate === null && xt === 0 && (xt = 3), a.flags &= -257, a.flags |= 65536, a.lanes = n, l === Rc ? a.flags |= 16384 : (e = a.updateQueue, e === null ? a.updateQueue = /* @__PURE__ */ new Set([l]) : e.add(l), Hf(t, l, n)), !1;
          case 22:
            return a.flags |= 65536, l === Rc ? a.flags |= 16384 : (e = a.updateQueue, e === null ? (e = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([l])
            }, a.updateQueue = e) : (a = e.retryQueue, a === null ? e.retryQueue = /* @__PURE__ */ new Set([l]) : a.add(l)), Hf(t, l, n)), !1;
        }
        throw Error(S(435, a.tag));
      }
      return Hf(t, l, n), Kc(), !1;
    }
    if (W)
      return e = ce.current, e !== null ? ((e.flags & 65536) === 0 && (e.flags |= 256), e.flags |= 65536, e.lanes = n, l !== cr && (t = Error(S(422), { cause: l }), Yi(ua(t, a)))) : (l !== cr && (e = Error(S(423), {
        cause: l
      }), Yi(
        ua(e, a)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, l = ua(l, a), n = Nr(
        t.stateNode,
        l,
        n
      ), Of(t, n), xt !== 4 && (xt = 2)), !1;
    var u = Error(S(520), { cause: l });
    if (u = ua(u, a), Ri === null ? Ri = [u] : Ri.push(u), xt !== 4 && (xt = 2), e === null) return !0;
    l = ua(l, a), a = e;
    do {
      switch (a.tag) {
        case 3:
          return a.flags |= 65536, t = n & -n, a.lanes |= t, t = Nr(a.stateNode, l, t), Of(a, t), !1;
        case 1:
          if (e = a.type, u = a.stateNode, (a.flags & 128) === 0 && (typeof e.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && ($l === null || !$l.has(u))))
            return a.flags |= 65536, n &= -n, a.lanes |= n, n = sy(n), fy(
              n,
              t,
              a,
              l
            ), Of(a, n), !1;
          break;
        case 22:
          if (a.memoizedState !== null)
            return a.flags |= 65536, !1;
      }
      a = a.return;
    } while (a !== null);
    return !1;
  }
  var Bd = Error(S(461)), Qt = !1;
  function Xt(t, e, a, l) {
    e.child = t === null ? Eg(e, null, a, l) : Bn(
      e,
      t.child,
      a,
      l
    );
  }
  function Bp(t, e, a, l, n) {
    a = a.render;
    var u = e.ref;
    if ("ref" in l) {
      var i = {};
      for (var o in l)
        o !== "ref" && (i[o] = l[o]);
    } else i = l;
    return Mn(e), l = wd(
      t,
      e,
      a,
      i,
      u,
      n
    ), o = Td(), t !== null && !Qt ? (Ed(t, e, n), fl(t, e, n)) : (W && o && is(e), e.flags |= 1, Xt(t, e, l, n), e.child);
  }
  function Rp(t, e, a, l, n) {
    if (t === null) {
      var u = a.type;
      return typeof u == "function" && !md(u) && u.defaultProps === void 0 && a.compare === null ? (e.tag = 15, e.type = u, ry(
        t,
        e,
        u,
        l,
        n
      )) : (t = sc(
        a.type,
        null,
        l,
        e,
        e.mode,
        n
      ), t.ref = e.ref, t.return = e, e.child = t);
    }
    if (u = t.child, !Ud(t, n)) {
      var i = u.memoizedProps;
      if (a = a.compare, a = a !== null ? a : Li, a(i, l) && t.ref === e.ref)
        return fl(t, e, n);
    }
    return e.flags |= 1, t = nl(u, l), t.ref = e.ref, t.return = e, e.child = t;
  }
  function ry(t, e, a, l, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (Li(u, l) && t.ref === e.ref)
        if (Qt = !1, e.pendingProps = l = u, Ud(t, n))
          (t.flags & 131072) !== 0 && (Qt = !0);
        else
          return e.lanes = t.lanes, fl(t, e, n);
    }
    return Sr(
      t,
      e,
      a,
      l,
      n
    );
  }
  function dy(t, e, a, l) {
    var n = l.children, u = t !== null ? t.memoizedState : null;
    if (t === null && e.stateNode === null && (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), l.mode === "hidden") {
      if ((e.flags & 128) !== 0) {
        if (u = u !== null ? u.baseLanes | a : a, t !== null) {
          for (l = e.child = t.child, n = 0; l !== null; )
            n = n | l.lanes | l.childLanes, l = l.sibling;
          l = n & ~u;
        } else l = 0, e.child = null;
        return Up(
          t,
          e,
          u,
          a,
          l
        );
      }
      if ((a & 536870912) !== 0)
        e.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && rc(
          e,
          u !== null ? u.cachePool : null
        ), u !== null ? Tp(e, u) : hr(), Og(e);
      else
        return l = e.lanes = 536870912, Up(
          t,
          e,
          u !== null ? u.baseLanes | a : a,
          a,
          l
        );
    } else
      u !== null ? (rc(e, u.cachePool), Tp(e, u), Zl(), e.memoizedState = null) : (t !== null && rc(e, null), hr(), Zl());
    return Xt(t, e, n, a), e.child;
  }
  function Mi(t, e) {
    return t !== null && t.tag === 22 || e.stateNode !== null || (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), e.sibling;
  }
  function Up(t, e, a, l, n) {
    var u = vd();
    return u = u === null ? null : { parent: Gt._currentValue, pool: u }, e.memoizedState = {
      baseLanes: a,
      cachePool: u
    }, t !== null && rc(e, null), hr(), Og(e), t !== null && An(t, e, l, !0), e.childLanes = n, null;
  }
  function hc(t, e) {
    return e = ds(
      { mode: e.mode, children: e.children },
      t.mode
    ), e.ref = t.ref, t.child = e, e.return = t, e;
  }
  function Hp(t, e, a) {
    return Bn(e, t.child, null, a), t = hc(e, e.pendingProps), t.flags |= 2, Ye(e), e.memoizedState = null, t;
  }
  function _S(t, e, a) {
    var l = e.pendingProps, n = (e.flags & 128) !== 0;
    if (e.flags &= -129, t === null) {
      if (W) {
        if (l.mode === "hidden")
          return t = hc(e, l), e.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, Mi(null, t);
        if (pr(e), (t = Et) ? (t = d0(
          t,
          ia
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Fl !== null ? { id: La, overflow: ja } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = gg(t), a.return = e, e.child = a, It = e, Et = null)) : t = null, t === null) throw Il(e);
        return e.lanes = 536870912, null;
      }
      return hc(e, l);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (pr(e), n)
        if (e.flags & 256)
          e.flags &= -257, e = Hp(
            t,
            e,
            a
          );
        else if (e.memoizedState !== null)
          e.child = t.child, e.flags |= 128, e = null;
        else throw Error(S(558));
      else if (Qt || An(t, e, a, !1), n = (a & t.childLanes) !== 0, Qt || n) {
        if (Pl.current === null) {
          if (l = gt, l !== null && (i = Gv(l, a), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, jn(t, i), Re(l, t, i), Bd;
          Kc();
        }
        e = Hp(
          t,
          e,
          a
        );
      } else
        t = u.treeContext, Et = oa(i.nextSibling), It = e, W = !0, Gl = null, ia = !1, t !== null && bg(e, t), e = hc(e, l), e.flags |= 134221824;
      return e;
    }
    return t = nl(t.child, {
      mode: l.mode,
      children: l.children
    }), t.ref = e.ref, e.child = t, t.return = e, t;
  }
  function au(t, e) {
    var a = e.ref;
    if (a === null)
      t !== null && t.ref !== null && (e.flags |= 4194816);
    else {
      if (typeof a != "function" && typeof a != "object")
        throw Error(S(284));
      (t === null || t.ref !== a) && (e.flags |= 4194816);
    }
  }
  function Sr(t, e, a, l, n) {
    return Mn(e), a = wd(
      t,
      e,
      a,
      l,
      void 0,
      n
    ), l = Td(), t !== null && !Qt ? (Ed(t, e, n), fl(t, e, n)) : (W && l && is(e), e.flags |= 1, Xt(t, e, a, n), e.child);
  }
  function xp(t, e, a, l, n, u) {
    return Mn(e), e.updateQueue = null, a = _g(
      e,
      l,
      a,
      n
    ), Cg(t), l = Td(), t !== null && !Qt ? (Ed(t, e, u), fl(t, e, u)) : (W && l && is(e), e.flags |= 1, Xt(t, e, a, u), e.child);
  }
  function qp(t, e, a, l, n) {
    if (Mn(e), e.stateNode === null) {
      var u = mu, i = a.contextType;
      typeof i == "object" && i !== null && (u = ne(i)), u = new a(l, u), e.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = br, e.stateNode = u, u._reactInternals = e, u = e.stateNode, u.props = l, u.state = e.memoizedState, u.refs = {}, yd(e), i = a.contextType, u.context = typeof i == "object" && i !== null ? ne(i) : mu, u.state = e.memoizedState, i = a.getDerivedStateFromProps, typeof i == "function" && (_f(
        e,
        a,
        i,
        l
      ), u.state = e.memoizedState), typeof a.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && br.enqueueReplaceState(u, u.state, null), _i(e, l, u, n), Ci(), u.state = e.memoizedState), typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !0;
    } else if (t === null) {
      u = e.stateNode;
      var o = e.memoizedProps, c = Un(a, o);
      u.props = c;
      var s = u.context, f = a.contextType;
      i = mu, typeof f == "object" && f !== null && (i = ne(f));
      var m = a.getDerivedStateFromProps;
      f = typeof m == "function" || typeof u.getSnapshotBeforeUpdate == "function", o = e.pendingProps !== o, f || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (o || s !== i) && Mp(
        e,
        u,
        l,
        i
      ), Bl = !1;
      var d = e.memoizedState;
      u.state = d, _i(e, l, u, n), Ci(), s = e.memoizedState, o || d !== s || Bl ? (typeof m == "function" && (_f(
        e,
        a,
        m,
        l
      ), s = e.memoizedState), (c = Bl || Ap(
        e,
        a,
        c,
        l,
        d,
        s,
        i
      )) ? (f || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (e.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), e.memoizedProps = l, e.memoizedState = s), u.props = l, u.state = s, u.context = i, l = c) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !1);
    } else {
      u = e.stateNode, dr(t, e), i = e.memoizedProps, f = Un(a, i), u.props = f, m = e.pendingProps, d = u.context, s = a.contextType, c = mu, typeof s == "object" && s !== null && (c = ne(s)), o = a.getDerivedStateFromProps, (s = typeof o == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== m || d !== c) && Mp(
        e,
        u,
        l,
        c
      ), Bl = !1, d = e.memoizedState, u.state = d, _i(e, l, u, n), Ci();
      var p = e.memoizedState;
      i !== m || d !== p || Bl || t !== null && t.dependencies !== null && Bc(t.dependencies) ? (typeof o == "function" && (_f(
        e,
        a,
        o,
        l
      ), p = e.memoizedState), (f = Bl || Ap(
        e,
        a,
        f,
        l,
        d,
        p,
        c
      ) || t !== null && t.dependencies !== null && Bc(t.dependencies)) ? (s || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(l, p, c), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        l,
        p,
        c
      )), typeof u.componentDidUpdate == "function" && (e.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (e.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), e.memoizedProps = l, e.memoizedState = p), u.props = l, u.state = p, u.context = c, l = f) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), l = !1);
    }
    return u = l, au(t, e), l = (e.flags & 128) !== 0, u || l ? (u = e.stateNode, a = l && typeof a.getDerivedStateFromError != "function" ? null : u.render(), e.flags |= 1, t !== null && l ? (e.child = Bn(
      e,
      t.child,
      null,
      n
    ), e.child = Bn(
      e,
      null,
      a,
      n
    )) : Xt(t, e, a, n), e.memoizedState = u.state, t = e.child) : t = fl(
      t,
      e,
      n
    ), t;
  }
  function Lp(t, e, a, l) {
    return _n(), e.flags |= 256, Xt(t, e, a, l), e.child;
  }
  var wr = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function Tr(t) {
    return { baseLanes: t, cachePool: Sg() };
  }
  function Er(t, e, a) {
    return t = t !== null ? t.childLanes & ~a : 0, e && (t |= Qe), t;
  }
  function my(t, e, a) {
    var l = e.pendingProps, n = !1, u = (e.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (ie.current & 2) !== 0), i && (n = !0, e.flags &= -129), i = (e.flags & 32) !== 0, e.flags &= -33, t === null) {
      if (W) {
        if (n ? Vl(e) : Zl(), (t = Et) ? (t = d0(
          t,
          ia
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Fl !== null ? { id: La, overflow: ja } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = gg(t), a.return = e, e.child = a, It = e, Et = null)) : t = null, t === null) throw Il(e);
        return $d(t) ? e.lanes = 32 : e.lanes = 536870912, null;
      }
      return u = l.children, l = l.fallback, n ? (Zl(), n = e.mode, u = ds(
        { mode: "hidden", children: u },
        n
      ), l = zn(
        l,
        n,
        a,
        null
      ), u.return = e, l.return = e, u.sibling = l, e.child = u, l = e.child, l.memoizedState = Tr(a), l.childLanes = Er(
        t,
        i,
        a
      ), e.memoizedState = wr, Mi(null, l)) : (Vl(e), Rd(e, u));
    }
    var o = t.memoizedState;
    if (o !== null) {
      var c = o.dehydrated;
      if (c !== null)
        return AS(
          t,
          e,
          u,
          i,
          l,
          c,
          o,
          a
        );
    }
    return n ? (Zl(), n = l.fallback, u = e.mode, o = t.child, c = o.sibling, l = nl(o, {
      mode: "hidden",
      children: l.children
    }), l.subtreeFlags = o.subtreeFlags & 1206910976, c !== null ? n = nl(c, n) : (n = zn(
      n,
      u,
      a,
      null
    ), n.flags |= 2), n.return = e, l.return = e, l.sibling = n, e.child = l, Mi(null, l), l = e.child, n = t.child.memoizedState, n === null ? n = Tr(a) : (u = n.cachePool, u !== null ? (o = Gt._currentValue, u = u.parent !== o ? { parent: o, pool: o } : u) : u = Sg(), n = {
      baseLanes: n.baseLanes | a,
      cachePool: u
    }), l.memoizedState = n, l.childLanes = Er(
      t,
      i,
      a
    ), e.memoizedState = wr, Mi(t.child, l)) : (Vl(e), a = t.child, t = a.sibling, a = nl(a, {
      mode: "visible",
      children: l.children
    }), a.return = e, a.sibling = null, t !== null && (i = e.deletions, i === null ? (e.deletions = [t], e.flags |= 16) : i.push(t)), e.child = a, e.memoizedState = null, a);
  }
  function Rd(t, e) {
    return e = ds(
      { mode: "visible", children: e },
      t.mode
    ), e.return = t, t.child = e;
  }
  function ds(t, e) {
    return t = Be(22, t, null, e), t.lanes = 0, t;
  }
  function Jo(t, e, a) {
    return Bn(e, t.child, null, a), t = Rd(
      e,
      e.pendingProps.children
    ), t.flags |= 2, e.memoizedState = null, t;
  }
  function AS(t, e, a, l, n, u, i, o) {
    if (a)
      return e.flags & 256 ? (Vl(e), e.flags &= -257, Jo(
        t,
        e,
        o
      )) : e.memoizedState !== null ? (Zl(), e.child = t.child, e.flags |= 128, null) : (Zl(), u = n.fallback, i = e.mode, n = ds(
        { mode: "visible", children: n.children },
        i
      ), u = zn(
        u,
        i,
        o,
        null
      ), u.flags |= 2, n.return = e, u.return = e, n.sibling = u, e.child = n, Bn(e, t.child, null, o), n = e.child, n.memoizedState = Tr(o), n.childLanes = Er(
        t,
        l,
        o
      ), e.memoizedState = wr, Mi(null, n));
    if (Vl(e), $d(u)) {
      if (l = u.nextSibling && u.nextSibling.dataset, l) var c = l.dgst;
      return l = c, l !== "" && (n = Error(S(419)), n.stack = "", n.digest = l, Yi({ value: n, source: null, stack: null })), Jo(
        t,
        e,
        o
      );
    }
    if (Qt || An(t, e, o, !1), l = (o & t.childLanes) !== 0, Qt || l) {
      if (Pl.current !== null)
        return Jo(
          t,
          e,
          o
        );
      if (l = gt, l !== null && (n = Gv(
        l,
        o
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, jn(t, n), Re(l, t, n), Bd;
      return Jr(u) || Kc(), Jo(
        t,
        e,
        o
      );
    }
    return Jr(u) ? (e.flags |= 192, e.child = t.child, null) : (t = i.treeContext, Et = oa(u.nextSibling), It = e, W = !0, Gl = null, ia = !1, t !== null && bg(e, t), e = Rd(
      e,
      n.children
    ), e.flags |= 134221824, e);
  }
  function jp(t, e, a) {
    t.lanes |= e;
    var l = t.alternate;
    l !== null && (l.lanes |= e), fc(t.return, e, a);
  }
  function Yp(t) {
    for (var e = null; t !== null; ) {
      var a = t.alternate;
      a !== null && Hc(a) === null && (e = t), t = t.sibling;
    }
    return e;
  }
  function Wo(t, e, a, l, n, u) {
    var i = t.memoizedState;
    i === null ? t.memoizedState = {
      isBackwards: e,
      rendering: null,
      renderingStartTime: 0,
      last: l,
      tail: a,
      tailMode: n,
      treeForkCount: u
    } : (i.isBackwards = e, i.rendering = null, i.renderingStartTime = 0, i.last = l, i.tail = a, i.tailMode = n, i.treeForkCount = u);
  }
  function Af(t) {
    var e = t.child;
    for (t.child = null; e !== null; ) {
      var a = e.sibling;
      e.sibling = t.child, t.child = e, e = a;
    }
  }
  function zr(t, e, a) {
    var l = e.pendingProps, n = l.revealOrder, u = l.tail;
    l = l.children;
    var i = ie.current;
    if (e.flags & 128)
      return Qi(e, i), null;
    var o = (i & 2) !== 0;
    if (o ? (i = i & 1 | 2, e.flags |= 128) : i &= 1, Qi(e, i), n === "backwards" && t !== null ? (Af(t), Xt(t, e, l, a), Af(t)) : Xt(t, e, l, a), l = W ? ji : 0, !o && t !== null && (t.flags & 128) !== 0)
      t: for (t = e.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && jp(t, a, e);
        else if (t.tag === 19)
          jp(t, a, e);
        else if (t.child !== null) {
          t.child.return = t, t = t.child;
          continue;
        }
        if (t === e) break t;
        for (; t.sibling === null; ) {
          if (t.return === null || t.return === e)
            break t;
          t = t.return;
        }
        t.sibling.return = t.return, t = t.sibling;
      }
    switch (n) {
      case "backwards":
        a = Yp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null, Af(e)), Wo(
          e,
          !0,
          n,
          null,
          u,
          l
        );
        break;
      case "unstable_legacy-backwards":
        for (a = null, n = e.child, e.child = null; n !== null; ) {
          if (t = n.alternate, t !== null && Hc(t) === null) {
            e.child = n;
            break;
          }
          t = n.sibling, n.sibling = a, a = n, n = t;
        }
        Wo(
          e,
          !0,
          a,
          null,
          u,
          l
        );
        break;
      case "together":
        Wo(
          e,
          !1,
          null,
          null,
          void 0,
          l
        );
        break;
      case "independent":
        e.memoizedState = null;
        break;
      default:
        a = Yp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null), Wo(
          e,
          !1,
          n,
          a,
          u,
          l
        );
    }
    return e.child;
  }
  function Gp(t, e, a) {
    var l = e.pendingProps;
    return xl(e, e.type, l.value), Xt(t, e, l.children, a), e.child;
  }
  function fl(t, e, a) {
    if (t !== null && (e.dependencies = t.dependencies), en |= e.lanes, (a & e.childLanes) === 0)
      if (t !== null) {
        if (An(
          t,
          e,
          a,
          !1
        ), (a & e.childLanes) === 0)
          return null;
      } else return null;
    if (t !== null && e.child !== t.child)
      throw Error(S(153));
    if (e.child !== null) {
      for (t = e.child, a = nl(t, t.pendingProps), e.child = a, a.return = e; t.sibling !== null; )
        t = t.sibling, a = a.sibling = nl(t, t.pendingProps), a.return = e;
      a.sibling = null;
    }
    return e.child;
  }
  function Ud(t, e) {
    return (t.lanes & e) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && Bc(t)));
  }
  function MS(t, e, a) {
    switch (e.tag) {
      case 3:
        zc(e, e.stateNode.containerInfo), xl(e, Gt, t.memoizedState.cache), _n();
        break;
      case 27:
      case 5:
        If(e);
        break;
      case 4:
        zc(e, e.stateNode.containerInfo);
        break;
      case 10:
        xl(
          e,
          e.type,
          e.memoizedProps.value
        );
        break;
      case 31:
        if (e.memoizedState !== null)
          return e.flags |= 128, pr(e), null;
        break;
      case 13:
        var l = e.memoizedState;
        if (l !== null) {
          if (l.dehydrated !== null)
            return Vl(e), e.flags |= 128, null;
          l = An(
            t,
            e,
            a,
            !1
          );
          var n = e.child.childLanes;
          return l || (a & n) !== 0 ? my(t, e, a) : (Vl(e), t = fl(
            t,
            e,
            a
          ), t !== null ? t.sibling : null);
        }
        Vl(e);
        break;
      case 19:
        if (e.flags & 128)
          return zr(
            t,
            e,
            a
          );
        if (n = (t.flags & 128) !== 0, l = (a & e.childLanes) !== 0, l || (An(
          t,
          e,
          a,
          !1
        ), l = (a & e.childLanes) !== 0), n) {
          if (l)
            return zr(
              t,
              e,
              a
            );
          e.flags |= 128;
        }
        if (n = e.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), Qi(e, ie.current), l) break;
        return null;
      case 22:
        return e.lanes = 0, dy(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        xl(e, Gt, t.memoizedState.cache);
    }
    return fl(t, e, a);
  }
  function hy(t, e, a) {
    if (t !== null)
      if (t.memoizedProps !== e.pendingProps)
        Qt = !0;
      else {
        if (!Ud(t, a) && (e.flags & 128) === 0)
          return Qt = !1, MS(
            t,
            e,
            a
          );
        Qt = (t.flags & 131072) !== 0;
      }
    else
      Qt = !1, W && (e.flags & 1048576) !== 0 && yg(e, ji, e.index);
    switch (e.lanes = 0, e.tag) {
      case 16:
        t: {
          var l = e.pendingProps;
          if (t = Nn(e.elementType), e.type = t, typeof t == "function")
            md(t) ? (l = Un(t, l), e.tag = 1, e = qp(
              null,
              e,
              t,
              l,
              a
            )) : (e.tag = 0, e = Sr(
              null,
              e,
              t,
              l,
              a
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === td) {
                e.tag = 11, e = Bp(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === ed) {
                e.tag = 14, e = Rp(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === xa) {
                e.tag = 10, e.type = t, e = Gp(
                  null,
                  e,
                  a
                );
                break t;
              }
            }
            throw e = Wf(t) || t, Error(S(306, e, ""));
          }
        }
        return e;
      case 0:
        return Sr(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 1:
        return l = e.type, n = Un(
          l,
          e.pendingProps
        ), qp(
          t,
          e,
          l,
          n,
          a
        );
      case 3:
        t: {
          if (zc(
            e,
            e.stateNode.containerInfo
          ), t === null) throw Error(S(387));
          l = e.pendingProps;
          var u = e.memoizedState;
          n = u.element, dr(t, e), _i(e, l, null, a);
          var i = e.memoizedState;
          if (l = i.cache, xl(e, Gt, l), l !== u.cache && fr(
            e,
            [Gt],
            a,
            !0
          ), Ci(), l = i.element, u.isDehydrated)
            if (u = {
              element: l,
              isDehydrated: !1,
              cache: i.cache
            }, e.updateQueue.baseState = u, e.memoizedState = u, e.flags & 256) {
              e = Lp(
                t,
                e,
                l,
                a
              );
              break t;
            } else if (l !== n) {
              n = ua(
                Error(S(424)),
                e
              ), Yi(n), e = Lp(
                t,
                e,
                l,
                a
              );
              break t;
            } else
              for (t = e.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, Et = oa(t.firstChild), It = e, W = !0, Gl = null, ia = !0, a = Eg(
                e,
                null,
                l,
                a
              ), e.child = a; a; )
                a.flags = a.flags & -3 | 134221824, a = a.sibling;
          else {
            if (_n(), l === n) {
              e = fl(
                t,
                e,
                a
              );
              break t;
            }
            Xt(t, e, l, a);
          }
          e = e.child;
        }
        return e;
      case 26:
        return au(t, e), t === null ? (a = pv(
          e.type,
          null,
          e.pendingProps,
          null
        )) ? e.memoizedState = a : W || (e.stateNode = l0(
          e.type,
          e.pendingProps,
          Yl.current,
          e
        )) : e.memoizedState = pv(
          e.type,
          t.memoizedProps,
          e.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return If(e), t === null && W && (l = e.stateNode = m0(
          e.type,
          e.pendingProps,
          Yl.current
        ), It = e, ia = !0, n = Et, ln(e.type) ? (Wr = n, Et = oa(l.firstChild)) : Et = n), Xt(
          t,
          e,
          e.pendingProps.children,
          a
        ), au(t, e), t === null && (e.flags |= 4194304), e.child;
      case 5:
        return t === null && W && ((n = l = Et) && (l = Tw(
          l,
          e.type,
          e.pendingProps,
          ia
        ), l !== null ? (e.stateNode = l, It = e, Et = oa(l.firstChild), ia = !1, n = !0) : n = !1), n || Il(e)), If(e), n = e.type, u = e.pendingProps, i = t !== null ? t.memoizedProps : null, l = u.children, Zr(n, u) ? l = null : i !== null && Zr(n, i) && (e.flags |= 32), e.memoizedState !== null && (n = wd(
          t,
          e,
          NS,
          null,
          null,
          a
        ), xu._currentValue = n), au(t, e), Xt(t, e, l, a), e.child;
      case 6:
        return t === null && W && ((t = a = Et) && (a = Ew(
          a,
          e.pendingProps,
          ia
        ), a !== null ? (e.stateNode = a, It = e, Et = null, t = !0) : t = !1), t || Il(e)), null;
      case 13:
        return my(t, e, a);
      case 4:
        return zc(
          e,
          e.stateNode.containerInfo
        ), l = e.pendingProps, t === null ? e.child = Bn(
          e,
          null,
          l,
          a
        ) : Xt(t, e, l, a), e.child;
      case 11:
        return Bp(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 7:
        return l = e.pendingProps, au(t, e), Xt(t, e, l, a), e.child;
      case 8:
        return Xt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 12:
        return Xt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 10:
        return Gp(t, e, a);
      case 9:
        return n = e.type._context, l = e.pendingProps.children, Mn(e), n = ne(n), l = l(n), e.flags |= 1, Xt(t, e, l, a), e.child;
      case 14:
        return Rp(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 15:
        return ry(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 19:
        return zr(t, e, a);
      case 31:
        return _S(t, e, a);
      case 22:
        return dy(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        return Mn(e), l = ne(Gt), t === null ? (n = vd(), n === null && (n = gt, u = pd(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= a), n = u), e.memoizedState = { parent: l, cache: n }, yd(e), xl(e, Gt, n)) : ((t.lanes & a) !== 0 && (dr(t, e), _i(e, null, null, a), Ci()), n = t.memoizedState, u = e.memoizedState, n.parent !== l ? (n = { parent: l, cache: l }, e.memoizedState = n, e.lanes === 0 && (e.memoizedState = e.updateQueue.baseState = n), xl(e, Gt, l)) : (l = u.cache, xl(e, Gt, l), l !== n.cache && fr(
          e,
          [Gt],
          a,
          !0
        ))), Xt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 30:
        return e.stateNode === null && (e.stateNode = {
          autoName: null,
          paired: null,
          clones: null,
          ref: null
        }), l = e.pendingProps, l.name != null && l.name !== "auto" ? e.flags |= t === null ? 18882560 : 18874368 : W && is(e), t !== null && t.memoizedProps.name !== l.name ? e.flags |= 4194816 : au(t, e), Xt(t, e, l.children, a), e.child;
      case 29:
        throw e.pendingProps;
    }
    throw Error(S(156, e.tag));
  }
  function el(t) {
    t.flags |= 4;
  }
  function Mf(t, e, a, l, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = a === null ? yv(e, l) : yv(e, l) && (l.src !== a.src || l.srcSet !== a.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (Qy()) t.flags |= 8192;
        else
          throw On = Rc, gd;
    } else t.flags &= -16777217;
  }
  function Qp(t, e) {
    if (e.type !== "stylesheet" || (e.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !g0(e))
      if (Qy()) t.flags |= 8192;
      else
        throw On = Rc, gd;
  }
  function Fo(t, e) {
    e !== null && (t.flags |= 4), t.flags & 16384 && (e = t.tag !== 22 ? Lv() : 536870912, t.lanes |= e, Mu |= e);
  }
  function hi(t, e) {
    if (!W)
      switch (t.tailMode) {
        case "visible":
          break;
        case "collapsed":
          for (var a = t.tail, l = null; a !== null; )
            a.alternate !== null && (l = a), a = a.sibling;
          l === null ? e || t.tail === null ? t.tail = null : t.tail.sibling = null : l.sibling = null;
          break;
        default:
          for (e = t.tail, a = null; e !== null; )
            e.alternate !== null && (a = e), e = e.sibling;
          a === null ? t.tail = null : a.sibling = null;
      }
  }
  function Tt(t) {
    var e = t.alternate !== null && t.alternate.child === t.child, a = 0, l = 0;
    if (e)
      for (var n = t.child; n !== null; )
        a |= n.lanes | n.childLanes, l |= n.subtreeFlags & 1206910976, l |= n.flags & 1206910976, n.return = t, n = n.sibling;
    else
      for (n = t.child; n !== null; )
        a |= n.lanes | n.childLanes, l |= n.subtreeFlags, l |= n.flags, n.return = t, n = n.sibling;
    return t.subtreeFlags |= l, t.childLanes = a, e;
  }
  function DS(t, e, a) {
    var l = e.pendingProps;
    switch (hd(e), e.tag) {
      case 16:
      case 15:
      case 0:
      case 11:
      case 7:
      case 8:
      case 12:
      case 9:
      case 14:
        return Tt(e), null;
      case 1:
        return Tt(e), null;
      case 3:
        return a = e.stateNode, l = null, t !== null && (l = t.memoizedState.cache), e.memoizedState.cache !== l && (e.flags |= 2048), ul(Gt), Ou(), a.pendingContext && (a.context = a.pendingContext, a.pendingContext = null), (t === null || t.child === null) && (tu(e) ? el(e) : t === null || t.memoizedState.isDehydrated && (e.flags & 256) === 0 || (e.flags |= 1024, kf())), Tt(e), null;
      case 26:
        var n = e.type, u = e.memoizedState;
        return t === null ? (el(e), u !== null ? (Tt(e), Qp(e, u)) : (Tt(e), Mf(
          e,
          n,
          null,
          l,
          a
        ))) : u ? u !== t.memoizedState ? (el(e), Tt(e), Qp(e, u)) : (Tt(e), e.flags &= -16777217) : (t = t.memoizedProps, t !== l && el(e), Tt(e), Mf(
          e,
          n,
          t,
          l,
          a
        )), null;
      case 27:
        if (kc(e), a = Yl.current, n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && el(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(S(166));
            return Tt(e), e.subtreeFlags &= -33554433, null;
          }
          t = Ya.current, tu(e) ? vp(e, t) : (t = m0(n, l, a), e.stateNode = t, el(e));
        }
        return Tt(e), e.subtreeFlags &= -33554433, null;
      case 5:
        if (kc(e), n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && el(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(S(166));
            return Tt(e), e.subtreeFlags &= -33554433, null;
          }
          if (u = Ya.current, tu(e))
            vp(e, u);
          else {
            var i = $i(
              Yl.current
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
                    u = typeof l.is == "string" ? i.createElement("select", {
                      is: l.is
                    }) : i.createElement("select"), l.multiple ? u.multiple = !0 : l.size && (u.size = l.size);
                    break;
                  default:
                    u = typeof l.is == "string" ? i.createElement(n, { is: l.is }) : i.createElement(n);
                }
            }
            u[le] = e, u[He] = l;
            t: for (i = e.child; i !== null; ) {
              if (i.tag === 5 || i.tag === 6)
                u.appendChild(i.stateNode);
              else if (i.tag !== 4 && i.tag !== 27 && i.child !== null) {
                i.child.return = i, i = i.child;
                continue;
              }
              if (i === e) break t;
              for (; i.sibling === null; ) {
                if (i.return === null || i.return === e)
                  break t;
                i = i.return;
              }
              i.sibling.return = i.return, i = i.sibling;
            }
            e.stateNode = u;
            t: switch (oe(u, n, l), n) {
              case "button":
              case "input":
              case "select":
              case "textarea":
                l = !!l.autoFocus;
                break t;
              case "img":
                l = !0;
                break t;
              default:
                l = !1;
            }
            l && el(e);
          }
        }
        return Tt(e), e.subtreeFlags &= -33554433, Mf(
          e,
          e.type,
          t === null ? null : t.memoizedProps,
          e.pendingProps,
          a
        ), null;
      case 6:
        if (t && e.stateNode != null)
          t.memoizedProps !== l && el(e);
        else {
          if (typeof l != "string" && e.stateNode === null)
            throw Error(S(166));
          if (t = Yl.current, tu(e)) {
            if (t = e.stateNode, a = e.memoizedProps, l = null, n = It, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  l = n.memoizedProps;
              }
            t[le] = e, t = !!(t.nodeValue === a || l !== null && l.suppressHydrationWarning === !0 || e0(t.nodeValue, a)), t || Il(e, !0);
          } else
            t = $i(t).createTextNode(
              l
            ), t[le] = e, e.stateNode = t;
        }
        return Tt(e), null;
      case 31:
        if (a = e.memoizedState, t === null || t.memoizedState !== null) {
          if (l = tu(e), a !== null) {
            if (t === null) {
              if (!l) throw Error(S(318));
              if (t = e.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(557));
              t[le] = e;
            } else
              _n(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            Tt(e), t = !1;
          } else
            a = kf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = a), t = !0;
          if (!t)
            return e.flags & 256 ? (Ye(e), e) : (Ye(e), null);
          if ((e.flags & 128) !== 0)
            throw Error(S(558));
        }
        return Tt(e), null;
      case 13:
        if (l = e.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = tu(e), l !== null && l.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(S(318));
              if (n = e.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(S(317));
              n[le] = e;
            } else
              _n(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            Tt(e), n = !1;
          } else
            n = kf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return e.flags & 256 ? (Ye(e), e) : (Ye(e), null);
        }
        return Ye(e), (e.flags & 128) !== 0 ? (e.lanes = a, e) : (a = l !== null, t = t !== null && t.memoizedState !== null, a && (l = e.child, n = null, l.alternate !== null && l.alternate.memoizedState !== null && l.alternate.memoizedState.cachePool !== null && (n = l.alternate.memoizedState.cachePool.pool), u = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (u = l.memoizedState.cachePool.pool), u !== n && (l.flags |= 2048)), a !== t && a && (e.child.flags |= 8192), Fo(e, e.updateQueue), Tt(e), null);
      case 4:
        return Ou(), t === null && Xd(e.stateNode.containerInfo), e.flags |= 67108864, Tt(e), null;
      case 10:
        return ul(e.type), Tt(e), null;
      case 19:
        if (Nd(e), l = e.memoizedState, l === null) return Tt(e), null;
        if (n = (e.flags & 128) !== 0, u = l.rendering, u === null)
          if (n) hi(l, !1);
          else {
            if (xt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = e.child; t !== null; ) {
                if (u = Hc(t), u !== null) {
                  for (e.flags |= 128, hi(l, !1), t = u.updateQueue, e.updateQueue = t, Fo(e, t), e.subtreeFlags = 0, t = a, a = e.child; a !== null; )
                    vg(a, t), a = a.sibling;
                  return Qi(
                    e,
                    ie.current & 1 | 2
                  ), W && al(e, l.treeForkCount), e.child;
                }
                t = t.sibling;
              }
            l.tail !== null && Xe() > Zc && (e.flags |= 128, n = !0, hi(l, !1), e.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = Hc(u), t !== null) {
              if (e.flags |= 128, n = !0, t = t.updateQueue, e.updateQueue = t, Fo(e, t), hi(l, !0), l.tail === null && l.tailMode !== "collapsed" && l.tailMode !== "visible" && !u.alternate && !W)
                return Tt(e), null;
            } else
              2 * Xe() - l.renderingStartTime > Zc && a !== 536870912 && (e.flags |= 128, n = !0, hi(l, !1), e.lanes = 4194304);
          l.isBackwards ? (u.sibling = e.child, e.child = u) : (t = l.last, t !== null ? t.sibling = u : e.child = u, l.last = u);
        }
        if (l.tail !== null) {
          t = l.tail;
          t: {
            for (a = t; a !== null; ) {
              if (a.alternate !== null) {
                a = !1;
                break t;
              }
              a = a.sibling;
            }
            a = !0;
          }
          return l.rendering = t, l.tail = t.sibling, l.renderingStartTime = Xe(), t.sibling = null, u = ie.current, u = n ? u & 1 | 2 : u & 1, l.tailMode === "visible" || l.tailMode === "collapsed" || !a || W ? Qi(e, u) : (a = u, zt(ce, e), zt(ie, a), he === null && (he = e)), W && al(e, l.treeForkCount), t;
        }
        return Tt(e), null;
      case 22:
      case 23:
        return Ye(e), bd(), l = e.memoizedState !== null, t !== null ? t.memoizedState !== null !== l && (e.flags |= 8192) : l && (e.flags |= 8192), l ? (a & 536870912) !== 0 && (e.flags & 128) === 0 && (Tt(e), e.subtreeFlags & 6 && (e.flags |= 8192)) : Tt(e), a = e.updateQueue, a !== null && Fo(e, a.retryQueue), a = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), l = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (l = e.memoizedState.cachePool.pool), l !== a && (e.flags |= 2048), t !== null && ue(kn), null;
      case 24:
        return a = null, t !== null && (a = t.memoizedState.cache), e.memoizedState.cache !== a && (e.flags |= 2048), ul(Gt), Tt(e), null;
      case 25:
        return null;
      case 30:
        return e.flags |= 33554432, Tt(e), null;
    }
    throw Error(S(156, e.tag));
  }
  function BS(t, e) {
    switch (hd(e), e.tag) {
      case 1:
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 3:
        return ul(Gt), Ou(), t = e.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (e.flags = t & -65537 | 128, e) : null;
      case 26:
      case 27:
      case 5:
        return kc(e), null;
      case 31:
        if (e.memoizedState !== null) {
          if (Ye(e), e.alternate === null)
            throw Error(S(340));
          _n();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 13:
        if (Ye(e), t = e.memoizedState, t !== null && t.dehydrated !== null) {
          if (e.alternate === null)
            throw Error(S(340));
          _n();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 19:
        return Nd(e), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, t = e.memoizedState, t !== null && (t.rendering = null, t.tail = null), e.flags |= 4, e) : null;
      case 4:
        return Ou(), null;
      case 10:
        return ul(e.type), null;
      case 22:
      case 23:
        return Ye(e), bd(), t !== null && ue(kn), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 24:
        return ul(Gt), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function py(t, e) {
    switch (hd(e), e.tag) {
      case 3:
        ul(Gt), Ou();
        break;
      case 26:
      case 27:
      case 5:
        kc(e);
        break;
      case 4:
        Ou();
        break;
      case 31:
        e.memoizedState !== null && Ye(e);
        break;
      case 13:
        Ye(e);
        break;
      case 19:
        Nd(e);
        break;
      case 10:
        ul(e.type);
        break;
      case 22:
      case 23:
        Ye(e), bd(), t !== null && ue(kn);
        break;
      case 24:
        ul(Gt);
    }
  }
  function io(t, e) {
    try {
      var a = e.updateQueue, l = a !== null ? a.lastEffect : null;
      if (l !== null) {
        var n = l.next;
        a = n;
        do {
          if ((a.tag & t) === t) {
            l = void 0;
            var u = a.create, i = a.inst;
            l = u(), i.destroy = l;
          }
          a = a.next;
        } while (a !== n);
      }
    } catch (o) {
      pt(e, e.return, o);
    }
  }
  function tn(t, e, a) {
    try {
      var l = e.updateQueue, n = l !== null ? l.lastEffect : null;
      if (n !== null) {
        var u = n.next;
        l = u;
        do {
          if ((l.tag & t) === t) {
            var i = l.inst, o = i.destroy;
            if (o !== void 0) {
              i.destroy = void 0, n = e;
              var c = a, s = o;
              try {
                s();
              } catch (f) {
                pt(
                  n,
                  c,
                  f
                );
              }
            }
          }
          l = l.next;
        } while (l !== u);
      }
    } catch (f) {
      pt(e, e.return, f);
    }
  }
  function vy(t) {
    var e = t.updateQueue;
    if (e !== null) {
      var a = t.stateNode;
      try {
        kg(e, a);
      } catch (l) {
        pt(t, t.return, l);
      }
    }
  }
  function gy(t, e, a) {
    a.props = Un(
      t.type,
      t.memoizedProps
    ), a.state = t.memoizedState;
    try {
      a.componentWillUnmount();
    } catch (l) {
      pt(t, e, l);
    }
  }
  function Ua(t, e) {
    try {
      var a = t.ref;
      if (a !== null) {
        switch (t.tag) {
          case 26:
          case 27:
          case 5:
            var l = t.stateNode;
            break;
          case 30:
            var n = t.stateNode, u = ol(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = o0(u)), l = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new Je(t);
              Ue(
                t.child,
                !1,
                Sw,
                i,
                void 0,
                void 0
              ), t.stateNode = i;
            }
            l = t.stateNode;
            break;
          default:
            l = t.stateNode;
        }
        typeof a == "function" ? t.refCleanup = a(l) : a.current = l;
      }
    } catch (o) {
      pt(t, e, o);
    }
  }
  function ae(t, e) {
    var a = t.ref, l = t.refCleanup;
    if (a !== null)
      if (typeof l == "function")
        try {
          l();
        } catch (n) {
          pt(t, e, n);
        } finally {
          t.refCleanup = null, t = t.alternate, t != null && (t.refCleanup = null);
        }
      else if (typeof a == "function")
        try {
          a(null);
        } catch (n) {
          pt(t, e, n);
        }
      else a.current = null;
  }
  function Yc(t, e) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && e !== null)
      for (var a = 0; a < e.length; a++)
        r0(
          t.stateNode,
          e[a]
        );
  }
  function Xp(t) {
    for (var e = t.return; e !== null && (xd(e) && r0(t.stateNode, e.stateNode), !Hd(e)); )
      e = e.return;
  }
  function Di(t) {
    for (var e = t.return; e !== null && (xd(e) && ww(t.stateNode, e.stateNode), !Hd(e)); )
      e = e.return;
  }
  function Hd(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function xd(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function kr(t) {
    var e = t.type, a = t.memoizedProps, l = t.stateNode;
    try {
      t: switch (e) {
        case "button":
        case "input":
        case "select":
        case "textarea":
          a.autoFocus && l.focus();
          break t;
        case "img":
          a.src ? l.src = a.src : a.srcSet && (l.srcset = a.srcSet);
      }
    } catch (n) {
      pt(t, t.return, n);
    }
  }
  function Df(t, e, a) {
    try {
      var l = t.stateNode;
      lw(l, t.type, a, e), l[He] = e;
    } catch (n) {
      pt(t, t.return, n);
    }
  }
  function yy(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && ln(t.type) || t.tag === 4;
  }
  function Bf(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || yy(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && ln(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function Or(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? (a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a).insertBefore(n, e) : (e = a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a, e.appendChild(n), a = a._reactRootContainer, a != null || e.onclick !== null || (e.onclick = qa)), Yc(t, l), ot = !0;
    else if (n !== 4 && (n === 27 && (Yc(t, l), l = null, ln(t.type) && (a = t.stateNode, e = null)), t = t.child, t !== null))
      for (Or(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        Or(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function Gc(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? a.insertBefore(n, e) : a.appendChild(n), Yc(t, l), ot = !0;
    else if (n !== 4 && (n === 27 && (Yc(t, l), l = null, ln(t.type) && (a = t.stateNode)), t = t.child, t !== null))
      for (Gc(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        Gc(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function by(t) {
    var e = t.stateNode, a = t.memoizedProps;
    try {
      for (var l = t.type, n = e.attributes; n.length; )
        e.removeAttributeNode(n[0]);
      oe(e, l, a), e[le] = t, e[He] = a;
    } catch (u) {
      pt(t, t.return, u);
    }
  }
  var Qc = !1, Ge = null;
  function Vp(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (Qc = !0);
  }
  var Ha = null;
  function Zp() {
    var t = Ha;
    return Ha = null, t;
  }
  var De = 0;
  function Qu(t, e, a, l, n) {
    return De = 0, Ny(
      t.child,
      e,
      a,
      l,
      n
    );
  }
  function Ny(t, e, a, l, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (l !== null) {
          var o = $r(i);
          l.push(o), o.view && (u = !0);
        } else
          u || $r(i).view && (u = !0);
        Qc = !0, n0(
          i,
          De === 0 ? e : e + "_" + De,
          a
        ), De++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || Ny(
        t.child,
        e,
        a,
        l,
        n
      ) && (u = !0));
      t = t.sibling;
    }
    return u;
  }
  function Qa(t, e) {
    for (; t !== null; )
      t.tag === 5 ? u0(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && e || Qa(
        t.child,
        e
      )), t = t.sibling;
  }
  function pc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (pc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var e = t.memoizedProps;
          if (e.name == null || e.name === "auto")
            throw Error(S(544));
          var a = e.name;
          e = ml(e.default, e.share), e !== "none" && (Qu(
            t,
            a,
            e,
            null,
            !1
          ) || Qa(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function Cr(t, e) {
    if (t.tag === 30) {
      var a = t.stateNode, l = t.memoizedProps, n = ol(l, a), u = ml(
        l.default,
        a.paired ? l.share : l.enter
      );
      u !== "none" ? Qu(t, n, u, null, !1) ? (pc(t), a.paired || e || Du(t, l.onEnter)) : Qa(t.child, !1) : pc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Cr(t, e), t = t.sibling;
    else pc(t);
  }
  function _r(t) {
    if (Ge !== null && Ge.size !== 0) {
      var e = Ge;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var a = t.memoizedProps, l = a.name;
              if (l != null && l !== "auto") {
                var n = e.get(l);
                if (n !== void 0) {
                  var u = ml(
                    a.default,
                    a.share
                  );
                  if (u !== "none" && (Qu(
                    t,
                    l,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, Du(t, a.onShare)) : Qa(t.child, !1)), e.delete(l), e.size === 0) break;
                }
              }
            }
            _r(t);
          }
          t = t.sibling;
        }
    }
  }
  function Ar(t) {
    if (t.tag === 30) {
      var e = t.memoizedProps, a = ol(e, t.stateNode), l = Ge !== null ? Ge.get(a) : void 0, n = ml(
        e.default,
        l !== void 0 ? e.share : e.exit
      );
      n !== "none" && (Qu(t, a, n, null, !1) ? l !== void 0 ? (n = t.stateNode, l.paired = n, n.paired = l, Ge.delete(a), Du(t, e.onShare)) : Du(t, e.onExit) : Qa(t.child, !1)), Ge !== null && _r(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Ar(t), t = t.sibling;
    else
      Ge !== null && _r(t);
  }
  function Sy(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, a = ol(e, t.stateNode);
        e = ml(e.default, e.update), t.flags &= -5, e !== "none" && Qu(
          t,
          a,
          e,
          t.memoizedState = [],
          !1
        );
      } else
        (t.subtreeFlags & 33554432) !== 0 && Sy(t);
      t = t.sibling;
    }
  }
  function Mr(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var e = t.stateNode;
            e.paired !== null && (e.paired = null, Qa(t.child, !1));
          }
          Mr(t);
        }
        t = t.sibling;
      }
  }
  function vc(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, Qa(t.child, !1), Mr(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        vc(t), t = t.sibling;
    else Mr(t);
  }
  function wy(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? Qa(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && wy(t), t = t.sibling;
  }
  function qd(t, e, a, l, n, u, i) {
    for (var o = !1; e !== null; ) {
      if (e.tag === 5) {
        var c = e.stateNode;
        if (u !== null && De < u.length) {
          var s = u[De], f = $r(c);
          (s.view || f.view) && (o = !0);
          var m;
          if (m = (t.flags & 4) === 0)
            if (f.clip) m = !0;
            else {
              m = s.rect;
              var d = f.rect;
              m = m.y !== d.y || m.x !== d.x || m.height !== d.height || m.width !== d.width;
            }
          m && (t.flags |= 4), f.abs ? f = !s.abs : (s = s.rect, f = f.rect, f = s.height !== f.height || s.width !== f.width), f && (t.flags |= 32);
        } else t.flags |= 32;
        (t.flags & 4) !== 0 && n0(
          c,
          De === 0 ? a : a + "_" + De,
          n
        ), o && (t.flags & 4) !== 0 || (Ha === null && (Ha = []), Ha.push(
          c,
          De === 0 ? l : l + "_" + De,
          e.memoizedProps
        )), De++;
      } else (e.tag !== 22 || e.memoizedState === null) && (e.tag === 30 && i ? t.flags |= e.flags & 32 : qd(
        t,
        e.child,
        a,
        l,
        n,
        u,
        i
      ) && (o = !0));
      e = e.sibling;
    }
    return o;
  }
  function Ty(t, e) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var a = t.memoizedProps, l = t.stateNode, n = ol(a, l), u = ml(a.default, a.update);
        if (e) {
          l = l.clones;
          var i = l === null ? null : l.map(sw);
        } else
          i = t.memoizedState, t.memoizedState = null;
        l = t;
        var o = t.child;
        De = 0, n = qd(
          l,
          o,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (e || Du(t, a.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && Ty(t, e);
      t = t.sibling;
    }
  }
  var Jt = !1, dt = !1, Da = !1, Rf = !1, $p = typeof WeakSet == "function" ? WeakSet : Set, Wt = null, Ba = !1, wi = !1, Xc = !1, Dr = !1;
  function RS(t, e, a) {
    if (t = t.containerInfo, Xr = qu, t = cg(t), fd(t)) {
      if ("selectionStart" in t)
        var l = {
          start: t.selectionStart,
          end: t.selectionEnd
        };
      else
        t: {
          l = (l = t.ownerDocument) && l.defaultView || window;
          var n = l.getSelection && l.getSelection();
          if (n && n.rangeCount !== 0) {
            l = n.anchorNode;
            var u = n.anchorOffset, i = n.focusNode;
            n = n.focusOffset;
            try {
              l.nodeType, i.nodeType;
            } catch {
              l = null;
              break t;
            }
            var o = 0, c = -1, s = -1, f = 0, m = 0, d = t, p = null;
            e: for (; ; ) {
              for (var b; d !== l || u !== 0 && d.nodeType !== 3 || (c = o + u), d !== i || n !== 0 && d.nodeType !== 3 || (s = o + n), d.nodeType === 3 && (o += d.nodeValue.length), (b = d.firstChild) !== null; )
                p = d, d = b;
              for (; ; ) {
                if (d === t) break e;
                if (p === l && ++f === u && (c = o), p === i && ++m === n && (s = o), (b = d.nextSibling) !== null) break;
                d = p, p = d.parentNode;
              }
              d = b;
            }
            l = c === -1 || s === -1 ? null : { start: c, end: s };
          } else l = null;
        }
      l = l || { start: 0, end: 0 };
    } else l = null;
    for (Vr = { focusedElem: t, selectionRange: l }, qu = !1, a = (a & 335544064) === a, Wt = e, e = a ? 9270 : 1024; Wt !== null; ) {
      if (t = Wt, a && (l = t.deletions, l !== null))
        for (u = 0; u < l.length; u++)
          a && Ar(l[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        a && Vp(t), Io(a);
      else {
        if (t.tag === 22) {
          if (l = t.alternate, t.memoizedState !== null) {
            l !== null && l.memoizedState === null && a && Ar(l), Io(a);
            continue;
          } else if (l !== null && l.memoizedState !== null) {
            a && Vp(t), Io(a);
            continue;
          }
        }
        l = t.child, (t.subtreeFlags & e) !== 0 && l !== null ? (l.return = t, Wt = l) : (a && Sy(t), Io(a));
      }
    }
    Ge = null;
  }
  function Io(t) {
    for (; Wt !== null; ) {
      var e = Wt, a = t, l = e.alternate, n = e.flags;
      switch (e.tag) {
        case 0:
        case 11:
        case 15:
          break;
        case 1:
          if ((n & 1024) !== 0 && l !== null) {
            a = void 0, n = l.memoizedProps, l = l.memoizedState;
            var u = e.stateNode;
            try {
              var i = Un(
                e.type,
                n
              );
              a = u.getSnapshotBeforeUpdate(
                i,
                l
              ), u.__reactInternalSnapshotBeforeUpdate = a;
            } catch (o) {
              pt(e, e.return, o);
            }
          }
          break;
        case 3:
          if ((n & 1024) !== 0) {
            if (l = e.stateNode.containerInfo, a = l.nodeType, a === 9)
              Kr(l);
            else if (a === 1)
              switch (l.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  Kr(l);
                  break;
                default:
                  l.textContent = "";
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
          a && l !== null && (a = ol(
            l.memoizedProps,
            l.stateNode
          ), n = e.memoizedProps, n = ml(n.default, n.update), n !== "none" && Qu(
            l,
            a,
            n,
            l.memoizedState = [],
            !0
          ));
          break;
        default:
          if ((n & 1024) !== 0) throw Error(S(163));
      }
      if (l = e.sibling, l !== null) {
        l.return = e.return, Wt = l;
        break;
      }
      Wt = e.return;
    }
  }
  function Ey(t, e, a) {
    var l = a.flags;
    switch (a.tag) {
      case 0:
      case 11:
      case 15:
        Ra(t, a), l & 4 && io(5, a);
        break;
      case 1:
        if (Ra(t, a), l & 4)
          if (t = a.stateNode, e === null)
            try {
              t.componentDidMount();
            } catch (i) {
              pt(a, a.return, i);
            }
          else {
            var n = Un(
              a.type,
              e.memoizedProps
            );
            e = e.memoizedState;
            try {
              t.componentDidUpdate(
                n,
                e,
                t.__reactInternalSnapshotBeforeUpdate
              );
            } catch (i) {
              pt(
                a,
                a.return,
                i
              );
            }
          }
        l & 64 && vy(a), l & 512 && Ua(a, a.return);
        break;
      case 3:
        if (Ra(t, a), l & 64 && (t = a.updateQueue, t !== null)) {
          if (e = null, a.child !== null)
            switch (a.child.tag) {
              case 27:
              case 5:
                e = a.child.stateNode;
                break;
              case 1:
                e = a.child.stateNode;
            }
          try {
            kg(t, e);
          } catch (i) {
            pt(a, a.return, i);
          }
        }
        break;
      case 27:
        e === null && l & 4 && by(a);
      case 26:
      case 5:
        Ra(t, a), e === null && l & 4 && kr(a), l & 512 && Ua(a, a.return);
        break;
      case 12:
        Ra(t, a);
        break;
      case 31:
        Ra(t, a), l & 4 && Cy(t, a);
        break;
      case 13:
        Ra(t, a), l & 4 && _y(t, a), l & 64 && (t = a.memoizedState, t !== null && (t = t.dehydrated, t !== null && (a = ZS.bind(
          null,
          a
        ), zw(t, a))));
        break;
      case 22:
        if (l = a.memoizedState !== null || Jt, !l) {
          var u = e !== null && e.memoizedState !== null || dt;
          e = Jt, n = dt, Jt = l, (dt = u) && !n ? (l = 2, (a.subtreeFlags & 8772) !== 0 && (l |= 1), ya(
            t,
            a,
            l
          )) : Ra(t, a), Jt = e, dt = n;
        }
        break;
      case 30:
        Ra(t, a), l & 512 && Ua(a, a.return);
        break;
      case 7:
        l & 512 && Ua(a, a.return);
      default:
        Ra(t, a);
    }
  }
  function Br(t, e) {
    for (t = t.child; t !== null; )
      zy(t, e), t = t.sibling;
  }
  function zy(t, e) {
    switch (t.tag) {
      case 5:
      case 26:
        try {
          var a = t.stateNode;
          if (e) {
            var l = a.style;
            typeof l.setProperty == "function" ? l.setProperty("display", "none", "important") : l.display = "none";
          } else {
            var n = t.stateNode, u = t.memoizedProps.style, i = u != null && u.hasOwnProperty("display") ? u.display : null;
            n.style.display = i == null || typeof i == "boolean" ? "" : ("" + i).trim();
          }
        } catch (c) {
          pt(t, t.return, c);
        }
        Rr(t, e);
        break;
      case 6:
        try {
          t.stateNode.nodeValue = e ? "" : t.memoizedProps, ot = !0;
        } catch (c) {
          pt(t, t.return, c);
        }
        break;
      case 18:
        try {
          var o = t.stateNode;
          e ? sv(o, !0) : sv(t.stateNode, !1);
        } catch (c) {
          pt(t, t.return, c);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && Br(t, e);
        break;
      default:
        Br(t, e);
    }
  }
  function Rr(t, e) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var a = t, l = e;
          switch (a.tag) {
            case 4:
              zy(a, l);
              break t;
            case 22:
              a.memoizedState === null && Rr(a, l);
              break t;
            default:
              Rr(a, l);
          }
        }
        t = t.sibling;
      }
  }
  function ky(t) {
    var e = t.alternate;
    e !== null && (t.alternate = null, ky(e)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (e = t.stateNode, e !== null && ts(e)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var At = null, Ae = !1;
  function ga(t, e, a) {
    for (a = a.child; a !== null; )
      Oy(t, e, a), a = a.sibling;
  }
  function Oy(t, e, a) {
    if (Ve && typeof Ve.onCommitFiberUnmount == "function")
      try {
        Ve.onCommitFiberUnmount(Pi, a);
      } catch {
      }
    switch (a.tag) {
      case 26:
        dt || ae(a, e), ga(
          t,
          e,
          a
        ), a.memoizedState ? a.memoizedState.count-- : a.stateNode && !dt && (a = a.stateNode, a.parentNode.removeChild(a));
        break;
      case 27:
        dt || ae(a, e), Di(a);
        var l = At, n = Ae;
        ln(a.type) && (At = a.stateNode, Ae = !1), ga(
          t,
          e,
          a
        ), h0(
          a.stateNode,
          a.type,
          a.memoizedProps
        ), At = l, Ae = n;
        break;
      case 5:
        dt || ae(a, e), Di(a);
      case 6:
        if (a.tag === 6 && Di(a), l = At, n = Ae, At = null, ga(
          t,
          e,
          a
        ), At = l, Ae = n, At !== null)
          if (Ae)
            try {
              (At.nodeType === 9 ? At.body : At.nodeName === "HTML" ? At.ownerDocument.body : At).removeChild(a.stateNode), ot = !0;
            } catch (u) {
              pt(
                a,
                e,
                u
              );
            }
          else
            try {
              At.removeChild(a.stateNode), ot = !0;
            } catch (u) {
              pt(
                a,
                e,
                u
              );
            }
        break;
      case 18:
        At !== null && (Ae ? (t = At, cv(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          a.stateNode
        ), Lu(t)) : cv(At, a.stateNode));
        break;
      case 4:
        l = At, n = Ae, At = a.stateNode.containerInfo, Ae = !0, ga(
          t,
          e,
          a
        ), At = l, Ae = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        tn(2, a, e), dt || tn(4, a, e), ga(
          t,
          e,
          a
        );
        break;
      case 1:
        dt || (ae(a, e), l = a.stateNode, typeof l.componentWillUnmount == "function" && gy(
          a,
          e,
          l
        )), ga(
          t,
          e,
          a
        );
        break;
      case 21:
        ga(
          t,
          e,
          a
        );
        break;
      case 22:
        dt = (l = dt) || a.memoizedState !== null, ga(
          t,
          e,
          a
        ), dt = l;
        break;
      case 30:
        ae(a, e), ga(
          t,
          e,
          a
        );
        break;
      case 7:
        dt || ae(a, e), ga(
          t,
          e,
          a
        );
        break;
      default:
        ga(
          t,
          e,
          a
        );
    }
  }
  function Cy(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        Lu(t);
      } catch (a) {
        pt(e, e.return, a);
      }
    }
  }
  function _y(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        Lu(t);
      } catch (a) {
        pt(e, e.return, a);
      }
  }
  function US(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var e = t.stateNode;
        return e === null && (e = t.stateNode = new $p()), e;
      case 22:
        return t = t.stateNode, e = t._retryCache, e === null && (e = t._retryCache = new $p()), e;
      default:
        throw Error(S(435, t.tag));
    }
  }
  function Po(t, e) {
    var a = US(t);
    e.forEach(function(l) {
      if (!a.has(l)) {
        a.add(l);
        var n = $S.bind(null, t, l);
        l.then(n, n);
      }
    });
  }
  function we(t, e, a) {
    var l = e.deletions;
    if (l !== null)
      for (var n = 0; n < l.length; n++) {
        var u = l[n], i = t, o = e, c = o;
        t: for (; c !== null; ) {
          switch (c.tag) {
            case 27:
              if (ln(c.type)) {
                At = c.stateNode, Ae = !1;
                break t;
              }
              break;
            case 5:
              At = c.stateNode, Ae = !1;
              break t;
            case 3:
            case 4:
              At = c.stateNode.containerInfo, Ae = !0;
              break t;
          }
          c = c.return;
        }
        if (At === null) throw Error(S(160));
        Oy(i, o, u), At = null, Ae = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (e.subtreeFlags & 13886)
      for (e = e.child; e !== null; )
        Ay(e, t, a), e = e.sibling;
  }
  var ba = null;
  function Ay(t, e, a) {
    var l = t.alternate, n = t.flags;
    switch (t.tag) {
      case 0:
      case 11:
      case 14:
      case 15:
        if (n & 4 && (l = t.updateQueue, l = l !== null ? l.events : null, l !== null))
          for (var u = 0; u < l.length; u++) {
            var i = l[u];
            i.ref.impl = i.nextImpl;
          }
        we(e, t, a), Te(t), n & 4 && (tn(3, t, t.return), io(3, t), tn(5, t, t.return));
        break;
      case 1:
        we(e, t, a), Te(t), n & 512 && (dt || l === null || ae(l, l.return)), n & 64 && Jt && (t = t.updateQueue, t !== null && (e = t.callbacks, e !== null && (a = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = a === null ? e : a.concat(e))));
        break;
      case 26:
        if (u = ba, we(e, t, a), Te(t), n & 512 && (dt || l === null || ae(l, l.return)), n & 4)
          if (n = l !== null ? l.memoizedState : null, a = t.memoizedState, l === null)
            if (a === null)
              if (t.stateNode === null)
                if (Jt)
                  t.stateNode = l0(
                    t.type,
                    t.memoizedProps,
                    e.containerInfo,
                    t
                  );
                else {
                  t: {
                    e = t.type, a = t.memoizedProps, n = u.ownerDocument || u;
                    e: switch (e) {
                      case "title":
                        l = n.getElementsByTagName("title")[0], (!l || l[ao] || l[le] || l.namespaceURI === "http://www.w3.org/2000/svg" || l.hasAttribute("itemprop")) && (l = n.createElement(e), n.head.insertBefore(
                          l,
                          n.querySelector("head > title")
                        )), oe(l, e, a), l[le] = t, Ft(l), e = l;
                        break t;
                      case "link":
                        if (u = gv(
                          "link",
                          "href",
                          n
                        ).get(e + (a.href || ""))) {
                          for (i = 0; i < u.length; i++)
                            if (l = u[i], l.getAttribute("href") === (a.href == null || a.href === "" ? null : a.href) && l.getAttribute("rel") === (a.rel == null ? null : a.rel) && l.getAttribute("title") === (a.title == null ? null : a.title) && l.getAttribute("crossorigin") === (a.crossOrigin == null ? null : a.crossOrigin)) {
                              u.splice(i, 1);
                              break e;
                            }
                        }
                        l = n.createElement(e), oe(l, e, a), n.head.appendChild(l);
                        break;
                      case "meta":
                        if (u = gv(
                          "meta",
                          "content",
                          n
                        ).get(e + (a.content || ""))) {
                          for (i = 0; i < u.length; i++)
                            if (l = u[i], l.getAttribute("content") === (a.content == null ? null : "" + a.content) && l.getAttribute("name") === (a.name == null ? null : a.name) && l.getAttribute("property") === (a.property == null ? null : a.property) && l.getAttribute("http-equiv") === (a.httpEquiv == null ? null : a.httpEquiv) && l.getAttribute("charset") === (a.charSet == null ? null : a.charSet)) {
                              u.splice(i, 1);
                              break e;
                            }
                        }
                        l = n.createElement(e), oe(l, e, a), n.head.appendChild(l);
                        break;
                      default:
                        throw Error(S(468, e));
                    }
                    l[le] = t, Ft(l), e = l;
                  }
                  t.stateNode = e;
                }
              else
                Jt || Fr(u, t.type, t.stateNode);
            else
              t.stateNode = vv(
                u,
                a,
                t.memoizedProps
              );
          else
            n !== a ? (n === null ? (e = l.stateNode, e === null || dt || e.parentNode.removeChild(e)) : n.count--, a === null ? Jt || Fr(u, t.type, t.stateNode) : vv(u, a, t.memoizedProps)) : a === null && t.stateNode !== null && Df(
              t,
              t.memoizedProps,
              l.memoizedProps
            );
        break;
      case 27:
        we(e, t, a), Te(t), n & 512 && (dt || l === null || ae(l, l.return)), l !== null && n & 4 && Df(
          t,
          t.memoizedProps,
          l.memoizedProps
        );
        break;
      case 5:
        if (u = Da, Da = !1, we(e, t, a), Da = u, Te(t), n & 512 && (dt || l === null || ae(l, l.return)), t.flags & 32) {
          e = t.stateNode;
          try {
            _u(e, ""), ot = !0;
          } catch (f) {
            pt(t, t.return, f);
          }
        }
        n & 4 && t.stateNode != null && (e = t.memoizedProps, Df(
          t,
          e,
          l !== null ? l.memoizedProps : e
        )), n & 1024 && (Rf = !0);
        break;
      case 6:
        if (we(e, t, a), Te(t), n & 4) {
          if (t.stateNode === null)
            throw Error(S(162));
          e = t.memoizedProps, a = t.stateNode;
          try {
            a.nodeValue = e, ot = !0;
          } catch (f) {
            pt(t, t.return, f);
          }
        }
        break;
      case 3:
        if (ot = !1, Nc = null, u = ba, ba = Ki(e.containerInfo), we(e, t, a), ba = u, Te(t), n & 4 && l !== null && l.memoizedState.isDehydrated)
          try {
            Lu(e.containerInfo);
          } catch (f) {
            pt(t, t.return, f);
          }
        Rf && (Rf = !1, My(t)), ot = !1;
        break;
      case 4:
        n = Da, Da = Jt, l = Ph(), u = ba, ba = Ki(
          t.stateNode.containerInfo
        ), we(e, t, a), Te(t), ba = u, ot && wi && (Xc = !0), ot = l, Da = n;
        break;
      case 12:
        we(e, t, a), Te(t);
        break;
      case 31:
        we(e, t, a), Te(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Po(t, e)));
        break;
      case 13:
        we(e, t, a), Te(t), t.child.flags & 8192 && t.memoizedState !== null != (l !== null && l.memoizedState !== null) && (ms = Xe()), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Po(t, e)));
        break;
      case 22:
        u = t.memoizedState !== null, i = l !== null && l.memoizedState !== null;
        var o = Jt, c = dt, s = Da;
        Jt = o || u, Da = s || u, dt = c || i, we(e, t, a), dt = c, Da = s, Jt = o, Te(t), n & 8192 && (e = t.stateNode, e._visibility = u ? e._visibility & -2 : e._visibility | 1, !u || l === null || i || Jt || dt || (e = i || dt, a = Jt, l = dt, Jt = u || Jt, dt = e, Ml(t, 2), Jt = a, dt = l), !u && Da || Br(t, u)), n & 4 && (e = t.updateQueue, e !== null && (a = e.retryQueue, a !== null && (e.retryQueue = null, Po(t, a))));
        break;
      case 19:
        we(e, t, a), Te(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Po(t, e)));
        break;
      case 30:
        n & 512 && (dt || l === null || ae(l, l.return)), n = Ph(), u = wi, i = (a & 335544064) === a, o = t.memoizedProps, wi = i && ml(
          o.default,
          o.update
        ) !== "none", we(e, t, a), Te(t), i && l !== null && ot && (t.flags |= 4), wi = u, ot = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (dt || l === null || ae(l, l.return)), l && l.stateNode !== null && (l.stateNode._fragmentFiber = t);
      default:
        we(e, t, a), Te(t);
    }
  }
  function Te(t) {
    var e = t.flags;
    if (e & 2) {
      try {
        for (var a, l = t.return; l !== null; ) {
          if (yy(l)) {
            a = l;
            break;
          }
          l = l.return;
        }
        l = null;
        for (var n = t.return; n !== null; ) {
          if (xd(n)) {
            var u = n.stateNode;
            l === null ? l = [u] : l.push(u);
          }
          if (Hd(n)) break;
          n = n.return;
        }
        var i = l;
        if (a == null) throw Error(S(160));
        switch (a.tag) {
          case 27:
            var o = a.stateNode, c = Bf(t);
            Gc(
              t,
              c,
              o,
              i
            );
            break;
          case 5:
            var s = a.stateNode;
            a.flags & 32 && (_u(s, ""), a.flags &= -33);
            var f = Bf(t);
            Gc(
              t,
              f,
              s,
              i
            );
            break;
          case 3:
          case 4:
            var m = a.stateNode.containerInfo, d = Bf(t);
            Or(
              t,
              d,
              m,
              i
            );
            break;
          default:
            throw Error(S(161));
        }
      } catch (p) {
        pt(t, t.return, p);
      }
      t.flags &= -3;
    }
    e & 4096 && (t.flags &= -4097);
  }
  function My(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var e = t;
        My(e), e.tag === 5 && e.flags & 1024 && (e = e.stateNode, qu = !0, e.reset(), qu = !1), t = t.sibling;
      }
  }
  function eu(t, e) {
    if (e.subtreeFlags & 9270)
      for (e = e.child; e !== null; )
        Dy(e, t), e = e.sibling;
    else Ty(e, !1);
  }
  function Dy(t, e) {
    var a = t.alternate;
    if (a === null) Cr(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (Dr = Ba = !1, Zp(), eu(e, t), !Ba && !Xc) {
            if (t = Ha, t !== null)
              for (var l = 0; l < t.length; l += 3) {
                a = t[l];
                var n = t[l + 1];
                u0(a, t[l + 2]), a = a.ownerDocument.documentElement, a !== null && a.animate(
                  { opacity: [0, 0], pointerEvents: ["none", "none"] },
                  {
                    duration: 0,
                    fill: "forwards",
                    pseudoElement: "::view-transition-group(" + n + ")"
                  }
                );
              }
            t = e.containerInfo, t = t.nodeType === 9 ? t.documentElement : t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "" && (t.style.viewTransitionName = "none", t.animate(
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
            )), Dr = !0;
          }
          Ha = null;
          break;
        case 5:
          eu(e, t);
          break;
        case 4:
          l = Ba, Ba = !1, eu(e, t), Ba && (Xc = !0), Ba = l;
          break;
        case 22:
          t.memoizedState === null && (a.memoizedState !== null ? Cr(t, !1) : eu(e, t));
          break;
        case 30:
          l = Ba, n = Zp(), Ba = !1, eu(e, t), Ba && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          e = ol(u, i), i = ol(a.memoizedProps, i);
          var o = ml(u.default, u.update);
          o === "none" ? e = !1 : (u = a.memoizedState, a.memoizedState = null, a = t.child, De = 0, e = qd(
            t,
            a,
            e,
            i,
            o,
            u,
            !0
          ), De !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && e ? (Du(
            t,
            t.memoizedProps.onUpdate
          ), Ha = n) : n !== null && (n.push.apply(n, Ha), Ha = n), Ba = (t.flags & 32) !== 0 ? !0 : l;
          break;
        default:
          eu(e, t);
      }
  }
  function Ra(t, e) {
    if (e.subtreeFlags & 8772)
      for (e = e.child; e !== null; )
        Ey(t, e.alternate, e), e = e.sibling;
  }
  function Ml(t, e) {
    for (t = t.child; t !== null; ) {
      var a = t, l = e;
      switch (a.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          tn(4, a, a.return), Ml(
            a,
            l
          );
          break;
        case 1:
          ae(a, a.return);
          var n = a.stateNode;
          typeof n.componentWillUnmount == "function" && gy(
            a,
            a.return,
            n
          ), Ml(
            a,
            l
          );
          break;
        case 27:
          (l & 2) !== 0 && h0(
            a.stateNode,
            a.type,
            a.memoizedProps
          );
        case 5:
          ae(a, a.return), a.tag !== 5 && a.tag !== 27 || Di(a), Ml(
            a,
            l
          );
          break;
        case 6:
          Di(a);
          break;
        case 26:
          ae(a, a.return), n = a.stateNode, a.memoizedState !== null || n === null || dt || n.parentNode.removeChild(n), Ml(
            a,
            l
          );
          break;
        case 22:
          a.memoizedState === null && Ml(
            a,
            l
          );
          break;
        case 30:
          ae(a, a.return), Ml(
            a,
            l
          );
          break;
        case 7:
          ae(a, a.return);
        default:
          Ml(
            a,
            l
          );
      }
      t = t.sibling;
    }
  }
  function ya(t, e, a) {
    for (a = (e.subtreeFlags & 8772) !== 0 ? a : a & -2, e = e.child; e !== null; ) {
      var l = e.alternate, n = t, u = e, i = u.flags, o = (a & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          ya(
            n,
            u,
            a
          ), io(4, u);
          break;
        case 1:
          if (ya(
            n,
            u,
            a
          ), l = u, n = l.stateNode, typeof n.componentDidMount == "function")
            try {
              n.componentDidMount();
            } catch (f) {
              pt(l, l.return, f);
            }
          if (l = u, n = l.updateQueue, n !== null) {
            var c = l.stateNode;
            try {
              var s = n.shared.hiddenCallbacks;
              if (s !== null)
                for (n.shared.hiddenCallbacks = null, n = 0; n < s.length; n++)
                  zg(s[n], c);
            } catch (f) {
              pt(l, l.return, f);
            }
          }
          o && i & 64 && vy(u), Ua(u, u.return);
          break;
        case 27:
          (a & 2) !== 0 && by(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || Xp(u), ya(
            n,
            u,
            a
          ), o && l === null && i & 4 && kr(u), Ua(u, u.return);
          break;
        case 6:
          Xp(u);
          break;
        case 26:
          c = u.stateNode, u.memoizedState !== null || c === null || Jt || Fr(
            Ki(c.ownerDocument),
            u.type,
            c
          ), ya(
            n,
            u,
            a
          ), o && l === null && i & 4 && kr(u), Ua(u, u.return);
          break;
        case 12:
          ya(
            n,
            u,
            a
          );
          break;
        case 31:
          ya(
            n,
            u,
            a
          ), o && i & 4 && Cy(n, u);
          break;
        case 13:
          ya(
            n,
            u,
            a
          ), o && i & 4 && _y(n, u);
          break;
        case 22:
          u.memoizedState === null && ya(
            n,
            u,
            a
          ), Ua(u, u.return);
          break;
        case 30:
          ya(
            n,
            u,
            a
          ), Ua(u, u.return);
          break;
        case 7:
          Ua(u, u.return);
        default:
          ya(
            n,
            u,
            a
          );
      }
      e = e.sibling;
    }
  }
  function Ld(t, e) {
    var a = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), t = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (t = e.memoizedState.cachePool.pool), t !== a && (t != null && t.refCount++, a != null && no(a));
  }
  function jd(t, e) {
    t = null, e.alternate !== null && (t = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== t && (e.refCount++, t != null && no(t));
  }
  function ta(t, e, a, l) {
    var n = (a & 335544064) === a;
    if (e.subtreeFlags & (n ? 10262 : 10256))
      for (e = e.child; e !== null; )
        By(
          t,
          e,
          a,
          l
        ), e = e.sibling;
    else n && wy(e);
  }
  function By(t, e, a, l) {
    var n = (a & 335544064) === a;
    n && e.alternate === null && e.return !== null && e.return.alternate !== null && vc(e);
    var u = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        ta(
          t,
          e,
          a,
          l
        ), u & 2048 && io(9, e);
        break;
      case 1:
        ta(
          t,
          e,
          a,
          l
        );
        break;
      case 3:
        ta(
          t,
          e,
          a,
          l
        ), n && Dr && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, e.alternate !== null && (u = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== u && (e.refCount++, u != null && no(u)));
        break;
      case 12:
        if (u & 2048) {
          ta(
            t,
            e,
            a,
            l
          ), u = e.stateNode;
          try {
            var i = e.memoizedProps, o = i.id, c = i.onPostCommit;
            typeof c == "function" && c(
              o,
              e.alternate === null ? "mount" : "update",
              u.passiveEffectDuration,
              -0
            );
          } catch (s) {
            pt(e, e.return, s);
          }
        } else
          ta(
            t,
            e,
            a,
            l
          );
        break;
      case 31:
        ta(
          t,
          e,
          a,
          l
        );
        break;
      case 13:
        ta(
          t,
          e,
          a,
          l
        );
        break;
      case 23:
        break;
      case 22:
        i = e.stateNode, o = e.alternate, e.memoizedState !== null ? (n && o !== null && o.memoizedState === null && vc(o), i._visibility & 2 ? ta(
          t,
          e,
          a,
          l
        ) : Bi(
          t,
          e
        )) : (n && o !== null && o.memoizedState !== null && vc(e), i._visibility & 2 ? ta(
          t,
          e,
          a,
          l
        ) : (i._visibility |= 2, lu(
          t,
          e,
          a,
          l,
          (e.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && Ld(o, e);
        break;
      case 24:
        ta(
          t,
          e,
          a,
          l
        ), u & 2048 && jd(e.alternate, e);
        break;
      case 30:
        n && (u = e.alternate, u !== null && (Qa(u.child, !0), Qa(e.child, !0))), ta(
          t,
          e,
          a,
          l
        );
        break;
      default:
        ta(
          t,
          e,
          a,
          l
        );
    }
  }
  function lu(t, e, a, l, n) {
    for (n = n && ((e.subtreeFlags & 10256) !== 0 || !1), e = e.child; e !== null; ) {
      var u = t, i = e, o = a, c = l, s = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          lu(
            u,
            i,
            o,
            c,
            n
          ), io(8, i);
          break;
        case 23:
          break;
        case 22:
          var f = i.stateNode;
          i.memoizedState !== null ? f._visibility & 2 ? lu(
            u,
            i,
            o,
            c,
            n
          ) : Bi(
            u,
            i
          ) : (f._visibility |= 2, lu(
            u,
            i,
            o,
            c,
            n
          )), n && s & 2048 && Ld(
            i.alternate,
            i
          );
          break;
        case 24:
          lu(
            u,
            i,
            o,
            c,
            n
          ), n && s & 2048 && jd(i.alternate, i);
          break;
        default:
          lu(
            u,
            i,
            o,
            c,
            n
          );
      }
      e = e.sibling;
    }
  }
  function Bi(t, e) {
    if (e.subtreeFlags & 10256)
      for (e = e.child; e !== null; ) {
        var a = t, l = e, n = l.flags;
        switch (l.tag) {
          case 22:
            Bi(a, l), n & 2048 && Ld(
              l.alternate,
              l
            );
            break;
          case 24:
            Bi(a, l), n & 2048 && jd(l.alternate, l);
            break;
          default:
            Bi(a, l);
        }
        e = e.sibling;
      }
  }
  var Sn = 8192;
  function yn(t, e, a) {
    if (t.subtreeFlags & Sn)
      for (t = t.child; t !== null; )
        Ry(
          t,
          e,
          a
        ), t = t.sibling;
  }
  function Ry(t, e, a) {
    switch (t.tag) {
      case 26:
        yn(
          t,
          e,
          a
        ), t.flags & Sn && (t.memoizedState !== null ? Lw(
          a,
          ba,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (e & 335544128) === e && bv(a, t)));
        break;
      case 5:
        yn(
          t,
          e,
          a
        ), t.flags & Sn && (t = t.stateNode, (e & 335544128) === e && bv(a, t));
        break;
      case 3:
      case 4:
        var l = ba;
        ba = Ki(t.stateNode.containerInfo), yn(
          t,
          e,
          a
        ), ba = l;
        break;
      case 22:
        t.memoizedState === null && (l = t.alternate, l !== null && l.memoizedState !== null ? (l = Sn, Sn = 16777216, yn(
          t,
          e,
          a
        ), Sn = l) : yn(
          t,
          e,
          a
        ));
        break;
      case 30:
        if ((t.flags & Sn) !== 0 && (l = t.memoizedProps.name, l != null && l !== "auto")) {
          var n = t.stateNode;
          n.paired = null, Ge === null && (Ge = /* @__PURE__ */ new Map()), Ge.set(l, n);
        }
        yn(
          t,
          e,
          a
        );
        break;
      default:
        yn(
          t,
          e,
          a
        );
    }
  }
  function Uy(t) {
    var e = t.alternate;
    if (e !== null && (t = e.child, t !== null)) {
      e.child = null;
      do
        e = t.sibling, t.sibling = null, t = e;
      while (t !== null);
    }
  }
  function pi(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          Wt = l, xy(
            l,
            t
          );
        }
      Uy(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        Hy(t), t = t.sibling;
  }
  function Hy(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        pi(t), t.flags & 2048 && tn(9, t, t.return);
        break;
      case 3:
        pi(t);
        break;
      case 12:
        pi(t);
        break;
      case 22:
        var e = t.stateNode;
        t.memoizedState !== null && e._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (e._visibility &= -3, gc(t)) : pi(t);
        break;
      default:
        pi(t);
    }
  }
  function gc(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          Wt = l, xy(
            l,
            t
          );
        }
      Uy(t);
    }
    for (t = t.child; t !== null; ) {
      switch (e = t, e.tag) {
        case 0:
        case 11:
        case 15:
          tn(8, e, e.return), gc(e);
          break;
        case 22:
          a = e.stateNode, a._visibility & 2 && (a._visibility &= -3, gc(e));
          break;
        default:
          gc(e);
      }
      t = t.sibling;
    }
  }
  function xy(t, e) {
    for (; Wt !== null; ) {
      var a = Wt;
      switch (a.tag) {
        case 0:
        case 11:
        case 15:
          tn(8, a, e);
          break;
        case 23:
        case 22:
          if (a.memoizedState !== null && a.memoizedState.cachePool !== null) {
            var l = a.memoizedState.cachePool.pool;
            l != null && l.refCount++;
          }
          break;
        case 24:
          no(a.memoizedState.cache);
      }
      if (l = a.child, l !== null) l.return = a, Wt = l;
      else
        t: for (a = t; Wt !== null; ) {
          l = Wt;
          var n = l.sibling, u = l.return;
          if (ky(l), l === a) {
            Wt = null;
            break t;
          }
          if (n !== null) {
            n.return = u, Wt = n;
            break t;
          }
          Wt = u;
        }
    }
  }
  var HS = {
    getCacheForType: function(t) {
      var e = ne(Gt), a = e.data.get(t);
      return a === void 0 && (a = t(), e.data.set(t, a)), a;
    },
    cacheSignal: function() {
      return ne(Gt).controller.signal;
    }
  }, xS = typeof WeakMap == "function" ? WeakMap : Map, ct = 0, gt = null, et = null, at = 0, mt = 0, Le = null, ql = !1, Xu = !1, Yd = !1, rl = 0, xt = 0, en = 0, Cn = 0, Vc = 0, Qe = 0, Mu = 0, Ri = null, Me = null, Ur = !1, ms = 0, qy = 0, Zc = 1 / 0, $c = null, $l = null, Rt = 0, Sa = null, Hn = null, Ga = 0, Hr = 0, xr = null, Ly = null, Eu = null, zu = null, ku = null, Ui = 0, yc = null;
  function $e() {
    return (ct & 2) !== 0 && at !== 0 ? at & -at : Q.T !== null ? Qd() : Qv();
  }
  function jy() {
    if (Qe === 0)
      if ((at & 536870912) === 0 || W) {
        var t = jo;
        jo <<= 1, (jo & 3932160) === 0 && (jo = 262144), Qe = t;
      } else Qe = 536870912;
    return t = ce.current, t !== null && (t.flags |= 32), Qe;
  }
  function Du(t, e) {
    if (e != null) {
      var a = t.stateNode, l = a.ref;
      l === null && (l = a.ref = o0(
        ol(t.memoizedProps, a)
      )), zu === null && (zu = []), zu.push(e.bind(null, l));
    }
  }
  function Re(t, e, a) {
    (t === gt && (mt === 2 || mt === 9) || t.cancelPendingCommit !== null) && (Bu(t, 0), Ll(
      t,
      at,
      Qe,
      !1
    )), eo(t, a), ((ct & 2) === 0 || t !== gt) && (t === gt && ((ct & 2) === 0 && (Cn |= a), xt === 4 && Ll(
      t,
      at,
      Qe,
      !1
    )), Va(t));
  }
  function Yy(t, e, a) {
    if ((ct & 6) !== 0) throw Error(S(327));
    var l = !a && (e & 127) === 0 && (e & t.expiredLanes) === 0 || to(t, e), n = l ? jS(t, e) : Uf(t, e, !0), u = l;
    do {
      if (n === 0) {
        Xu && !l && Ll(t, e, 0, !1);
        break;
      } else {
        if (a = t.current.alternate, u && !qS(a)) {
          n = Uf(t, e, !1), u = !1;
          continue;
        }
        if (n === 2) {
          if (u = e, t.errorRecoveryDisabledLanes & u)
            var i = 0;
          else
            i = t.pendingLanes & -536870913, i = i !== 0 ? i : i & 536870912 ? 536870912 : 0;
          if (i !== 0) {
            e = i;
            t: {
              var o = t;
              n = Ri;
              var c = o.current.memoizedState.isDehydrated;
              if (c && (Bu(o, i).flags |= 256), i = Uf(
                o,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (Yd && !c) {
                  o.errorRecoveryDisabledLanes |= u, Cn |= u, n = 4;
                  break t;
                }
                u = Me, Me = n, u !== null && (Me === null ? Me = u : Me.push.apply(
                  Me,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          Bu(t, 0), Ll(t, e, 0, !0);
          break;
        }
        t: {
          switch (l = t, u = n, u) {
            case 0:
            case 1:
              throw Error(S(345));
            case 4:
              if ((e & 4194048) !== e && (e & 62914560) !== e)
                break;
            case 6:
              Ll(
                l,
                e,
                Qe,
                !ql
              );
              break t;
            case 2:
              Me = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(S(329));
          }
          if ((e & 62914560) === e && (n = ms + 300 - Xe(), 10 < n)) {
            if (Ll(
              l,
              e,
              Qe,
              !ql
            ), Pc(l, 0, !0) !== 0) break t;
            Ga = e, l.timeoutHandle = Vd(
              Kp.bind(
                null,
                l,
                a,
                Me,
                $c,
                Ur,
                e,
                Qe,
                Cn,
                Mu,
                ql,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          Kp(
            l,
            a,
            Me,
            $c,
            Ur,
            e,
            Qe,
            Cn,
            Mu,
            ql,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    Va(t);
  }
  function Kp(t, e, a, l, n, u, i, o, c, s, f, m, d, p) {
    t.timeoutHandle = -1;
    var b = e.subtreeFlags, w = (u & 335544064) === u;
    if (m = null, (w || b & 8192 || (b & 16785408) === 16785408) && (m = {
      stylesheets: null,
      count: 0,
      imgCount: 0,
      imgBytes: 0,
      suspenseyImages: [],
      waitingForImages: !0,
      waitingForViewTransition: !1,
      unsuspend: qa
    }, Ge = null, Ry(
      e,
      u,
      m
    ), w && (b = m, w = t.containerInfo, w = (w.nodeType === 9 ? w : w.ownerDocument).__reactViewTransition, w != null && (b.count++, b.waitingForViewTransition = !0, b = Ji.bind(b), w.finished.then(b, b))), b = (u & 62914560) === u ? ms - Xe() : (u & 4194048) === u ? qy - Xe() : 0, b = jw(
      m,
      b
    ), b !== null)) {
      Ga = u, t.cancelPendingCommit = b(
        Wp.bind(
          null,
          t,
          e,
          u,
          a,
          l,
          n,
          i,
          o,
          c,
          s,
          f,
          m,
          null,
          d,
          p
        )
      ), Ll(t, u, i, !s);
      return;
    }
    Wp(
      t,
      e,
      u,
      a,
      l,
      n,
      i,
      o,
      c,
      s,
      f,
      m
    );
  }
  function qS(t) {
    for (var e = t; ; ) {
      var a = e.tag;
      if ((a === 0 || a === 11 || a === 15) && e.flags & 16384 && (a = e.updateQueue, a !== null && (a = a.stores, a !== null)))
        for (var l = 0; l < a.length; l++) {
          var n = a[l], u = n.getSnapshot;
          n = n.value;
          try {
            if (!Ke(u(), n)) return !1;
          } catch {
            return !1;
          }
        }
      if (a = e.child, e.subtreeFlags & 16384 && a !== null)
        a.return = e, e = a;
      else {
        if (e === t) break;
        for (; e.sibling === null; ) {
          if (e.return === null || e.return === t) return !0;
          e = e.return;
        }
        e.sibling.return = e.return, e = e.sibling;
      }
    }
    return !0;
  }
  function Ll(t, e, a, l) {
    e = qv(t, e), e &= ~Vc, e &= ~Cn, t.suspendedLanes |= e, t.pingedLanes &= ~e, l && (t.warmLanes |= e), l = t.expirationTimes;
    for (var n = e; 0 < n; ) {
      var u = 31 - Ze(n), i = 1 << u;
      l[u] = -1, n &= ~i;
    }
    a !== 0 && jv(t, a, e);
  }
  function hs() {
    return (ct & 6) === 0 ? (oo(0, !1), !1) : !0;
  }
  function Gd() {
    if (et !== null) {
      if (mt === 0)
        var t = et.return;
      else
        t = et, ll = Yn = null, zd(t), Su = null, Gi = 0, t = et;
      for (; t !== null; )
        py(t.alternate, t), t = t.return;
      et = null;
    }
  }
  function Bu(t, e) {
    var a = t.timeoutHandle;
    return a !== -1 && (t.timeoutHandle = -1, iw(a)), a = t.cancelPendingCommit, a !== null && (t.cancelPendingCommit = null, a()), Ga = 0, Gd(), gt = t, et = a = nl(t.current, null), at = e, mt = 0, Le = null, ql = !1, Xu = to(t, e), Yd = !1, Mu = Qe = Vc = Cn = en = xt = 0, Me = Ri = null, Ur = !1, rl = qv(t, e), ns(), a;
  }
  function Gy(t, e) {
    K = null, Q.H = Lc, e === Gu || e === os ? (e = Sp(), mt = 3) : e === gd ? (e = Sp(), mt = 4) : mt = e === Bd ? 8 : e !== null && typeof e == "object" && typeof e.then == "function" ? 6 : 1, Le = e, et === null && (xt = 1, jc(
      t,
      ua(e, t.current)
    ));
  }
  function Qy() {
    var t = ce.current;
    return t === null ? !0 : (at & 4194048) === at ? he === null : (at & 62914560) === at || (at & 536870912) !== 0 ? t === he : !1;
  }
  function Xy() {
    var t = Q.H;
    return Q.H = Lc, t === null ? Lc : t;
  }
  function Vy() {
    var t = Q.A;
    return Q.A = HS, t;
  }
  function Kc() {
    xt = 4, ql || (at & 4194048) !== at && ce.current !== null || (Xu = !0), (en & 134217727) === 0 && (Cn & 134217727) === 0 || gt === null || Ll(
      gt,
      at,
      Qe,
      !1
    );
  }
  function Uf(t, e, a) {
    var l = ct;
    ct |= 2;
    var n = Xy(), u = Vy();
    (gt !== t || at !== e) && ($c = null, Bu(t, e)), e = !1;
    var i = xt;
    t: do
      try {
        if (mt !== 0 && et !== null) {
          var o = et, c = Le;
          switch (mt) {
            case 8:
              Gd(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              ce.current === null && (e = !0);
              var s = mt;
              if (mt = 0, Le = null, vu(t, o, c, s), a && Xu) {
                i = 0;
                break t;
              }
              break;
            default:
              s = mt, mt = 0, Le = null, vu(t, o, c, s);
          }
        }
        LS(), i = xt;
        break;
      } catch (f) {
        Gy(t, f);
      }
    while (!0);
    return e && t.shellSuspendCounter++, ll = Yn = null, ct = l, Q.H = n, Q.A = u, et === null && (gt = null, at = 0, ns()), i;
  }
  function LS() {
    for (; et !== null; ) Zy(et);
  }
  function jS(t, e) {
    var a = ct;
    ct |= 2;
    var l = Xy(), n = Vy();
    gt !== t || at !== e ? ($c = null, Zc = Xe() + 500, Bu(t, e)) : Xu = to(
      t,
      e
    );
    t: do
      try {
        if (mt !== 0 && et !== null) {
          e = et;
          var u = Le;
          e: switch (mt) {
            case 1:
              mt = 0, Le = null, vu(t, e, u, 1);
              break;
            case 2:
            case 9:
              if (Np(u)) {
                mt = 0, Le = null, Jp(e);
                break;
              }
              e = function() {
                mt !== 2 && mt !== 9 || gt !== t || (mt = 7), Va(t);
              }, u.then(e, e);
              break t;
            case 3:
              mt = 7;
              break t;
            case 4:
              mt = 5;
              break t;
            case 7:
              Np(u) ? (mt = 0, Le = null, Jp(e)) : (mt = 0, Le = null, vu(t, e, u, 7));
              break;
            case 5:
              var i = null;
              switch (et.tag) {
                case 26:
                  i = et.memoizedState;
                case 5:
                case 27:
                  var o = et;
                  if (i ? g0(i) : o.stateNode.complete) {
                    mt = 0, Le = null;
                    var c = o.sibling;
                    if (c !== null) et = c;
                    else {
                      var s = o.return;
                      s !== null ? (et = s, ps(s)) : et = null;
                    }
                    break e;
                  }
              }
              mt = 0, Le = null, vu(t, e, u, 5);
              break;
            case 6:
              mt = 0, Le = null, vu(t, e, u, 6);
              break;
            case 8:
              Gd(), xt = 6;
              break t;
            default:
              throw Error(S(462));
          }
        }
        YS();
        break;
      } catch (f) {
        Gy(t, f);
      }
    while (!0);
    return ll = Yn = null, Q.H = l, Q.A = n, ct = a, et !== null ? 0 : (gt = null, at = 0, ns(), xt);
  }
  function YS() {
    for (; et !== null && !nN(); )
      Zy(et);
  }
  function Zy(t) {
    var e = hy(t.alternate, t, rl);
    t.memoizedProps = t.pendingProps, e === null ? ps(t) : et = e;
  }
  function Jp(t) {
    var e = t, a = e.alternate;
    switch (e.tag) {
      case 15:
      case 0:
        e = xp(
          a,
          e,
          e.pendingProps,
          e.type,
          void 0,
          at
        );
        break;
      case 11:
        e = xp(
          a,
          e,
          e.pendingProps,
          e.type.render,
          e.ref,
          at
        );
        break;
      case 5:
        zd(e);
        var l = e;
        l === It && (W ? (Dc(l), l.tag === 5 && l.stateNode != null && (Et = l.stateNode)) : (Dc(l), W = !0));
      default:
        py(a, e), e = et = vg(e, rl), e = hy(a, e, rl);
    }
    t.memoizedProps = t.pendingProps, e === null ? ps(t) : et = e;
  }
  function vu(t, e, a, l) {
    ll = Yn = null, zd(e), Su = null, Gi = 0;
    var n = e.return;
    try {
      if (CS(
        t,
        n,
        e,
        a,
        at
      )) {
        xt = 1, jc(
          t,
          ua(a, t.current)
        ), et = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw et = n, u;
      xt = 1, jc(
        t,
        ua(a, t.current)
      ), et = null;
      return;
    }
    e.flags & 32768 ? (W || l === 1 ? t = !0 : Xu || (at & 536870912) !== 0 ? t = !1 : (ql = t = !0, (l === 2 || l === 9 || l === 3 || l === 6) && (l = ce.current, l !== null && l.tag === 13 && (l.flags |= 16384))), $y(e, t)) : ps(e);
  }
  function ps(t) {
    var e = t;
    do {
      if ((e.flags & 32768) !== 0) {
        $y(
          e,
          ql
        );
        return;
      }
      t = e.return;
      var a = DS(
        e.alternate,
        e,
        rl
      );
      if (a !== null) {
        et = a;
        return;
      }
      if (e = e.sibling, e !== null) {
        et = e;
        return;
      }
      et = e = t;
    } while (e !== null);
    xt === 0 && (xt = 5);
  }
  function $y(t, e) {
    do {
      var a = BS(t.alternate, t);
      if (a !== null) {
        a.flags &= 32767, et = a;
        return;
      }
      if (a = t.return, a !== null && (a.flags |= 32768, a.subtreeFlags = 0, a.deletions = null), !e && (t = t.sibling, t !== null)) {
        et = t;
        return;
      }
      et = t = a;
    } while (t !== null);
    xt = 6, et = null;
  }
  function Wp(t, e, a, l, n, u, i, o, c, s, f, m) {
    t.cancelPendingCommit = null;
    do
      vs();
    while (Rt !== 0);
    if ((ct & 6) !== 0) throw Error(S(327));
    if (e !== null) {
      if (e === t.current) throw Error(S(177));
      t === gt && (et = gt = null, at = 0), Hn = e, Sa = t, Ga = a, xr = n, Ly = l, GS(
        t,
        e,
        a,
        i,
        o,
        c,
        m
      );
    }
  }
  function GS(t, e, a, l, n, u, i) {
    var o = e.lanes | e.childLanes;
    if (Hr = o, o |= rd, hN(
      t,
      a,
      o,
      l,
      n,
      u
    ), zu = null, (a & 335544064) === a ? (ku = vS(t), l = 10262) : (ku = null, l = 10256), (e.subtreeFlags & l) !== 0 || (e.flags & l) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, KS(Oc, function() {
      return Yr(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), Qc = !1, l = (e.flags & 13878) !== 0, (e.subtreeFlags & 13878) !== 0 || l) {
      l = Q.T, Q.T = null, n = st.p, st.p = 2, u = ct, ct |= 4;
      try {
        RS(t, e, a);
      } finally {
        ct = u, st.p = n, Q.T = l;
      }
    }
    Rt = 1, Qc ? Eu = dw(
      i,
      t.containerInfo,
      ku,
      qr,
      Lr,
      XS,
      jr,
      Yr,
      QS,
      null,
      null
    ) : (qr(), Lr(), jr());
  }
  function QS(t) {
    if (Rt !== 0) {
      var e = Sa.onRecoverableError;
      e(t, { componentStack: null });
    }
  }
  function XS() {
    Rt === 3 && (Rt = 0, Dy(Hn, Sa), Rt = 4);
  }
  function qr() {
    if (Rt === 1) {
      Rt = 0;
      var t = Sa, e = Hn, a = Ga, l = (e.flags & 13878) !== 0;
      if ((e.subtreeFlags & 13878) !== 0 || l) {
        l = Q.T, Q.T = null;
        var n = st.p;
        st.p = 2;
        var u = ct;
        ct |= 4;
        try {
          wi = Xc = !1, Ay(e, t, a), a = Vr;
          var i = cg(t.containerInfo), o = a.focusedElem, c = a.selectionRange;
          if (i !== o && o && o.ownerDocument && og(
            o.ownerDocument.documentElement,
            o
          )) {
            if (c !== null && fd(o)) {
              var s = c.start, f = c.end;
              if (f === void 0 && (f = s), "selectionStart" in o)
                o.selectionStart = s, o.selectionEnd = Math.min(
                  f,
                  o.value.length
                );
              else {
                var m = o.ownerDocument || document, d = m && m.defaultView || window;
                if (d.getSelection) {
                  var p = d.getSelection(), b = o.textContent.length, w = Math.min(c.start, b), R = c.end === void 0 ? w : Math.min(c.end, b);
                  !p.extend && w > R && (i = R, R = w, w = i);
                  var h = dp(
                    o,
                    w
                  ), r = dp(
                    o,
                    R
                  );
                  if (h && r && (p.rangeCount !== 1 || p.anchorNode !== h.node || p.anchorOffset !== h.offset || p.focusNode !== r.node || p.focusOffset !== r.offset)) {
                    var v = m.createRange();
                    v.setStart(h.node, h.offset), p.removeAllRanges(), w > R ? (p.addRange(v), p.extend(r.node, r.offset)) : (v.setEnd(r.node, r.offset), p.addRange(v));
                  }
                }
              }
            }
            for (m = [], p = o; p = p.parentNode; )
              p.nodeType === 1 && m.push({
                element: p,
                left: p.scrollLeft,
                top: p.scrollTop
              });
            for (typeof o.focus == "function" && o.focus(), o = 0; o < m.length; o++) {
              var y = m[o];
              y.element.scrollLeft = y.left, y.element.scrollTop = y.top;
            }
          }
          qu = !!Xr, Vr = Xr = null;
        } finally {
          ct = u, st.p = n, Q.T = l;
        }
      }
      t.current = e, Rt = 2;
    }
  }
  function Lr() {
    if (Rt === 2) {
      Rt = 0;
      var t = Sa, e = Hn, a = (e.flags & 8772) !== 0;
      if ((e.subtreeFlags & 8772) !== 0 || a) {
        a = Q.T, Q.T = null;
        var l = st.p;
        st.p = 2;
        var n = ct;
        ct |= 4;
        try {
          Ey(t, e.alternate, e);
        } finally {
          ct = n, st.p = l, Q.T = a;
        }
      }
      Rt = 3;
    }
  }
  function jr() {
    if (Rt === 4 || Rt === 3) {
      Rt = 0;
      var t = Eu;
      Eu = null, uN();
      var e = Sa, a = Hn, l = Ga, n = Ly, u = (l & 335544064) === l ? 10262 : 10256;
      if ((a.subtreeFlags & u) !== 0 || (a.flags & u) !== 0 ? Rt = 5 : (Rt = 0, Hn = Sa = null, Ky(e, e.pendingLanes)), u = e.pendingLanes, u === 0 && ($l = null), nd(l), a = a.stateNode, Ve && typeof Ve.onCommitFiberRoot == "function")
        try {
          Ve.onCommitFiberRoot(
            Pi,
            a,
            void 0,
            (a.current.flags & 128) === 128
          );
        } catch {
        }
      if (n !== null) {
        a = Q.T, u = st.p, st.p = 2, Q.T = null;
        try {
          for (var i = e.onRecoverableError, o = 0; o < n.length; o++) {
            var c = n[o];
            i(c.value, {
              componentStack: c.stack
            });
          }
        } finally {
          Q.T = a, st.p = u;
        }
      }
      if (n = zu, i = ku, ku = null, n !== null && (zu = null, i === null && (i = []), t !== null))
        for (c = 0; c < n.length; c++)
          a = (0, n[c])(
            i
          ), a !== void 0 && t.finished.finally(a);
      (Ga & 3) !== 0 && vs(), Va(e), u = e.pendingLanes, (l & 261930) !== 0 && (u & 42) !== 0 ? e === yc ? Ui++ : (Ui = 0, yc = e) : (Ui = 0, yc = null), oo(0, !1);
    }
  }
  function Ky(t, e) {
    (t.pooledCacheLanes &= e) === 0 && (e = t.pooledCache, e != null && (t.pooledCache = null, no(e)));
  }
  function vs() {
    return Eu !== null && (Eu.skipTransition(), Eu = null), qr(), Lr(), jr(), Yr();
  }
  function Yr() {
    if (Rt !== 5) return !1;
    var t = Sa, e = Hr;
    Hr = 0;
    var a = nd(Ga), l = Q.T, n = st.p;
    try {
      st.p = 32 > a ? 32 : a, Q.T = null, a = xr, xr = null;
      var u = Sa, i = Ga;
      if (Rt = 0, Hn = Sa = null, Ga = 0, (ct & 6) !== 0) throw Error(S(331));
      var o = ct;
      if (ct |= 4, Hy(u.current), By(
        u,
        u.current,
        i,
        a
      ), ct = o, oo(0, !1), Ve && typeof Ve.onPostCommitFiberRoot == "function")
        try {
          Ve.onPostCommitFiberRoot(Pi, u);
        } catch {
        }
      return !0;
    } finally {
      st.p = n, Q.T = l, Ky(t, e);
    }
  }
  function Fp(t, e, a) {
    e = ua(a, e), e = Nr(t.stateNode, e, 2), t = Xl(t, e, 2), t !== null && (eo(t, 2), Va(t));
  }
  function pt(t, e, a) {
    if (t.tag === 3)
      Fp(t, t, a);
    else
      for (; e !== null; ) {
        if (e.tag === 3) {
          Fp(
            e,
            t,
            a
          );
          break;
        } else if (e.tag === 1) {
          var l = e.stateNode;
          if (typeof e.type.getDerivedStateFromError == "function" || typeof l.componentDidCatch == "function" && ($l === null || !$l.has(l))) {
            t = ua(a, t), a = sy(2), l = Xl(e, a, 2), l !== null && (fy(
              a,
              l,
              e,
              t
            ), eo(l, 2), Va(l));
            break;
          }
        }
        e = e.return;
      }
  }
  function Hf(t, e, a) {
    var l = t.pingCache;
    if (l === null) {
      l = t.pingCache = new xS();
      var n = /* @__PURE__ */ new Set();
      l.set(e, n);
    } else
      n = l.get(e), n === void 0 && (n = /* @__PURE__ */ new Set(), l.set(e, n));
    n.has(a) || (Yd = !0, n.add(a), t = VS.bind(null, t, e, a), e.then(t, t));
  }
  function VS(t, e, a) {
    var l = t.pingCache;
    l !== null && l.delete(e), t.pingedLanes |= t.suspendedLanes & a, t.warmLanes &= ~a, gt === t && (at & a) === a && ((xt === 4 || xt === 3 && (at & 62914560) === at && 300 > Xe() - ms) && (ct & 2) === 0 ? Bu(t, 0) : Vc |= a, Mu === at && (Mu = 0)), Va(t);
  }
  function Jy(t, e) {
    e === 0 && (e = Lv()), t = jn(t, e), t !== null && (eo(t, e), Va(t));
  }
  function ZS(t) {
    var e = t.memoizedState, a = 0;
    e !== null && (a = e.retryLane), Jy(t, a);
  }
  function $S(t, e) {
    var a = 0;
    switch (t.tag) {
      case 31:
      case 13:
        var l = t.stateNode, n = t.memoizedState;
        n !== null && (a = n.retryLane);
        break;
      case 19:
        l = t.stateNode;
        break;
      case 22:
        l = t.stateNode._retryCache;
        break;
      default:
        throw Error(S(314));
    }
    l !== null && l.delete(e), Jy(t, a);
  }
  function KS(t, e) {
    return ad(t, e);
  }
  var Ru = null, nu = null, Gr = !1, Jc = !1, xf = !1, jl = 0;
  function Va(t) {
    t !== nu && t.next === null && (nu === null ? Ru = nu = t : nu = nu.next = t), Jc = !0, Gr || (Gr = !0, WS());
  }
  function oo(t, e) {
    if (!xf && Jc) {
      xf = !0;
      do
        for (var a = !1, l = Ru; l !== null; ) {
          if (!e)
            if (t !== 0) {
              var n = l.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = l.suspendedLanes, o = l.pingedLanes;
                u = (1 << 31 - Ze(42 | t) + 1) - 1, u &= n & ~(i & ~o), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (a = !0, Ip(l, u));
            } else
              u = at, u = Pc(
                l,
                l === gt ? u : 0,
                l.cancelPendingCommit !== null || l.timeoutHandle !== -1
              ), (u & 3) === 0 || to(l, u) || (a = !0, Ip(l, u));
          l = l.next;
        }
      while (a);
      xf = !1;
    }
  }
  function JS() {
    Wy();
  }
  function Wy() {
    Jc = Gr = !1;
    var t = 0;
    jl !== 0 && uw() && (t = jl);
    for (var e = Xe(), a = null, l = Ru; l !== null; ) {
      var n = l.next, u = Fy(l, e);
      u === 0 ? (l.next = null, a === null ? Ru = n : a.next = n, n === null && (nu = a)) : (a = l, (t !== 0 || (u & 3) !== 0) && (Jc = !0)), l = n;
    }
    Rt !== 0 && Rt !== 5 || oo(t, !1), jl !== 0 && (jl = 0);
  }
  function Fy(t, e) {
    for (var a = t.suspendedLanes, l = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - Ze(u), o = 1 << i, c = n[i];
      c === -1 ? ((o & a) === 0 || (o & l) !== 0) && (n[i] = mN(o, e)) : c <= e && (t.expiredLanes |= o), u &= ~o;
    }
    if (e = gt, a = at, a = Pc(
      t,
      t === e ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l = t.callbackNode, a === 0 || t === e && (mt === 2 || mt === 9) || t.cancelPendingCommit !== null)
      return l !== null && l !== null && pf(l), t.callbackNode = null, t.callbackPriority = 0;
    if ((a & 3) === 0 || to(t, a)) {
      if (e = a & -a, e === t.callbackPriority) return e;
      switch (l !== null && pf(l), nd(a)) {
        case 2:
        case 8:
          a = Hv;
          break;
        case 32:
          a = Oc;
          break;
        case 268435456:
          a = xv;
          break;
        default:
          a = Oc;
      }
      return l = Iy.bind(null, t), a = ad(a, l), t.callbackPriority = e, t.callbackNode = a, e;
    }
    return l !== null && l !== null && pf(l), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function Iy(t, e) {
    if (Rt !== 0 && Rt !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var a = t.callbackNode;
    if (vs() && t.callbackNode !== a)
      return null;
    var l = at;
    return l = Pc(
      t,
      t === gt ? l : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l === 0 ? null : (Yy(t, l, e), Fy(t, Xe()), t.callbackNode != null && t.callbackNode === a ? Iy.bind(null, t) : null);
  }
  function Ip(t, e) {
    if (vs()) return null;
    Yy(t, e, !0);
  }
  function WS() {
    ow(function() {
      (ct & 6) !== 0 ? ad(
        Uv,
        JS
      ) : Wy();
    });
  }
  function Qd() {
    if (jl === 0) {
      var t = Dn;
      t === 0 && (t = Lo, Lo <<= 1, (Lo & 261888) === 0 && (Lo = 256)), jl = t;
    }
    return jl;
  }
  function Pp(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : ic(t);
  }
  function FS(t, e, a, l, n) {
    if (e === "submit" && a && a.stateNode === n) {
      var u = Pp(
        (n[He] || null).action
      ), i = l.submitter;
      i && (e = (e = i[He] || null) ? Pp(e.formAction) : i.getAttribute("formAction"), e !== null && (u = e, i = null));
      var o = new es(
        "action",
        "action",
        null,
        l,
        n
      );
      t.push({
        event: o,
        listeners: [
          {
            instance: null,
            listener: function() {
              if (l.defaultPrevented) {
                if (jl !== 0) {
                  var c = new FormData(n, i);
                  yr(
                    a,
                    {
                      pending: !0,
                      data: c,
                      method: n.method,
                      action: u
                    },
                    null,
                    c
                  );
                }
              } else
                typeof u == "function" && (o.preventDefault(), c = new FormData(n, i), yr(
                  a,
                  {
                    pending: !0,
                    data: c,
                    method: n.method,
                    action: u
                  },
                  u,
                  c
                ));
            },
            currentTarget: n
          }
        ]
      });
    }
  }
  for (tc = 0; tc < or.length; tc++)
    ec = or[tc], tv = ec.toLowerCase(), ev = ec[0].toUpperCase() + ec.slice(1), wa(
      tv,
      "on" + ev
    );
  var ec, tv, ev, tc;
  wa(fg, "onAnimationEnd");
  wa(rg, "onAnimationIteration");
  wa(dg, "onAnimationStart");
  wa("dblclick", "onDoubleClick");
  wa("focusin", "onFocus");
  wa("focusout", "onBlur");
  wa(cS, "onTransitionRun");
  wa(sS, "onTransitionStart");
  wa(fS, "onTransitionCancel");
  wa(mg, "onTransitionEnd");
  Cu("onMouseEnter", ["mouseout", "mouseover"]);
  Cu("onMouseLeave", ["mouseout", "mouseover"]);
  Cu("onPointerEnter", ["pointerout", "pointerover"]);
  Cu("onPointerLeave", ["pointerout", "pointerover"]);
  qn(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  qn(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  qn("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  qn(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  qn(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  qn(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var Vi = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), IS = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(Vi)
  );
  function Py(t, e) {
    e = (e & 4) !== 0;
    for (var a = 0; a < t.length; a++) {
      var l = t[a], n = l.event;
      l = l.listeners;
      t: {
        var u = void 0;
        if (e)
          for (var i = l.length - 1; 0 <= i; i--) {
            var o = l[i], c = o.instance, s = o.currentTarget;
            if (o = o.listener, c !== u && n.isPropagationStopped())
              break t;
            u = o, n.currentTarget = s;
            try {
              u(n);
            } catch (f) {
              _c(f);
            }
            n.currentTarget = null, u = c;
          }
        else
          for (i = 0; i < l.length; i++) {
            if (o = l[i], c = o.instance, s = o.currentTarget, o = o.listener, c !== u && n.isPropagationStopped())
              break t;
            u = o, n.currentTarget = s;
            try {
              u(n);
            } catch (f) {
              _c(f);
            }
            n.currentTarget = null, u = c;
          }
      }
    }
  }
  function tt(t, e) {
    var a = e[Jh];
    a === void 0 && (a = e[Jh] = /* @__PURE__ */ new Set());
    var l = t + "__bubble";
    a.has(l) || (t0(e, t, 2, !1), a.add(l));
  }
  function qf(t, e, a) {
    var l = 0;
    e && (l |= 4), t0(
      a,
      t,
      l,
      e
    );
  }
  var ac = "_reactListening" + Math.random().toString(36).slice(2);
  function Xd(t) {
    if (!t[ac]) {
      t[ac] = !0, Vv.forEach(function(a) {
        a !== "selectionchange" && (IS.has(a) || qf(a, !1, t), qf(a, !0, t));
      });
      var e = t.nodeType === 9 ? t : t.ownerDocument;
      e === null || e[ac] || (e[ac] = !0, qf("selectionchange", !1, e));
    }
  }
  function t0(t, e, a, l) {
    switch (E0(e)) {
      case 2:
        var n = Xw;
        break;
      case 8:
        n = Vw;
        break;
      default:
        n = Fd;
    }
    a = n.bind(
      null,
      e,
      a,
      t
    ), n = void 0, !lr || e !== "touchstart" && e !== "touchmove" && e !== "wheel" || (n = !0), l ? n !== void 0 ? t.addEventListener(e, a, {
      capture: !0,
      passive: n
    }) : t.addEventListener(e, a, !0) : n !== void 0 ? t.addEventListener(e, a, {
      passive: n
    }) : t.addEventListener(e, a, !1);
  }
  function Lf(t, e, a, l, n) {
    var u = l;
    if ((e & 1) === 0 && (e & 2) === 0 && l !== null)
      t: for (; ; ) {
        if (l === null) return;
        var i = l.tag;
        if (i === 3 || i === 4) {
          var o = l.stateNode.containerInfo;
          if (o === n) break;
          if (i === 4)
            for (i = l.return; i !== null; ) {
              var c = i.tag;
              if ((c === 3 || c === 4) && i.stateNode.containerInfo === n)
                return;
              i = i.return;
            }
          for (; o !== null; ) {
            if (i = wn(o), i === null) return;
            if (c = i.tag, c === 5 || c === 6 || c === 26 || c === 27) {
              l = u = i;
              continue t;
            }
            o = o.parentNode;
          }
        }
        l = l.return;
      }
    Pv(function() {
      var s = u, f = id(a), m = [];
      t: {
        var d = hg.get(t);
        if (d !== void 0) {
          var p = es, b = t;
          switch (t) {
            case "keypress":
              if (cc(a) === 0) break t;
            case "keydown":
            case "keyup":
              p = qN;
              break;
            case "focusin":
              b = "focus", p = Sf;
              break;
            case "focusout":
              b = "blur", p = Sf;
              break;
            case "beforeblur":
            case "afterblur":
              p = Sf;
              break;
            case "click":
              if (a.button === 2) break t;
            case "auxclick":
            case "dblclick":
            case "mousedown":
            case "mousemove":
            case "mouseup":
            case "mouseout":
            case "mouseover":
            case "contextmenu":
              p = lp;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              p = kN;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              p = QN;
              break;
            case fg:
            case rg:
            case dg:
              p = _N;
              break;
            case mg:
              p = VN;
              break;
            case "scroll":
            case "scrollend":
              p = EN;
              break;
            case "wheel":
              p = $N;
              break;
            case "copy":
            case "cut":
            case "paste":
              p = MN;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              p = up;
              break;
            case "submit":
              p = YN;
              break;
            case "toggle":
            case "beforetoggle":
              p = JN;
          }
          var w = (e & 4) !== 0, R = !w && (t === "scroll" || t === "scrollend"), h = w ? d !== null ? d + "Capture" : null : d;
          w = [];
          for (var r = s, v; r !== null; ) {
            var y = r;
            if (v = y.stateNode, y = y.tag, y !== 5 && y !== 26 && y !== 27 || v === null || h === null || (y = xi(r, h), y != null && w.push(
              Zi(r, y, v)
            )), R) break;
            r = r.return;
          }
          0 < w.length && (d = new p(
            d,
            b,
            null,
            a,
            f
          ), m.push({ event: d, listeners: w }));
        }
      }
      if ((e & 7) === 0) {
        t: {
          if (p = t === "mouseover" || t === "pointerover", d = t === "mouseout" || t === "pointerout", p && a !== ar && (b = a.relatedTarget || a.fromElement) && (wn(b) || b[ju]))
            break t;
          (d || p) && (b = f.window === f ? f : (p = f.ownerDocument) ? p.defaultView || p.parentWindow : window, d ? (p = a.relatedTarget || a.toElement, d = s, p = p ? wn(p) : null, p !== null && (R = Ii(p), w = p.tag, p !== R || w !== 5 && w !== 27 && w !== 6) && (p = null)) : (d = null, p = s), d !== p && (w = lp, y = "onMouseLeave", h = "onMouseEnter", r = "mouse", (t === "pointerout" || t === "pointerover") && (w = up, y = "onPointerLeave", h = "onPointerEnter", r = "pointer"), R = d == null ? b : Ni(d), v = p == null ? b : Ni(p), b = new w(
            y,
            r + "leave",
            d,
            a,
            f
          ), b.target = R, b.relatedTarget = v, y = null, wn(f) === s && (w = new w(
            h,
            r + "enter",
            p,
            a,
            f
          ), w.target = v, w.relatedTarget = R, y = w), R = y, w = d && p ? Xf(
            d,
            p,
            PS
          ) : null, d !== null && av(
            m,
            b,
            d,
            w,
            !1
          ), p !== null && R !== null && av(
            m,
            R,
            p,
            w,
            !0
          )));
        }
        t: {
          if (d = s ? Ni(s) : window, p = d.nodeName && d.nodeName.toLowerCase(), p === "select" || p === "input" && d.type === "file")
            var C = sp;
          else if (cp(d))
            if (ug)
              C = uS;
            else {
              C = lS;
              var x = aS;
            }
          else
            p = d.nodeName, !p || p.toLowerCase() !== "input" || d.type !== "checkbox" && d.type !== "radio" ? s && ud(s.elementType) && (C = sp) : C = nS;
          if (C && (C = C(t, s))) {
            ng(
              m,
              C,
              a,
              f
            );
            break t;
          }
          x && x(t, d, s);
        }
        switch (x = s ? Ni(s) : window, t) {
          case "focusin":
            (cp(x) || x.contentEditable === "true") && (fu = x, ur = s, zi = null);
            break;
          case "focusout":
            zi = ur = fu = null;
            break;
          case "mousedown":
            ir = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            ir = !1, mp(m, a, f);
            break;
          case "selectionchange":
            if (oS) break;
          case "keydown":
          case "keyup":
            mp(m, a, f);
        }
        var k;
        if (sd)
          t: {
            switch (t) {
              case "compositionstart":
                var D = "onCompositionStart";
                break t;
              case "compositionend":
                D = "onCompositionEnd";
                break t;
              case "compositionupdate":
                D = "onCompositionUpdate";
                break t;
            }
            D = void 0;
          }
        else
          su ? ag(t, a) && (D = "onCompositionEnd") : t === "keydown" && a.keyCode === 229 && (D = "onCompositionStart");
        D && (eg && a.locale !== "ko" && (su || D !== "onCompositionStart" ? D === "onCompositionEnd" && su && (k = tg()) : (Hl = f, od = "value" in Hl ? Hl.value : Hl.textContent, su = !0)), x = Wc(s, D), 0 < x.length && (D = new np(
          D,
          t,
          null,
          a,
          f
        ), m.push({ event: D, listeners: x }), k ? D.data = k : (k = lg(a), k !== null && (D.data = k)))), (k = FN ? IN(t, a) : PN(t, a)) && (D = Wc(s, "onBeforeInput"), 0 < D.length && (x = new np(
          "onBeforeInput",
          "beforeinput",
          null,
          a,
          f
        ), m.push({
          event: x,
          listeners: D
        }), x.data = k)), FS(
          m,
          t,
          s,
          a,
          f
        );
      }
      Py(m, e);
    });
  }
  function Zi(t, e, a) {
    return {
      instance: t,
      listener: e,
      currentTarget: a
    };
  }
  function Wc(t, e) {
    for (var a = e + "Capture", l = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = xi(t, a), n != null && l.unshift(
        Zi(t, n, u)
      ), n = xi(t, e), n != null && l.push(
        Zi(t, n, u)
      )), t.tag === 3) return l;
      t = t.return;
    }
    return [];
  }
  function PS(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function av(t, e, a, l, n) {
    for (var u = e._reactName, i = []; a !== null && a !== l; ) {
      var o = a, c = o.alternate, s = o.stateNode;
      if (o = o.tag, c !== null && c === l) break;
      o !== 5 && o !== 26 && o !== 27 || s === null || (c = s, n ? (s = xi(a, u), s != null && i.unshift(
        Zi(a, s, c)
      )) : n || (s = xi(a, u), s != null && i.push(
        Zi(a, s, c)
      ))), a = a.return;
    }
    i.length !== 0 && t.push({ event: e, listeners: i });
  }
  var tw = /\r\n?/g, ew = /\u0000|\uFFFD/g;
  function lv(t) {
    return (typeof t == "string" ? t : "" + t).replace(tw, `
`).replace(ew, "");
  }
  function e0(t, e) {
    return e = lv(e), lv(t) === e;
  }
  function ht(t, e, a, l, n, u) {
    switch (a) {
      case "children":
        if (typeof l == "string")
          e === "body" || e === "textarea" && l === "" || _u(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          e !== "body" && _u(t, "" + l);
        else return;
        break;
      case "className":
        Go(t, "class", l);
        break;
      case "tabIndex":
        Go(t, "tabindex", l);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        Go(t, a, l);
        break;
      case "style":
        Iv(t, l, u);
        return;
      case "data":
        if (e !== "object") {
          Go(t, "data", l);
          break;
        }
      case "src":
      case "href":
        if (l === "" && (e !== "a" || a !== "href")) {
          t.removeAttribute(a);
          break;
        }
        if (l == null || typeof l == "function" || typeof l == "symbol" || typeof l == "boolean") {
          t.removeAttribute(a);
          break;
        }
        l = ic(l), t.setAttribute(a, l);
        break;
      case "action":
      case "formAction":
        if (typeof l == "function") {
          t.setAttribute(
            a,
            "javascript:throw new Error('A React form was unexpectedly submitted. If you called form.submit() manually, consider using form.requestSubmit() instead. If you\\'re trying to use event.stopPropagation() in a submit event handler, consider also calling event.preventDefault().')"
          );
          break;
        } else
          typeof u == "function" && (a === "formAction" ? (e !== "input" && ht(t, e, "name", n.name, n, null), ht(
            t,
            e,
            "formEncType",
            n.formEncType,
            n,
            null
          ), ht(
            t,
            e,
            "formMethod",
            n.formMethod,
            n,
            null
          ), ht(
            t,
            e,
            "formTarget",
            n.formTarget,
            n,
            null
          )) : (ht(t, e, "encType", n.encType, n, null), ht(t, e, "method", n.method, n, null), ht(t, e, "target", n.target, n, null)));
        if (l == null || typeof l == "symbol" || typeof l == "boolean") {
          t.removeAttribute(a);
          break;
        }
        l = ic(l), t.setAttribute(a, l);
        break;
      case "onClick":
        l != null && (t.onclick = qa);
        return;
      case "onScroll":
        l != null && tt("scroll", t);
        return;
      case "onScrollEnd":
        l != null && tt("scrollend", t);
        return;
      case "dangerouslySetInnerHTML":
        if (l != null) {
          if (typeof l != "object" || !("__html" in l))
            throw Error(S(61));
          if (a = l.__html, a != null) {
            if (n.children != null) throw Error(S(60));
            u?.__html !== a && (() => {
              throw Error("This page makes no HTML from text.");
            })();
          }
        }
        break;
      case "multiple":
        t.multiple = l && typeof l != "function" && typeof l != "symbol";
        break;
      case "muted":
        t.muted = l && typeof l != "function" && typeof l != "symbol";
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
        if (l == null || typeof l == "function" || typeof l == "boolean" || typeof l == "symbol") {
          t.removeAttribute("xlink:href");
          break;
        }
        a = ic(l), t.setAttributeNS(
          "http://www.w3.org/1999/xlink",
          "xlink:href",
          a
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
        l != null && typeof l != "function" && typeof l != "symbol" ? t.setAttribute(a, l) : t.removeAttribute(a);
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
        l && typeof l != "function" && typeof l != "symbol" ? t.setAttribute(a, "") : t.removeAttribute(a);
        break;
      case "capture":
      case "download":
        l === !0 ? t.setAttribute(a, "") : l !== !1 && l != null && typeof l != "function" && typeof l != "symbol" ? t.setAttribute(a, l) : t.removeAttribute(a);
        break;
      case "cols":
      case "rows":
      case "size":
      case "span":
        l != null && typeof l != "function" && typeof l != "symbol" && !isNaN(l) && 1 <= l ? t.setAttribute(a, l) : t.removeAttribute(a);
        break;
      case "rowSpan":
      case "start":
        l == null || typeof l == "function" || typeof l == "symbol" || isNaN(l) ? t.removeAttribute(a) : t.setAttribute(a, l);
        break;
      case "popover":
        tt("beforetoggle", t), tt("toggle", t), uc(t, "popover", l);
        break;
      case "xlinkActuate":
        tl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          l
        );
        break;
      case "xlinkArcrole":
        tl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          l
        );
        break;
      case "xlinkRole":
        tl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          l
        );
        break;
      case "xlinkShow":
        tl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          l
        );
        break;
      case "xlinkTitle":
        tl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          l
        );
        break;
      case "xlinkType":
        tl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          l
        );
        break;
      case "xmlBase":
        tl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          l
        );
        break;
      case "xmlLang":
        tl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          l
        );
        break;
      case "xmlSpace":
        tl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          l
        );
        break;
      case "is":
        uc(t, "is", l);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < a.length) || a[0] !== "o" && a[0] !== "O" || a[1] !== "n" && a[1] !== "N")
          a = wN.get(a) || a, uc(t, a, l);
        else return;
    }
    ot = !0;
  }
  function Qr(t, e, a, l, n, u) {
    switch (a) {
      case "style":
        Iv(t, l, u);
        return;
      case "dangerouslySetInnerHTML":
        if (l != null) {
          if (typeof l != "object" || !("__html" in l))
            throw Error(S(61));
          if (a = l.__html, a != null) {
            if (n.children != null) throw Error(S(60));
            u?.__html !== a && (() => {
              throw Error("This page makes no HTML from text.");
            })();
          }
        }
        break;
      case "children":
        if (typeof l == "string") _u(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          _u(t, "" + l);
        else return;
        break;
      case "onScroll":
        l != null && tt("scroll", t);
        return;
      case "onScrollEnd":
        l != null && tt("scrollend", t);
        return;
      case "onClick":
        l != null && (t.onclick = qa);
        return;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "ref":
        return;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!Zv.hasOwnProperty(a))
          t: {
            if (a[0] === "o" && a[1] === "n" && (n = a.endsWith("Capture"), u = a.slice(2, n ? a.length - 7 : void 0), e = t[He] || null, e = e != null ? e[a] : null, typeof e == "function" && t.removeEventListener(u, e, n), typeof l == "function")) {
              typeof e != "function" && e !== null && (a in t ? t[a] = null : t.hasAttribute(a) && t.removeAttribute(a)), t.addEventListener(u, l, n);
              break t;
            }
            ot = !0, a in t ? t[a] = l : l === !0 ? t.setAttribute(a, "") : uc(t, a, l);
          }
        return;
    }
    ot = !0;
  }
  function oe(t, e, a) {
    switch (e) {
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
        tt("error", t), tt("load", t);
        var l = !1, n = !1, u;
        for (u in a)
          if (a.hasOwnProperty(u)) {
            var i = a[u];
            if (i != null)
              switch (u) {
                case "src":
                  l = !0;
                  break;
                case "srcSet":
                  n = !0;
                  break;
                case "children":
                case "dangerouslySetInnerHTML":
                  throw Error(S(137, e));
                default:
                  ht(t, e, u, i, a, null);
              }
          }
        n && ht(t, e, "srcSet", a.srcSet, a, null), l && ht(t, e, "src", a.src, a, null);
        return;
      case "input":
        tt("invalid", t);
        var o = u = i = n = null, c = null, s = null;
        for (l in a)
          if (a.hasOwnProperty(l)) {
            var f = a[l];
            if (f != null)
              switch (l) {
                case "name":
                  n = f;
                  break;
                case "type":
                  i = f;
                  break;
                case "checked":
                  c = f;
                  break;
                case "defaultChecked":
                  s = f;
                  break;
                case "value":
                  u = f;
                  break;
                case "defaultValue":
                  o = f;
                  break;
                case "children":
                case "dangerouslySetInnerHTML":
                  if (f != null)
                    throw Error(S(137, e));
                  break;
                default:
                  ht(t, e, l, f, a, null);
              }
          }
        Jv(
          t,
          u,
          o,
          c,
          s,
          i,
          n,
          !1
        );
        return;
      case "select":
        tt("invalid", t), l = i = u = null;
        for (n in a)
          if (a.hasOwnProperty(n) && (o = a[n], o != null))
            switch (n) {
              case "value":
                u = o;
                break;
              case "defaultValue":
                i = o;
                break;
              case "multiple":
                l = o;
              default:
                ht(t, e, n, o, a, null);
            }
        e = u, a = i, t.multiple = !!l, e != null ? yu(t, !!l, e, !1) : a != null && yu(t, !!l, a, !0);
        return;
      case "textarea":
        tt("invalid", t), u = n = l = null;
        for (i in a)
          if (a.hasOwnProperty(i) && (o = a[i], o != null))
            switch (i) {
              case "value":
                l = o;
                break;
              case "defaultValue":
                n = o;
                break;
              case "children":
                u = o;
                break;
              case "dangerouslySetInnerHTML":
                if (o != null) throw Error(S(91));
                break;
              default:
                ht(t, e, i, o, a, null);
            }
        Fv(t, l, n, u);
        return;
      case "option":
        for (c in a)
          a.hasOwnProperty(c) && (l = a[c], l != null) && (c === "selected" ? t.selected = l && typeof l != "function" && typeof l != "symbol" : ht(t, e, c, l, a, null));
        return;
      case "dialog":
        tt("beforetoggle", t), tt("toggle", t), tt("cancel", t), tt("close", t);
        break;
      case "iframe":
      case "object":
        tt("load", t);
        break;
      case "video":
      case "audio":
        for (l = 0; l < Vi.length; l++)
          tt(Vi[l], t);
        break;
      case "image":
        tt("error", t), tt("load", t);
        break;
      case "details":
        tt("toggle", t);
        break;
      case "embed":
      case "source":
      case "link":
        tt("error", t), tt("load", t);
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
        for (s in a)
          if (a.hasOwnProperty(s) && (l = a[s], l != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                throw Error(S(137, e));
              default:
                ht(t, e, s, l, a, null);
            }
        return;
      default:
        if (ud(e)) {
          for (f in a)
            a.hasOwnProperty(f) && (l = a[f], l !== void 0 && Qr(
              t,
              e,
              f,
              l,
              a,
              void 0
            ));
          return;
        }
    }
    for (o in a)
      a.hasOwnProperty(o) && (l = a[o], l != null && ht(t, e, o, l, a, null));
  }
  var aw = {};
  function lw(t, e, a, l) {
    switch (e) {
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
        var n = null, u = null, i = null, o = null, c = null, s = null, f = null;
        for (p in a) {
          var m = a[p];
          if (a.hasOwnProperty(p) && m != null)
            switch (p) {
              case "checked":
                break;
              case "value":
                break;
              case "defaultValue":
                c = m;
              default:
                l.hasOwnProperty(p) || ht(t, e, p, null, l, m);
            }
        }
        for (var d in l) {
          var p = l[d];
          if (m = a[d], l.hasOwnProperty(d) && (p != null || m != null))
            switch (d) {
              case "type":
                p !== m && (ot = !0), u = p;
                break;
              case "name":
                p !== m && (ot = !0), n = p;
                break;
              case "checked":
                p !== m && (ot = !0), s = p;
                break;
              case "defaultChecked":
                p !== m && (ot = !0), f = p;
                break;
              case "value":
                p !== m && (ot = !0), i = p;
                break;
              case "defaultValue":
                p !== m && (ot = !0), o = p;
                break;
              case "children":
              case "dangerouslySetInnerHTML":
                if (p != null)
                  throw Error(S(137, e));
                break;
              default:
                p !== m && ht(
                  t,
                  e,
                  d,
                  p,
                  l,
                  m
                );
            }
        }
        er(
          t,
          i,
          o,
          c,
          s,
          f,
          u,
          n
        );
        return;
      case "select":
        p = i = o = d = null;
        for (u in a)
          if (c = a[u], a.hasOwnProperty(u) && c != null)
            switch (u) {
              case "value":
                break;
              case "multiple":
                p = c;
              default:
                l.hasOwnProperty(u) || ht(
                  t,
                  e,
                  u,
                  null,
                  l,
                  c
                );
            }
        for (n in l)
          if (u = l[n], c = a[n], l.hasOwnProperty(n) && (u != null || c != null))
            switch (n) {
              case "value":
                u !== c && (ot = !0), d = u;
                break;
              case "defaultValue":
                u !== c && (ot = !0), o = u;
                break;
              case "multiple":
                u !== c && (ot = !0), i = u;
              default:
                u !== c && ht(
                  t,
                  e,
                  n,
                  u,
                  l,
                  c
                );
            }
        e = o, a = i, l = p, d != null ? yu(t, !!a, d, !1) : !!l != !!a && (e != null ? yu(t, !!a, e, !0) : yu(t, !!a, a ? [] : "", !1));
        return;
      case "textarea":
        p = d = null;
        for (o in a)
          if (n = a[o], a.hasOwnProperty(o) && n != null && !l.hasOwnProperty(o))
            switch (o) {
              case "value":
                break;
              case "children":
                break;
              default:
                ht(t, e, o, null, l, n);
            }
        for (i in l)
          if (n = l[i], u = a[i], l.hasOwnProperty(i) && (n != null || u != null))
            switch (i) {
              case "value":
                n !== u && (ot = !0), d = n;
                break;
              case "defaultValue":
                n !== u && (ot = !0), p = n;
                break;
              case "children":
                break;
              case "dangerouslySetInnerHTML":
                if (n != null) throw Error(S(91));
                break;
              default:
                n !== u && ht(t, e, i, n, l, u);
            }
        Wv(t, d, p);
        return;
      case "option":
        for (var b in a)
          d = a[b], a.hasOwnProperty(b) && d != null && !l.hasOwnProperty(b) && (b === "selected" ? t.selected = !1 : ht(
            t,
            e,
            b,
            null,
            l,
            d
          ));
        for (c in l)
          d = l[c], p = a[c], l.hasOwnProperty(c) && d !== p && (d != null || p != null) && (c === "selected" ? (d !== p && (ot = !0), t.selected = d && typeof d != "function" && typeof d != "symbol") : ht(
            t,
            e,
            c,
            d,
            l,
            p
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
        for (var w in a)
          d = a[w], a.hasOwnProperty(w) && d != null && !l.hasOwnProperty(w) && ht(t, e, w, null, l, d);
        for (s in l)
          if (d = l[s], p = a[s], l.hasOwnProperty(s) && d !== p && (d != null || p != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                if (d != null)
                  throw Error(S(137, e));
                break;
              default:
                ht(
                  t,
                  e,
                  s,
                  d,
                  l,
                  p
                );
            }
        return;
      default:
        if (ud(e)) {
          for (var R in a)
            d = a[R], a.hasOwnProperty(R) && d !== void 0 && !l.hasOwnProperty(R) && Qr(
              t,
              e,
              R,
              void 0,
              l,
              d
            );
          for (f in l)
            d = l[f], p = a[f], !l.hasOwnProperty(f) || d === p || d === void 0 && p === void 0 || Qr(
              t,
              e,
              f,
              d,
              l,
              p
            );
          return;
        }
    }
    for (var h in a)
      d = a[h], a.hasOwnProperty(h) && d != null && !l.hasOwnProperty(h) && ht(t, e, h, null, l, d);
    for (m in l)
      d = l[m], p = a[m], !l.hasOwnProperty(m) || d === p || d == null && p == null || ht(t, e, m, d, l, p);
  }
  function nv(t) {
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
  function nw() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, e = 0, a = performance.getEntriesByType("resource"), l = 0; l < a.length; l++) {
        var n = a[l], u = n.transferSize, i = n.initiatorType, o = n.duration;
        if (u && o && nv(i)) {
          for (i = 0, o = n.responseEnd, l += 1; l < a.length; l++) {
            var c = a[l], s = c.startTime;
            if (s > o) break;
            var f = c.transferSize, m = c.initiatorType;
            f && nv(m) && (c = c.responseEnd, i += f * (c < o ? 1 : (o - s) / (c - s)));
          }
          if (--l, e += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return e / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var Xr = null, Vr = null;
  function $i(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function uv(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function a0(t, e) {
    if (t === 0)
      switch (e) {
        case "svg":
          return 1;
        case "math":
          return 2;
        default:
          return 0;
      }
    return t === 1 && e === "foreignObject" ? 0 : t;
  }
  function l0(t, e, a, l) {
    return a = $i(
      a
    ).createElement(t), a[le] = l, a[He] = e, oe(a, t, e), Ft(a), a;
  }
  function Zr(t, e) {
    return t === "textarea" || t === "noscript" || typeof e.children == "string" || typeof e.children == "number" || typeof e.children == "bigint" || typeof e.dangerouslySetInnerHTML == "object" && e.dangerouslySetInnerHTML !== null && e.dangerouslySetInnerHTML.__html != null;
  }
  var jf = null;
  function uw() {
    var t = window.event;
    return t && t.type === "popstate" ? t === jf ? !1 : (jf = t, !0) : (jf = null, !1);
  }
  var Vd = typeof setTimeout == "function" ? setTimeout : void 0, iw = typeof clearTimeout == "function" ? clearTimeout : void 0, iv = typeof Promise == "function" ? Promise : void 0, ov = typeof requestAnimationFrame == "function" ? requestAnimationFrame : Vd, ow = typeof queueMicrotask == "function" ? queueMicrotask : typeof iv < "u" ? function(t) {
    return iv.resolve(null).then(t).catch(cw);
  } : Vd;
  function cw(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function ln(t) {
    return t === "head";
  }
  function cv(t, e) {
    var a = e, l = 0;
    do {
      var n = a.nextSibling;
      if (t.removeChild(a), n && n.nodeType === 8)
        if (a = n.data, a === "/$" || a === "/&") {
          if (l === 0) {
            t.removeChild(n), Lu(e);
            return;
          }
          l--;
        } else if (a === "$" || a === "$?" || a === "$~" || a === "$!" || a === "&")
          l++;
        else if (a === "html")
          Gf(
            t.ownerDocument.documentElement
          );
        else if (a === "head") {
          a = t.ownerDocument.head, Gf(a);
          for (var u = a.firstChild; u; ) {
            var i = u.nextSibling, o = u.nodeName;
            u[ao] || o === "SCRIPT" || o === "STYLE" || o === "LINK" && u.rel.toLowerCase() === "stylesheet" || a.removeChild(u), u = i;
          }
        } else
          a === "body" && Gf(t.ownerDocument.body);
      a = n;
    } while (a);
    Lu(e);
  }
  function sv(t, e) {
    var a = t;
    t = 0;
    do {
      var l = a.nextSibling;
      if (a.nodeType === 1 ? e ? (a._stashedDisplay = a.style.display, a.style.display = "none") : (a.style.display = a._stashedDisplay || "", a.getAttribute("style") === "" && a.removeAttribute("style")) : a.nodeType === 3 && (e ? (a._stashedText = a.nodeValue, a.nodeValue = "") : a.nodeValue = a._stashedText || ""), l && l.nodeType === 8)
        if (a = l.data, a === "/$") {
          if (t === 0) break;
          t--;
        } else
          a !== "$" && a !== "$?" && a !== "$~" && a !== "$!" || t++;
      a = l;
    } while (a);
  }
  function n0(t, e, a) {
    if (e = CSS.escape(e) !== e ? "r-" + btoa(e).replace(/=/g, "") : e, t.style.viewTransitionName = e, a != null && (t.style.viewTransitionClass = a), a = getComputedStyle(t), a.display === "inline") {
      if (e = t.getClientRects(), e.length === 1) var l = 1;
      else
        for (var n = l = 0; n < e.length; n++) {
          var u = e[n];
          0 < u.width && 0 < u.height && l++;
        }
      l === 1 && (t = t.style, t.display = e.length === 1 ? "inline-block" : "block", t.marginTop = "-" + a.paddingTop, t.marginBottom = "-" + a.paddingBottom);
    }
  }
  function u0(t, e) {
    t = t.style, e = e.style;
    var a = e != null ? e.hasOwnProperty("viewTransitionName") ? e.viewTransitionName : e.hasOwnProperty("view-transition-name") ? e["view-transition-name"] : null : null;
    t.viewTransitionName = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), a = e != null ? e.hasOwnProperty("viewTransitionClass") ? e.viewTransitionClass : e.hasOwnProperty("view-transition-class") ? e["view-transition-class"] : null : null, t.viewTransitionClass = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), t.display === "inline-block" && (e == null ? t.display = t.margin = "" : (a = e.display, t.display = a == null || typeof a == "boolean" ? "" : a, a = e.margin, a != null ? t.margin = a : (a = e.hasOwnProperty("marginTop") ? e.marginTop : e["margin-top"], t.marginTop = a == null || typeof a == "boolean" ? "" : a, e = e.hasOwnProperty("marginBottom") ? e.marginBottom : e["margin-bottom"], t.marginBottom = e == null || typeof e == "boolean" ? "" : e)));
  }
  function i0(t, e, a) {
    return a = a.ownerDocument.defaultView, {
      rect: t,
      abs: e.position === "absolute" || e.position === "fixed",
      clip: e.clipPath !== "none" || e.overflow !== "visible" || e.filter !== "none" || e.mask !== "none" || e.mask !== "none" || e.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= a.innerHeight && t.left <= a.innerWidth
    };
  }
  function $r(t) {
    var e = t.getBoundingClientRect(), a = getComputedStyle(t);
    return i0(e, a, t);
  }
  function sw(t) {
    var e = t.getBoundingClientRect();
    e = new DOMRect(
      e.x + 2e4,
      e.y + 2e4,
      e.width,
      e.height
    );
    var a = getComputedStyle(t);
    return i0(e, a, t);
  }
  function fw(t) {
    return t.documentElement.clientHeight;
  }
  function rw(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function dw(t, e, a, l, n, u, i, o, c) {
    var s = e.nodeType === 9 ? e : e.ownerDocument;
    try {
      var f = s.startViewTransition({
        update: function() {
          var d = s.defaultView, p = d.navigation && d.navigation.transition, b = s.fonts.status;
          l();
          var w = [];
          if (b === "loaded" && (fw(s), s.fonts.status === "loading" && w.push(s.fonts.ready)), b = w.length, t !== null)
            for (var R = t.suspenseyImages, h = 0, r = 0; r < R.length; r++) {
              var v = R[r];
              if (!v.complete) {
                var y = v.getBoundingClientRect();
                if (0 < y.bottom && 0 < y.right && y.top < d.innerHeight && y.left < d.innerWidth) {
                  if (h += y0(v), h > Sc) {
                    w.length = b;
                    break;
                  }
                  v = new Promise(
                    rw.bind(v)
                  ), w.push(v);
                }
              }
            }
          if (0 < w.length)
            return d = Promise.race([
              Promise.all(w),
              new Promise(function(C) {
                return setTimeout(C, 500);
              })
            ]).then(n, n), (p ? Promise.allSettled([p.finished, d]) : d).then(u, u);
          if (n(), p)
            return p.finished.then(
              u,
              u
            );
          u();
        },
        types: a
      });
      s.__reactViewTransition = f;
      var m = [];
      return f.ready.then(
        function() {
          for (var d = s.documentElement.getAnimations({
            subtree: !0
          }), p = 0; p < d.length; p++) {
            var b = d[p], w = b.effect, R = w.pseudoElement;
            if (R != null && R.startsWith("::view-transition")) {
              m.push(b), b = w.getKeyframes();
              for (var h = R = void 0, r = !0, v = 0; v < b.length; v++) {
                var y = b[v], C = y.width;
                if (R === void 0) R = C;
                else if (R !== C) {
                  r = !1;
                  break;
                }
                if (C = y.height, h === void 0) h = C;
                else if (h !== C) {
                  r = !1;
                  break;
                }
                delete y.width, delete y.height, y.transform === "none" && delete y.transform;
              }
              r && R !== void 0 && h !== void 0 && (w.setKeyframes(b), r = getComputedStyle(
                w.target,
                w.pseudoElement
              ), r.width !== R || r.height !== h) && (r = b[0], r.width = R, r.height = h, r = b[b.length - 1], r.width = R, r.height = h, w.setKeyframes(b));
            }
          }
          i();
        },
        function(d) {
          s.__reactViewTransition === f && (s.__reactViewTransition = null);
          try {
            typeof d == "object" && d !== null && d.name === "InvalidStateError" && (d.message === "View transition was skipped because document visibility state is hidden." || d.message === "Skipping view transition because document visibility state has become hidden." || d.message === "Skipping view transition because viewport size changed." || d.message === "Transition was aborted because of invalid state") && (d = null), d !== null && c(d);
          } finally {
            l(), n(), i();
          }
        }
      ), f.finished.finally(function() {
        for (var d = 0; d < m.length; d++)
          m[d].cancel();
        s.__reactViewTransition === f && (s.__reactViewTransition = null), o();
      }), f;
    } catch {
      return l(), n(), i(), null;
    }
  }
  function Tn(t, e) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + e + ")";
  }
  Tn.prototype.animate = function(t, e) {
    return e = typeof e == "number" ? { duration: e } : yt({}, e), e.pseudoElement = this._selector, this._scope.animate(t, e);
  };
  Tn.prototype.getAnimations = function() {
    for (var t = this._scope, e = this._selector, a = t.getAnimations({ subtree: !0 }), l = [], n = 0; n < a.length; n++) {
      var u = a[n].effect;
      u !== null && u.target === t && u.pseudoElement === e && l.push(a[n]);
    }
    return l;
  };
  Tn.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function o0(t) {
    return {
      name: t,
      group: new Tn("group", t),
      imagePair: new Tn("image-pair", t),
      old: new Tn("old", t),
      new: new Tn("new", t)
    };
  }
  function Je(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  Je.prototype.addEventListener = function(t, e, a) {
    var l = null, n = null;
    if (!(a != null && typeof a != "boolean" && (l = a.signal || null, l !== null && l.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (c0(u, t, e, a) === -1) {
        var i = this, o = e;
        a != null && typeof a != "boolean" && a.once === !0 && (o = function(c) {
          i.removeEventListener(
            t,
            e,
            a
          ), typeof e == "function" ? e.call(this, c) : e.handleEvent(c);
        }), l !== null && (n = i.removeEventListener.bind(
          i,
          t,
          e,
          a
        ), l.addEventListener("abort", n, { once: !0 }), n = l.removeEventListener.bind(l, "abort", n)), l = Uu(a), u.push({
          type: t,
          listener: e,
          optionsOrUseCapture: a,
          attachedListener: o,
          cleanup: n
        }), Ue(
          this._fragmentFiber.child,
          !1,
          mw,
          t,
          o,
          l
        );
      }
      this._eventListeners = u;
    }
  };
  function mw(t, e, a, l) {
    return Vt(t).addEventListener(
      e,
      a,
      l
    ), !1;
  }
  Je.prototype.removeEventListener = function(t, e, a) {
    var l = this._eventListeners;
    if (l !== null && (e = c0(
      l,
      t,
      e,
      a
    ), e !== -1)) {
      var n = l[e];
      a = n.attachedListener;
      var u = n.cleanup;
      n = Uu(n.optionsOrUseCapture), Ue(
        this._fragmentFiber.child,
        !1,
        hw,
        t,
        a,
        n
      ), l.splice(e, 1), u !== null && u();
    }
  };
  function hw(t, e, a, l) {
    return Vt(t).removeEventListener(
      e,
      a,
      l
    ), !1;
  }
  function Uu(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function fv(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function c0(t, e, a, l) {
    if (t.length === 0) return -1;
    l = fv(l);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === e && u.listener === a && fv(u.optionsOrUseCapture) === l)
        return n;
    }
    return -1;
  }
  Je.prototype.dispatchEvent = function(t) {
    var e = xn(
      this._fragmentFiber
    );
    if (e === null) return !0;
    e = Vt(e);
    var a = this._eventListeners;
    if (a !== null && 0 < a.length || !t.bubbles) {
      var l = e.nodeType === 9 ? e.createComment("") : document.createTextNode("");
      if (a)
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.addEventListener(
            u.type,
            u.attachedListener,
            Uu(u.optionsOrUseCapture)
          );
        }
      if (e.appendChild(l), t = l.dispatchEvent(t), a)
        for (n = 0; n < a.length; n++)
          u = a[n], l.removeEventListener(
            u.type,
            u.attachedListener,
            Uu(u.optionsOrUseCapture)
          );
      return e.removeChild(l), t;
    }
    return e.dispatchEvent(t);
  };
  Je.prototype.focus = function(t) {
    Ue(
      this._fragmentFiber.child,
      !0,
      s0,
      t,
      void 0,
      void 0
    );
  };
  function s0(t, e) {
    return t.tag === 6 ? !1 : (t = Vt(t), kw(t, e));
  }
  Je.prototype.focusLast = function(t) {
    var e = [];
    Ue(
      this._fragmentFiber.child,
      !0,
      Zd,
      e,
      void 0,
      void 0
    );
    for (var a = e.length - 1; 0 <= a && !s0(e[a], t); a--) ;
  };
  function Zd(t, e) {
    return e.push(t), !1;
  }
  Je.prototype.blur = function() {
    var t = xn(
      this._fragmentFiber
    );
    t !== null && (t = Vt(t), t = $i(t).activeElement, t !== null && Ue(
      this._fragmentFiber.child,
      !1,
      pw,
      t,
      void 0,
      void 0
    ));
  };
  function pw(t, e) {
    return t.tag === 6 ? !1 : (t = Vt(t), t === e || t.contains(e) ? (e.blur(), !0) : !1);
  }
  Je.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), Ue(
      this._fragmentFiber.child,
      !1,
      vw,
      t,
      void 0,
      void 0
    );
  };
  function vw(t, e) {
    return t.tag === 6 || (t = Vt(t), e.observe(t)), !1;
  }
  Je.prototype.unobserveUsing = function(t) {
    var e = this._observers;
    if (e !== null && e.has(t)) {
      e.delete(t), Ue(
        this._fragmentFiber.child,
        !1,
        gw,
        t,
        void 0,
        void 0
      );
      for (var a = e = 0; a < Na.length; a++) {
        var l = Na[a];
        l.fragmentInstance === this && l.observer === t ? t.unobserve(l.instance) : Na[e++] = l;
      }
      Na.length = e;
    }
  };
  function gw(t, e) {
    return t.tag === 6 || (t = Vt(t), e.unobserve(t)), !1;
  }
  var Na = [], Yf = !1;
  function yw(t, e, a) {
    Na.push({
      fragmentInstance: t,
      observer: e,
      instance: a
    }), Yf || (Yf = !0, Ow(function() {
      Yf = !1;
      var l = Na;
      Na = [];
      for (var n = 0; n < l.length; n++) {
        var u = l[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  Je.prototype.getClientRects = function() {
    var t = [];
    return Ue(
      this._fragmentFiber.child,
      !1,
      bw,
      t,
      void 0,
      void 0
    ), t;
  };
  function bw(t, e) {
    if (t.tag === 6) {
      t = t.stateNode;
      var a = t.ownerDocument.createRange();
      a.selectNodeContents(t), e.push.apply(e, a.getClientRects());
    } else
      t = Vt(t), e.push.apply(e, t.getClientRects());
    return !1;
  }
  Je.prototype.getRootNode = function(t) {
    var e = xn(
      this._fragmentFiber
    );
    return e === null ? this : Vt(e).getRootNode(t);
  };
  Je.prototype.compareDocumentPosition = function(t) {
    var e = xn(
      this._fragmentFiber
    );
    if (e === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var a = [];
    Ue(
      this._fragmentFiber.child,
      !1,
      Zd,
      a,
      void 0,
      void 0
    );
    var l = Vt(e);
    if (a.length === 0) {
      if (a = l, Qh(this._fragmentFiber)) {
        t: {
          for (e = this._fragmentFiber.return; e !== null; ) {
            if (e.tag === 4) {
              e = e.stateNode.containerInfo;
              break t;
            }
            if (e.tag === 3 || e.tag === 5 || e.tag === 27)
              break;
            e = e.return;
          }
          e = null;
        }
        e != null && (a = e);
      }
      e = this._fragmentFiber;
      var n = l = a.compareDocumentPosition(t);
      return a === t ? n = Node.DOCUMENT_POSITION_CONTAINS : l & Node.DOCUMENT_POSITION_CONTAINED_BY && (a = Mv(e)[1], a === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = Vt(a).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    e = Vt(a[0]), n = Vt(a[a.length - 1]);
    var u = Qh(this._fragmentFiber) ? e.parentElement : l;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    l = u.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = e.compareDocumentPosition(t), o = n.compareDocumentPosition(t), c = i & Node.DOCUMENT_POSITION_CONTAINED_BY || o & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return o = l && u && i & Node.DOCUMENT_POSITION_FOLLOWING && o & Node.DOCUMENT_POSITION_PRECEDING, e = l && e === t || u && n === t || c || o ? Node.DOCUMENT_POSITION_CONTAINED_BY : !l && e === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, e & Node.DOCUMENT_POSITION_DISCONNECTED || e & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || Nw(
      e,
      this._fragmentFiber,
      a[0],
      a[a.length - 1],
      t
    ) ? e : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function Nw(t, e, a, l, n) {
    var u = wn(n);
    if (t & Node.DOCUMENT_POSITION_CONTAINED_BY) {
      if (a = !!u)
        t: {
          for (; u !== null; ) {
            if (u.tag === 7 && (u === e || u.alternate === e)) {
              a = !0;
              break t;
            }
            u = u.return;
          }
          a = !1;
        }
      return a;
    }
    if (t & Node.DOCUMENT_POSITION_CONTAINS) {
      if (u === null)
        return u = n.ownerDocument, n === u || n === u.documentElement || n === u.body;
      t: {
        for (u = e, e = xn(e); u !== null; ) {
          if (!(u.tag !== 5 && u.tag !== 3 && u.tag !== 27 || u !== e && u.alternate !== e)) {
            u = !0;
            break t;
          }
          u = u.return;
        }
        u = !1;
      }
      return u;
    }
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((e = !!u) && !(e = u === a) && (e = Xf(
      a,
      u,
      Xh
    ), e === null ? e = !1 : (Ue(
      e,
      !0,
      Wb,
      u,
      a
    ), u = uu, uu = null, e = u !== null)), e) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((e = !!u) && !(e = u === l) && (e = Xf(
      l,
      u,
      Xh
    ), e === null ? e = !1 : (Ue(
      e,
      !0,
      Fb,
      u,
      l
    ), u = uu, Qf = uu = null, e = u !== null)), e) : !1;
  }
  function rv(t, e) {
    var a = t.ownerDocument.createRange();
    a.selectNodeContents(t), t = a.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      e ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  Je.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(S(566));
    var e = [];
    Ue(
      this._fragmentFiber.child,
      !1,
      Zd,
      e,
      void 0,
      void 0
    );
    var a = t !== !1;
    if (e.length === 0) {
      var l = Mv(
        this._fragmentFiber
      );
      if (l = a ? l[1] || l[0] || xn(this._fragmentFiber) : l[0] || l[1], l === null) return;
      if (l.tag === 6) {
        t = Vt(l), rv(t, a);
        return;
      }
      if (l = Vt(l), l.nodeType !== 9) {
        if (l.nodeType === 11) {
          a = "host" in l ? l.host : null, a !== null && a.scrollIntoView(t);
          return;
        }
        l.scrollIntoView(t);
      }
    }
    for (l = a ? e.length - 1 : 0; l !== (a ? -1 : e.length); ) {
      var n = e[l];
      n.tag === 6 ? (n = Vt(n), rv(n, a)) : Vt(n).scrollIntoView(t), l += a ? -1 : 1;
    }
  };
  function Sw(t, e) {
    return t = Vt(t), f0(t, e), !1;
  }
  function f0(t, e) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(e);
  }
  function r0(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.addEventListener(
          n.type,
          n.attachedListener,
          Uu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      for (var i = 0, o = 0; o < Na.length; o++) {
        var c = Na[o];
        (c.fragmentInstance !== e || c.observer !== u || c.instance !== t) && (Na[i++] = c);
      }
      Na.length = i, u.observe(t);
    }), f0(t, e));
  }
  function ww(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.removeEventListener(
          n.type,
          n.attachedListener,
          Uu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      typeof u.rootMargin == "string" ? yw(
        e,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(e));
  }
  function Kr(t) {
    var e = t.firstChild;
    for (e && e.nodeType === 10 && (e = e.nextSibling); e; ) {
      var a = e;
      switch (e = e.nextSibling, a.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          Kr(a), ts(a);
          continue;
        case "SCRIPT":
        case "STYLE":
          continue;
        case "LINK":
          if (a.rel.toLowerCase() === "stylesheet") continue;
      }
      t.removeChild(a);
    }
  }
  function Tw(t, e, a, l) {
    for (; t.nodeType === 1; ) {
      var n = a;
      if (t.nodeName.toLowerCase() !== e.toLowerCase()) {
        if (!l && (t.nodeName !== "INPUT" || t.type !== "hidden"))
          break;
      } else if (l) {
        if (!t[ao])
          switch (e) {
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
      } else if (e === "input" && t.type === "hidden") {
        var u = n.name == null ? null : "" + n.name;
        if (n.type === "hidden" && t.getAttribute("name") === u)
          return t;
      } else return t;
      if (t = oa(t.nextSibling), t === null) break;
    }
    return null;
  }
  function Ew(t, e, a) {
    if (e === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !a || (t = oa(t.nextSibling), t === null)) return null;
    return t;
  }
  function d0(t, e) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = oa(t.nextSibling), t === null)) return null;
    return t;
  }
  function Jr(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function $d(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function zw(t, e) {
    var a = t.ownerDocument;
    if (t.data === "$~") t._reactRetry = e;
    else if (t.data !== "$?" || a.readyState !== "loading")
      e();
    else {
      var l = function() {
        e(), a.removeEventListener("DOMContentLoaded", l);
      };
      a.addEventListener("DOMContentLoaded", l), t._reactRetry = l;
    }
  }
  function oa(t) {
    for (; t != null; t = t.nextSibling) {
      var e = t.nodeType;
      if (e === 1 || e === 3) break;
      if (e === 8) {
        if (e = t.data, e === "$" || e === "$!" || e === "$?" || e === "$~" || e === "&" || e === "F!" || e === "F")
          break;
        if (e === "/$" || e === "/&") return null;
      }
    }
    return t;
  }
  var Wr = null;
  function dv(t) {
    t = t.nextSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var a = t.data;
        if (a === "/$" || a === "/&") {
          if (e === 0)
            return oa(t.nextSibling);
          e--;
        } else
          a !== "$" && a !== "$!" && a !== "$?" && a !== "$~" && a !== "&" || e++;
      }
      t = t.nextSibling;
    }
    return null;
  }
  function mv(t) {
    t = t.previousSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var a = t.data;
        if (a === "$" || a === "$!" || a === "$?" || a === "$~" || a === "&") {
          if (e === 0) return t;
          e--;
        } else a !== "/$" && a !== "/&" || e++;
      }
      t = t.previousSibling;
    }
    return null;
  }
  function kw(t, e) {
    function a() {
      l = !0;
    }
    if (t.ownerDocument.activeElement === t) return !0;
    var l = !1;
    try {
      t.ownerDocument.addEventListener("focus", a, !0), (t.focus || HTMLElement.prototype.focus).call(t, e);
    } finally {
      t.ownerDocument.removeEventListener("focus", a, !0);
    }
    return l;
  }
  function Ow(t) {
    ov(function() {
      ov(function(e) {
        return t(e);
      });
    });
  }
  function m0(t, e, a) {
    switch (e = $i(a), t) {
      case "html":
        if (t = e.documentElement, !t) throw Error(S(452));
        return t;
      case "head":
        if (t = e.head, !t) throw Error(S(453));
        return t;
      case "body":
        if (t = e.body, !t) throw Error(S(454));
        return t;
      default:
        throw Error(S(451));
    }
  }
  function h0(t, e, a) {
    for (var l in a) {
      var n = a[l];
      a.hasOwnProperty(l) && n != null && ht(t, e, l, null, aw, n);
    }
    a.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === qa && (t.onclick = null), ts(t);
  }
  function Gf(t) {
    for (var e = t.attributes; e.length; )
      t.removeAttributeNode(e[0]);
    ts(t);
  }
  var ca = /* @__PURE__ */ new Map(), hv = /* @__PURE__ */ new Set();
  function Ki(t) {
    if (typeof t.getRootNode == "function") {
      var e = t.getRootNode();
      if (e.nodeType === 9 || e.nodeType === 11) return e;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var hl = st.d;
  st.d = {
    f: Cw,
    r: _w,
    D: Aw,
    C: Mw,
    L: Dw,
    m: Bw,
    X: Uw,
    S: Rw,
    M: Hw
  };
  function Cw() {
    var t = hl.f(), e = hs();
    return t || e;
  }
  function _w(t) {
    var e = Yu(t);
    e !== null && e.tag === 5 && e.type === "form" ? Ig(e) : hl.r(t);
  }
  var Vu = typeof document > "u" ? null : document;
  function p0(t, e, a) {
    var l = Vu;
    if (l && typeof e == "string" && e) {
      var n = na(e);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof a == "string" && (n += '[crossorigin="' + a + '"]'), hv.has(n) || (hv.add(n), t = { rel: t, crossOrigin: a, href: e }, l.querySelector(n) === null && (e = l.createElement("link"), oe(e, "link", t), Ft(e), l.head.appendChild(e)));
    }
  }
  function Aw(t) {
    hl.D(t), p0("dns-prefetch", t, null);
  }
  function Mw(t, e) {
    hl.C(t, e), p0("preconnect", t, e);
  }
  function Dw(t, e, a) {
    hl.L(t, e, a);
    var l = Vu;
    if (l && t && e) {
      var n = 'link[rel="preload"][as="' + na(e) + '"]';
      e === "image" && a && a.imageSrcSet ? (n += '[imagesrcset="' + na(
        a.imageSrcSet
      ) + '"]', typeof a.imageSizes == "string" && (n += '[imagesizes="' + na(
        a.imageSizes
      ) + '"]')) : n += '[href="' + na(t) + '"]';
      var u = n;
      switch (e) {
        case "style":
          u = Hu(t);
          break;
        case "script":
          u = Zu(t);
      }
      if (!(ca.has(u) || (t = yt(
        {
          rel: "preload",
          href: e === "image" && a && a.imageSrcSet ? void 0 : t,
          as: e
        },
        a
      ), ca.set(u, t), l.querySelector(n) !== null || e === "style" && l.querySelector(co(u)) || e === "script" && l.querySelector(so(u))))) {
        var i = l.createElement("link");
        oe(i, "link", t), e === "style" && (i[Cc] = !0, i.onload = i.onerror = function() {
          Xv(i);
        }), Ft(i), l.head.appendChild(i);
      }
    }
  }
  function Bw(t, e) {
    hl.m(t, e);
    var a = Vu;
    if (a && t) {
      var l = e && typeof e.as == "string" ? e.as : "script", n = 'link[rel="modulepreload"][as="' + na(l) + '"][href="' + na(t) + '"]', u = n;
      switch (l) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = Zu(t);
      }
      if (!ca.has(u) && (t = yt({ rel: "modulepreload", href: t }, e), ca.set(u, t), a.querySelector(n) === null)) {
        switch (l) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (a.querySelector(so(u)))
              return;
        }
        l = a.createElement("link"), oe(l, "link", t), Ft(l), a.head.appendChild(l);
      }
    }
  }
  function Rw(t, e, a) {
    hl.S(t, e, a);
    var l = Vu;
    if (l && t) {
      var n = gu(l).hoistableStyles, u = Hu(t);
      e = e || "default";
      var i = n.get(u);
      if (!i) {
        var o = { loading: 0, preload: null };
        if (i = l.querySelector(
          co(u)
        ))
          o.loading = 5;
        else {
          t = yt(
            { rel: "stylesheet", href: t, "data-precedence": e },
            a
          ), (a = ca.get(u)) && Kd(t, a);
          var c = i = l.createElement("link");
          Ft(c), oe(c, "link", t), c._p = new Promise(function(s, f) {
            c.onload = s, c.onerror = f;
          }), c.addEventListener("load", function() {
            o.loading |= 1;
          }), c.addEventListener("error", function() {
            o.loading |= 2;
          }), o.loading |= 4, bc(i, e, l);
        }
        i = {
          type: "stylesheet",
          instance: i,
          count: 1,
          state: o
        }, n.set(u, i);
      }
    }
  }
  function Uw(t, e) {
    hl.X(t, e);
    var a = Vu;
    if (a && t) {
      var l = gu(a).hoistableScripts, n = Zu(t), u = l.get(n);
      u || (u = a.querySelector(so(n)), u || (t = yt({ src: t, async: !0 }, e), (e = ca.get(n)) && Jd(t, e), u = a.createElement("script"), Ft(u), oe(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function Hw(t, e) {
    hl.M(t, e);
    var a = Vu;
    if (a && t) {
      var l = gu(a).hoistableScripts, n = Zu(t), u = l.get(n);
      u || (u = a.querySelector(so(n)), u || (t = yt({ src: t, async: !0, type: "module" }, e), (e = ca.get(n)) && Jd(t, e), u = a.createElement("script"), Ft(u), oe(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function pv(t, e, a, l) {
    var n = (n = Yl.current) ? Ki(n) : null;
    if (!n) throw Error(S(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof a.precedence == "string" && typeof a.href == "string" ? (a = Hu(a.href), e = gu(
          n
        ).hoistableStyles, l = e.get(a), l || (l = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, e.set(a, l)), l) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (a.rel === "stylesheet" && typeof a.href == "string" && typeof a.precedence == "string") {
          t = Hu(a.href);
          var u = gu(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            co(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = ca.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: a.href,
            crossOrigin: a.crossOrigin,
            integrity: a.integrity,
            media: a.media,
            hrefLang: a.hrefLang,
            referrerPolicy: a.referrerPolicy
          }, ca.set(t, u)), xw(
            n,
            t,
            u,
            i.state
          ))), e && l === null)
            throw Error(S(528, ""));
          return i;
        }
        if (e && l !== null)
          throw Error(S(529, ""));
        return null;
      case "script":
        return e = a.async, a = a.src, typeof a == "string" && e && typeof e != "function" && typeof e != "symbol" ? (a = Zu(a), e = gu(
          n
        ).hoistableScripts, l = e.get(a), l || (l = {
          type: "script",
          instance: null,
          count: 0,
          state: null
        }, e.set(a, l)), l) : { type: "void", instance: null, count: 0, state: null };
      default:
        throw Error(S(444, t));
    }
  }
  function Hu(t) {
    return 'href="' + na(t) + '"';
  }
  function co(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function v0(t) {
    return yt({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function xw(t, e, a, l) {
    if (e = t.querySelector(
      'link[rel="preload"][as="style"][' + e + "]"
    )) {
      if (e[Cc] !== !0) {
        l.loading = 1;
        return;
      }
    } else
      e = t.createElement("link"), e[Cc] = !0, e.onload = e.onerror = Xv.bind(null, e), oe(e, "link", a), Ft(e), t.head.appendChild(e);
    l.preload = e, e.addEventListener("load", function() {
      return l.loading |= 1;
    }), e.addEventListener("error", function() {
      return l.loading |= 2;
    });
  }
  function Zu(t) {
    return '[src="' + na(t) + '"]';
  }
  function so(t) {
    return "script[async]" + t;
  }
  function vv(t, e, a) {
    if (e.count++, e.instance === null)
      switch (e.type) {
        case "style":
          var l = t.querySelector(
            'style[data-href~="' + na(a.href) + '"]'
          );
          if (l)
            return e.instance = l, Ft(l), l;
          var n = yt({}, a, {
            "data-href": a.href,
            "data-precedence": a.precedence,
            href: null,
            precedence: null
          });
          return l = (t.ownerDocument || t).createElement(
            "style"
          ), Ft(l), oe(l, "style", n), bc(l, a.precedence, t), e.instance = l;
        case "stylesheet":
          n = Hu(a.href);
          var u = t.querySelector(
            co(n)
          );
          if (u)
            return e.state.loading |= 4, e.instance = u, Ft(u), u;
          l = v0(a), (n = ca.get(n)) && Kd(l, n), u = (t.ownerDocument || t).createElement("link"), Ft(u);
          var i = u;
          return i._p = new Promise(function(o, c) {
            i.onload = o, i.onerror = c;
          }), oe(u, "link", l), e.state.loading |= 4, bc(u, a.precedence, t), e.instance = u;
        case "script":
          return u = Zu(a.src), (n = t.querySelector(
            so(u)
          )) ? (e.instance = n, Ft(n), n) : (l = a, (n = ca.get(u)) && (l = yt({}, a), Jd(l, n)), t = t.ownerDocument || t, n = t.createElement("script"), Ft(n), oe(n, "link", l), t.head.appendChild(n), e.instance = n);
        case "void":
          return null;
        default:
          throw Error(S(443, e.type));
      }
    else
      e.type === "stylesheet" && (e.state.loading & 4) === 0 && (l = e.instance, e.state.loading |= 4, bc(l, a.precedence, t));
    return e.instance;
  }
  function bc(t, e, a) {
    for (var l = a.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = l.length ? l[l.length - 1] : null, u = n, i = 0; i < l.length; i++) {
      var o = l[i];
      if (o.dataset.precedence === e) u = o;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (e = a.nodeType === 9 ? a.head : a, e.insertBefore(t, e.firstChild));
  }
  function Kd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.title == null && (t.title = e.title);
  }
  function Jd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.integrity == null && (t.integrity = e.integrity);
  }
  var Nc = null;
  function gv(t, e, a) {
    if (Nc === null) {
      var l = /* @__PURE__ */ new Map(), n = Nc = /* @__PURE__ */ new Map();
      n.set(a, l);
    } else
      n = Nc, l = n.get(a), l || (l = /* @__PURE__ */ new Map(), n.set(a, l));
    if (l.has(t)) return l;
    for (l.set(t, null), a = a.getElementsByTagName(t), n = 0; n < a.length; n++) {
      var u = a[n];
      if (!(u[ao] || u[le] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(e) || "";
        i = t + i;
        var o = l.get(i);
        o ? o.push(u) : l.set(i, [u]);
      }
    }
    return l;
  }
  function Fr(t, e, a) {
    t = t.ownerDocument || t, t.head.insertBefore(
      a,
      e === "title" ? t.querySelector("head > title") : null
    );
  }
  function qw(t, e, a) {
    if (a === 1 || e.itemProp != null) return !1;
    switch (t) {
      case "meta":
      case "title":
        return !0;
      case "style":
        if (typeof e.precedence != "string" || typeof e.href != "string" || e.href === "")
          break;
        return !0;
      case "link":
        if (typeof e.rel != "string" || typeof e.href != "string" || e.href === "" || e.onLoad || e.onError)
          break;
        return e.rel === "stylesheet" ? (t = e.disabled, typeof e.precedence == "string" && t == null) : !0;
      case "script":
        if (e.async && typeof e.async != "function" && typeof e.async != "symbol" && !e.onLoad && !e.onError && e.src && typeof e.src == "string")
          return !0;
    }
    return !1;
  }
  function yv(t, e) {
    return t === "img" && e.src != null && e.src !== "" && e.onLoad == null && e.loading !== "lazy";
  }
  function g0(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function y0(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function bv(t, e) {
    typeof e.decode == "function" && (t.imgCount++, e.complete || (t.imgBytes += y0(e), t.suspenseyImages.push(e)), t = Yw.bind(t), e.decode().then(t, t));
  }
  function Lw(t, e, a, l) {
    if (a.type === "stylesheet" && (typeof l.media != "string" || matchMedia(l.media).matches !== !1) && (a.state.loading & 4) === 0) {
      if (a.instance === null) {
        var n = Hu(l.href), u = e.querySelector(
          co(n)
        );
        if (u) {
          e = u._p, e !== null && typeof e == "object" && typeof e.then == "function" && (t.count++, t = Ji.bind(t), e.then(t, t)), a.state.loading |= 4, a.instance = u, Ft(u);
          return;
        }
        u = e.ownerDocument || e, l = v0(l), (n = ca.get(n)) && Kd(l, n), u = u.createElement("link"), Ft(u);
        var i = u;
        i._p = new Promise(function(o, c) {
          i.onload = o, i.onerror = c;
        }), oe(u, "link", l), a.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(a, e), (e = a.state.preload) && (a.state.loading & 3) === 0 && (t.count++, a = Ji.bind(t), e.addEventListener("load", a), e.addEventListener("error", a));
    }
  }
  var Sc = 0;
  function jw(t, e) {
    return t.stylesheets && t.count === 0 && wc(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(a) {
      var l = setTimeout(function() {
        if (t.stylesheets && wc(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + e);
      0 < t.imgBytes && Sc === 0 && (Sc = 62500 * nw());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && wc(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > Sc ? 50 : 800) + e
      );
      return t.unsuspend = a, function() {
        t.unsuspend = null, clearTimeout(l), clearTimeout(n);
      };
    } : null;
  }
  function b0(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) wc(t, t.stylesheets);
      else if (t.unsuspend) {
        var e = t.unsuspend;
        t.unsuspend = null, e();
      }
    }
  }
  function Ji() {
    this.count--, b0(this);
  }
  function Yw() {
    this.imgCount--, b0(this);
  }
  var Fc = null;
  function wc(t, e) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, Fc = /* @__PURE__ */ new Map(), e.forEach(Gw, t), Fc = null, Ji.call(t));
  }
  function Gw(t, e) {
    if (!(e.state.loading & 4)) {
      var a = Fc.get(t);
      if (a) var l = a.get(null);
      else {
        a = /* @__PURE__ */ new Map(), Fc.set(t, a);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (a.set(i.dataset.precedence, i), l = i);
        }
        l && a.set(null, l);
      }
      n = e.instance, i = n.getAttribute("data-precedence"), u = a.get(i) || l, u === l && a.set(null, n), a.set(i, n), this.count++, l = Ji.bind(this), n.addEventListener("load", l), n.addEventListener("error", l), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), e.state.loading |= 4;
    }
  }
  var xu = {
    $$typeof: xa,
    Provider: null,
    Consumer: null,
    _currentValue: En,
    _currentValue2: En,
    _threadCount: 0
  };
  function Qw(t, e, a, l, n, u, i, o, c) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = vf(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = vf(0), this.hiddenUpdates = vf(null), this.identifierPrefix = l, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = c, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function N0(t, e, a, l, n, u, i, o, c, s, f, m) {
    return t = new Qw(
      t,
      e,
      a,
      i,
      c,
      s,
      f,
      m,
      o
    ), e = 1, u === !0 && (e |= 24), u = Be(3, null, null, e), t.current = u, u.stateNode = t, e = pd(), e.refCount++, t.pooledCache = e, e.refCount++, u.memoizedState = {
      element: l,
      isDehydrated: a,
      cache: e
    }, yd(u), t;
  }
  function S0(t) {
    return t ? (t = mu, t) : mu;
  }
  function w0(t, e, a, l, n, u) {
    n = S0(n), l.context === null ? l.context = n : l.pendingContext = n, l = Ql(e), l.payload = { element: a }, u = u === void 0 ? null : u, u !== null && (l.callback = u), a = Xl(t, l, e), a !== null && (Re(a, t, e), Oi(a, t, e));
  }
  function Nv(t, e) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var a = t.retryLane;
      t.retryLane = a !== 0 && a < e ? a : e;
    }
  }
  function Wd(t, e) {
    Nv(t, e), (t = t.alternate) && Nv(t, e);
  }
  function T0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = jn(t, 67108864);
      e !== null && Re(e, t, 67108864), Wd(t, 67108864);
    }
  }
  function Sv(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = $e();
      e = ld(e);
      var a = jn(t, e);
      a !== null && Re(a, t, e), Wd(t, e);
    }
  }
  var qu = !0;
  function Xw(t, e, a, l) {
    var n = Q.T;
    Q.T = null;
    var u = st.p;
    try {
      st.p = 2, Fd(t, e, a, l);
    } finally {
      st.p = u, Q.T = n;
    }
  }
  function Vw(t, e, a, l) {
    var n = Q.T;
    Q.T = null;
    var u = st.p;
    try {
      st.p = 8, Fd(t, e, a, l);
    } finally {
      st.p = u, Q.T = n;
    }
  }
  function Fd(t, e, a, l) {
    if (qu) {
      var n = Ir(l);
      if (n === null)
        Lf(
          t,
          e,
          l,
          Ic,
          a
        ), wv(t, l);
      else if ($w(
        n,
        t,
        e,
        a,
        l
      ))
        l.stopPropagation();
      else if (wv(t, l), e & 4 && -1 < Zw.indexOf(t)) {
        for (; n !== null; ) {
          var u = Yu(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = bn(u.pendingLanes);
                  if (i !== 0) {
                    var o = u;
                    for (o.pendingLanes |= 2, o.entangledLanes |= 2; i; ) {
                      var c = 1 << 31 - Ze(i);
                      o.entanglements[1] |= c, i &= ~c;
                    }
                    Va(u), (ct & 6) === 0 && (Zc = Xe() + 500, oo(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                o = jn(u, 2), o !== null && Re(o, u, 2), hs(), Wd(u, 2);
            }
          if (u = Ir(l), u === null && Lf(
            t,
            e,
            l,
            Ic,
            a
          ), u === n) break;
          n = u;
        }
        n !== null && l.stopPropagation();
      } else
        Lf(
          t,
          e,
          l,
          null,
          a
        );
    }
  }
  function Ir(t) {
    return t = id(t), Id(t);
  }
  var Ic = null;
  function Id(t) {
    if (Ic = null, t = wn(t), t !== null) {
      var e = Ii(t);
      if (e === null) t = null;
      else {
        var a = e.tag;
        if (a === 13) {
          if (t = Cv(e), t !== null) return t;
          t = null;
        } else if (a === 31) {
          if (t = _v(e), t !== null) return t;
          t = null;
        } else if (a === 3) {
          if (e.stateNode.current.memoizedState.isDehydrated)
            return e.tag === 3 ? e.stateNode.containerInfo : null;
          t = null;
        } else e !== t && (t = null);
      }
    }
    return Ic = t, null;
  }
  function E0(t) {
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
        switch (iN()) {
          case Uv:
            return 2;
          case Hv:
            return 8;
          case Oc:
          case oN:
            return 32;
          case xv:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var Pr = !1, Kl = null, Jl = null, Wl = null, Wi = /* @__PURE__ */ new Map(), Fi = /* @__PURE__ */ new Map(), Rl = [], Zw = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function wv(t, e) {
    switch (t) {
      case "focusin":
      case "focusout":
        Kl = null;
        break;
      case "dragenter":
      case "dragleave":
        Jl = null;
        break;
      case "mouseover":
      case "mouseout":
        Wl = null;
        break;
      case "pointerover":
      case "pointerout":
        Wi.delete(e.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        Fi.delete(e.pointerId);
    }
  }
  function vi(t, e, a, l, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: e,
      domEventName: a,
      eventSystemFlags: l,
      nativeEvent: u,
      targetContainers: [n]
    }, e !== null && (e = Yu(e), e !== null && T0(e)), t) : (t.eventSystemFlags |= l, e = t.targetContainers, n !== null && e.indexOf(n) === -1 && e.push(n), t);
  }
  function $w(t, e, a, l, n) {
    switch (e) {
      case "focusin":
        return Kl = vi(
          Kl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "dragenter":
        return Jl = vi(
          Jl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "mouseover":
        return Wl = vi(
          Wl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return Wi.set(
          u,
          vi(
            Wi.get(u) || null,
            t,
            e,
            a,
            l,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, Fi.set(
          u,
          vi(
            Fi.get(u) || null,
            t,
            e,
            a,
            l,
            n
          )
        ), !0;
    }
    return !1;
  }
  function z0(t) {
    var e = wn(t.target);
    if (e !== null) {
      var a = Ii(e);
      if (a !== null) {
        if (e = a.tag, e === 13) {
          if (e = Cv(a), e !== null) {
            t.blockedOn = e, Kh(t.priority, function() {
              Sv(a);
            });
            return;
          }
        } else if (e === 31) {
          if (e = _v(a), e !== null) {
            t.blockedOn = e, Kh(t.priority, function() {
              Sv(a);
            });
            return;
          }
        } else if (e === 3 && a.stateNode.current.memoizedState.isDehydrated) {
          t.blockedOn = a.tag === 3 ? a.stateNode.containerInfo : null;
          return;
        }
      }
    }
    t.blockedOn = null;
  }
  function Tc(t) {
    if (t.blockedOn !== null) return !1;
    for (var e = t.targetContainers; 0 < e.length; ) {
      var a = Ir(t.nativeEvent);
      if (a === null) {
        a = t.nativeEvent;
        var l = new a.constructor(
          a.type,
          a
        );
        ar = l, a.target.dispatchEvent(l), ar = null;
      } else
        return e = Yu(a), e !== null && T0(e), t.blockedOn = a, !1;
      e.shift();
    }
    return !0;
  }
  function Tv(t, e, a) {
    Tc(t) && a.delete(e);
  }
  function Kw() {
    Pr = !1, Kl !== null && Tc(Kl) && (Kl = null), Jl !== null && Tc(Jl) && (Jl = null), Wl !== null && Tc(Wl) && (Wl = null), Wi.forEach(Tv), Fi.forEach(Tv);
  }
  function lc(t, e) {
    t.blockedOn === e && (t.blockedOn = null, Pr || (Pr = !0, Zt.unstable_scheduleCallback(
      Zt.unstable_NormalPriority,
      Kw
    )));
  }
  var nc = null;
  function Ev(t) {
    nc !== t && (nc = t, Zt.unstable_scheduleCallback(
      Zt.unstable_NormalPriority,
      function() {
        nc === t && (nc = null);
        for (var e = 0; e < t.length; e += 3) {
          var a = t[e], l = t[e + 1], n = t[e + 2];
          if (typeof l != "function") {
            if (Id(l || a) === null)
              continue;
            break;
          }
          var u = Yu(a);
          u !== null && (t.splice(e, 3), e -= 3, yr(
            u,
            {
              pending: !0,
              data: n,
              method: a.method,
              action: l
            },
            l,
            n
          ));
        }
      }
    ));
  }
  function Lu(t) {
    function e(c) {
      return lc(c, t);
    }
    Kl !== null && lc(Kl, t), Jl !== null && lc(Jl, t), Wl !== null && lc(Wl, t), Wi.forEach(e), Fi.forEach(e);
    for (var a = 0; a < Rl.length; a++) {
      var l = Rl[a];
      l.blockedOn === t && (l.blockedOn = null);
    }
    for (; 0 < Rl.length && (a = Rl[0], a.blockedOn === null); )
      z0(a), a.blockedOn === null && Rl.shift();
    if (a = (t.ownerDocument || t).$$reactFormReplay, a != null)
      for (l = 0; l < a.length; l += 3) {
        var n = a[l], u = a[l + 1], i = n[He] || null;
        if (typeof u == "function")
          i || Ev(a);
        else if (i) {
          var o = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[He] || null)
              o = i.formAction;
            else if (Id(n) !== null) continue;
          } else o = i.action;
          typeof o == "function" ? a[l + 1] = o : (a.splice(l, 3), l -= 3), Ev(a);
        }
      }
  }
  function k0() {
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
    function e() {
      n !== null && (n(), n = null), l || setTimeout(a, 20);
    }
    function a() {
      if (!l && !navigation.transition) {
        var u = navigation.currentEntry;
        u && u.url != null && navigation.navigate(u.url, {
          state: u.getState(),
          info: "react-transition",
          history: "replace"
        });
      }
    }
    if (typeof navigation == "object") {
      var l = !1, n = null;
      return navigation.addEventListener("navigate", t), navigation.addEventListener("navigatesuccess", e), navigation.addEventListener("navigateerror", e), setTimeout(a, 100), function() {
        l = !0, navigation.removeEventListener("navigate", t), navigation.removeEventListener("navigatesuccess", e), navigation.removeEventListener("navigateerror", e), n !== null && (n(), n = null);
      };
    }
  }
  function Pd(t) {
    this._internalRoot = t;
  }
  gs.prototype.render = Pd.prototype.render = function(t) {
    var e = this._internalRoot;
    if (e === null) throw Error(S(409));
    var a = e.current, l = $e();
    w0(a, l, t, e, null, null);
  };
  gs.prototype.unmount = Pd.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var e = t.containerInfo;
      w0(t.current, 2, null, t, null, null), hs(), e[ju] = null;
    }
  };
  function gs(t) {
    this._internalRoot = t;
  }
  gs.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var e = Qv();
      t = { blockedOn: null, target: t, priority: e };
      for (var a = 0; a < Rl.length && e !== 0 && e < Rl[a].priority; a++) ;
      Rl.splice(a, 0, t), a === 0 && z0(t);
    }
  };
  var zv = kv.version;
  if (zv !== "19.3.1")
    throw Error(
      S(
        527,
        zv,
        "19.3.1"
      )
    );
  st.findDOMNode = function(t) {
    var e = t._reactInternals;
    if (e === void 0)
      throw typeof t.render == "function" ? Error(S(188)) : (t = Object.keys(t).join(","), Error(S(268, t)));
    return t = Jb(e), t = t !== null ? Av(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var Jw = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: Q,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (gi = __REACT_DEVTOOLS_GLOBAL_HOOK__, !gi.isDisabled && gi.supportsFiber))
    try {
      Pi = gi.inject(
        Jw
      ), Ve = gi;
    } catch {
    }
  var gi;
  ys.createRoot = function(t, e) {
    if (!Ov(t)) throw Error(S(299));
    var a = !1, l = "", n = iy, u = oy, i = cy;
    return e != null && (e.unstable_strictMode === !0 && (a = !0), e.identifierPrefix !== void 0 && (l = e.identifierPrefix), e.onUncaughtError !== void 0 && (n = e.onUncaughtError), e.onCaughtError !== void 0 && (u = e.onCaughtError), e.onRecoverableError !== void 0 && (i = e.onRecoverableError)), e = N0(
      t,
      1,
      !1,
      null,
      null,
      a,
      l,
      null,
      n,
      u,
      i,
      k0
    ), t[ju] = e.current, Xd(t), new Pd(e);
  };
  ys.hydrateRoot = function(t, e, a) {
    if (!Ov(t)) throw Error(S(299));
    var l = !1, n = "", u = iy, i = oy, o = cy, c = null;
    return a != null && (a.unstable_strictMode === !0 && (l = !0), a.identifierPrefix !== void 0 && (n = a.identifierPrefix), a.onUncaughtError !== void 0 && (u = a.onUncaughtError), a.onCaughtError !== void 0 && (i = a.onCaughtError), a.onRecoverableError !== void 0 && (o = a.onRecoverableError), a.formState !== void 0 && (c = a.formState)), e = N0(
      t,
      1,
      !0,
      e,
      a ?? null,
      l,
      n,
      c,
      u,
      i,
      o,
      k0
    ), e.context = S0(null), a = e.current, l = $e(), l = ld(l), n = Ql(l), n.callback = null, Xl(a, n, l), a = l, e.current.lanes = a, eo(e, a), Va(e), t[ju] = e.current, Xd(t), new gs(e);
  };
  ys.version = "19.3.1";
});

// node_modules/react-dom/client.js
var A0 = Aa((c3, _0) => {
  "use strict";
  function C0() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(C0);
      } catch (t) {
        console.error(t);
      }
  }
  C0(), _0.exports = O0();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var D0 = Aa((bs) => {
  "use strict";
  var Ww = /* @__PURE__ */ Symbol.for("react.transitional.element"), Fw = /* @__PURE__ */ Symbol.for("react.fragment");
  function M0(t, e, a) {
    var l = null;
    if (a !== void 0 && (l = "" + a), e.key !== void 0 && (l = "" + e.key), "key" in e) {
      a = {};
      for (var n in e)
        n !== "key" && (a[n] = e[n]);
    } else a = e;
    return e = a.ref, {
      $$typeof: Ww,
      type: t,
      key: l,
      ref: e !== void 0 ? e : null,
      props: a
    };
  }
  bs.Fragment = Fw;
  bs.jsx = M0;
  bs.jsxs = M0;
});

// node_modules/react/jsx-runtime.js
var U = Aa((r3, B0) => {
  "use strict";
  B0.exports = D0();
});

// screens/index.jsx
var Mo = O(Ro(), 1), Js = O(A0(), 1);

// screens/card.jsx
var Os = O(jt(), 1);
import { drawWith as oT } from "../../kit.js";

// design/react/kit/build.jsx
var Ts = O(jt(), 1);

// design/react/kit/pane.jsx
var um = O(jt(), 1);

// design/react/kit/names.js
var ft = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var Za = O(U(), 1);
function sa({ small: t, children: e }) {
  return /* @__PURE__ */ (0, Za.jsx)("svg", { className: ft("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: e });
}
var R0 = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function fa({ state: t, label: e }) {
  return /* @__PURE__ */ (0, Za.jsx)("svg", { className: ft("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...e ? { role: "img", "aria-label": e } : { "aria-hidden": !0 }, children: R0[t] ? /* @__PURE__ */ (0, Za.jsx)("path", { d: R0[t] }) : /* @__PURE__ */ (0, Za.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var Ta = ({ label: t }) => /* @__PURE__ */ (0, Za.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function pe() {
  return /* @__PURE__ */ (0, Za.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, Za.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var Pt = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, Za.jsx)("span", { className: "dot", role: "img", "aria-label": t }), Ea = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, Za.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var U0 = O(jt(), 1), Ns = (0, U0.createContext)(null);

// design/react/kit/sizes.jsx
var ve = O(jt(), 1), tm = O(Ro(), 1);
var za = O(U(), 1), Ss = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, Iw = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, Pw = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, tT = 1100, pl = (0, ve.createContext)(null), em = /* @__PURE__ */ new Map(), eT = (t) => {
  try {
    return em.get(t) || localStorage.getItem(`design-size:${t}`);
  } catch {
    return em.get(t);
  }
}, H0 = (t, e) => {
  em.set(t, e);
  try {
    localStorage.setItem(`design-size:${t}`, e);
  } catch {
  }
};
function am(t, e, a) {
  let [l, n] = (0, ve.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [u, i] = (0, ve.useState)(null), [, o] = (0, ve.useState)(0), c = (0, ve.useRef)(0), s = (0, ve.useRef)(null), f = () => {
    let M = e.current, P = M?.closest(".app");
    if (!P) return;
    let te = M.querySelector(".zone"), ee = te?.querySelector(":scope > .below");
    ee?.offsetHeight && (c.current = ee.offsetHeight);
    let Ne = { width: P.clientWidth, zone: te?.clientHeight || 0, below: c.current };
    n((_e) => _e.width === Ne.width && _e.zone === Ne.zone && _e.below === Ne.below ? _e : Ne);
  };
  (0, ve.useLayoutEffect)(f), (0, ve.useLayoutEffect)(() => {
    let M = e.current?.closest(".app");
    if (!M) return;
    let P = 0, te = new ResizeObserver(() => {
      cancelAnimationFrame(P), P = requestAnimationFrame(() => m(f));
    });
    return te.observe(M), () => {
      cancelAnimationFrame(P), te.disconnect();
    };
  }, []), (0, ve.useLayoutEffect)(() => () => {
    s.current && (s.current(), i(null));
  }, [t]);
  function m(M) {
    let P = e.current?.closest(".app");
    P && globalThis.redraw ? globalThis.redraw.around(P, () => (0, tm.flushSync)(M)) : (0, tm.flushSync)(M);
  }
  let d = l.width < 900, p = !!t && !d, b = t === "build", w = b ? ["contracted", "standard", "expanded"] : l.width >= tT ? ["narrow", "half", "full"] : ["narrow", "full"], R = (M) => w.includes(M) ? M : w[0], h = Iw[t] || a, r = p ? u?.size || R(eT(t) || h) : null, v = (M) => {
    if (b) return M === "contracted" ? 45 : M === "standard" ? Math.max(264, Math.round(l.zone / 2)) : l.zone - l.below;
    let P = l.width - (e.current.querySelector(".side")?.offsetWidth || 0);
    return M === "narrow" ? l.width < 1200 ? 300 : 372 : M === "half" ? Math.round(P / 2) : P;
  }, y = (M) => e.current.matches(M) ? e.current : e.current.querySelector(M), C = () => y(b ? ".buildpart" : ".sized"), x = (M) => b ? { height: `${M.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(M).gridTemplateColumns }, k = (M) => {
    let P = C(), te = matchMedia("(prefers-reduced-motion: reduce)").matches, ee = P && !te && x(P);
    if (m(M), !ee) return;
    let Ne = getComputedStyle(P);
    P.animate([ee, x(P)], { duration: parseFloat(Ne.getPropertyValue("--t-regular")) || 0, easing: Ne.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, D = (M) => {
    !w.includes(M) || M === r || k(() => {
      H0(t, M), o((P) => P + 1);
    });
  };
  return {
    active: p,
    phone: d,
    build: b,
    size: r,
    ladder: w,
    drag: u,
    extent: v,
    set: D,
    start: (M) => {
      if (M.button || s.current) return;
      M.preventDefault(), M.currentTarget.focus({ preventScroll: !0 });
      let P = y(b ? ".zone" : ".sized").getBoundingClientRect(), te = { x: M.clientX, y: M.clientY }, ee = null, Ne = (vn) => {
        if (!ee && Math.abs(vn.clientX - te.x) + Math.abs(vn.clientY - te.y) < 3) return;
        let gb = b ? vn.clientY - P.top : P.right - vn.clientX, Ws = Math.round(Math.min(Math.max(gb, v(w[0])), v(w.at(-1)))), yb = w.reduce((sh, fh) => Math.abs(v(fh) - Ws) < Math.abs(v(sh) - Ws) ? fh : sh);
        ee = { px: Ws, size: yb }, m(() => i(ee));
      }, _e = () => {
        removeEventListener("pointermove", Ne), removeEventListener("pointerup", X), removeEventListener("pointercancel", re), removeEventListener("keydown", ch, !0), s.current = null;
      }, X = () => {
        _e(), ee && k(() => {
          H0(t, ee.size), i(null);
        });
      }, re = () => {
        _e(), ee && k(() => i(null));
      }, ch = (vn) => {
        vn.key === "Escape" && (vn.preventDefault(), re());
      };
      addEventListener("pointermove", Ne), addEventListener("pointerup", X), addEventListener("pointercancel", re), addEventListener("keydown", ch, !0), s.current = _e;
    },
    usual: () => D(R(h)),
    step: (M) => D(w[w.indexOf(r) + M]),
    /* Where a build is low, a question takes one line in Standard. */
    short: b && r === "standard" && l.zone > 0 && l.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => D(w.at(-2)),
    talk: () => {
      r === w.at(-1) && (b || r === "full") && D(w.at(-2)), e.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function lm() {
  let { size: t, ladder: e, build: a, step: l } = (0, ve.useContext)(pl), n = e.indexOf(t), u = (c, s) => {
    let f = e[n + c], m = f ? `${c > 0 ? "Expand" : "Contract"} to ${Ss[f]}` : `Already the ${c > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, za.jsx)("button", { type: "button", className: "icon-btn", "data-f": c > 0 ? "bigger" : "smaller", "aria-disabled": !f, "aria-label": m, title: f ? m : void 0, onClick: () => l(c), children: /* @__PURE__ */ (0, za.jsx)(sa, { children: /* @__PURE__ */ (0, za.jsx)("path", { d: Pw[s] }) }) });
  }, i = u(-1, a ? "up" : "right"), o = u(1, a ? "down" : "left");
  return /* @__PURE__ */ (0, za.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    a ? i : o,
    /* @__PURE__ */ (0, za.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: Ss[t] }),
    a ? o : i
  ] });
}
function nm() {
  let { size: t, build: e, start: a, step: l, set: n, ladder: u, usual: i } = (0, ve.useContext)(pl), o = (c) => {
    let s = e ? "ArrowDown" : "ArrowLeft", f = e ? "ArrowUp" : "ArrowRight";
    if (c.key === s) l(1);
    else if (c.key === f) l(-1);
    else if (c.key === "Home") n(u[0]);
    else if (c.key === "End") n(u.at(-1));
    else return;
    c.preventDefault();
  };
  return /* @__PURE__ */ (0, za.jsx)(
    "div",
    {
      className: `grab ${e ? "y" : "x"}`,
      "data-f": "grab",
      role: "separator",
      tabIndex: 0,
      "aria-orientation": e ? "horizontal" : "vertical",
      "aria-label": `Size: ${Ss[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: a,
      onKeyDown: o,
      onDoubleClick: i
    }
  );
}
function ws({ sizes: t }) {
  let { drag: e, ladder: a, extent: l, build: n, size: u } = t;
  return e ? /* @__PURE__ */ (0, za.jsx)("div", { className: "stops", "aria-hidden": "true", children: a.map((i) => {
    let o = l(i), c = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${o}` : "Expanded \xB7 all but the box" : `${Ss[i]} \xB7 ${o}`;
    return /* @__PURE__ */ (0, za.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: o } : { left: `calc(100% - ${o}px)` }, children: /* @__PURE__ */ (0, za.jsx)("span", { children: c }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var se = O(U(), 1);
function ge({ label: t, title: e, aside: a, actions: l, onClose: n, foot: u, children: i, prose: o }) {
  let c = (0, um.useContext)(Ns), s = (0, um.useContext)(pl);
  return /* @__PURE__ */ (0, se.jsxs)("aside", { className: "pane", "aria-label": t || e, children: [
    /* @__PURE__ */ (0, se.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, se.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, se.jsx)("h2", { className: "title", children: e }),
      a && s?.size !== "narrow" && /* @__PURE__ */ (0, se.jsx)("span", { className: "aside", children: a }),
      s && /* @__PURE__ */ (0, se.jsx)("span", { className: "spacer" }),
      l,
      n && (s ? /* @__PURE__ */ (0, se.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, se.jsx)(sa, { children: /* @__PURE__ */ (0, se.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, se.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      s && /* @__PURE__ */ (0, se.jsx)(lm, {})
    ] }),
    c && /* @__PURE__ */ (0, se.jsx)("div", { className: "narrow-only", children: c }),
    /* @__PURE__ */ (0, se.jsx)("div", { className: o ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, se.jsx)("div", { className: "foot", children: u }),
    s && /* @__PURE__ */ (0, se.jsx)(nm, {})
  ] });
}

// design/react/kit/build.jsx
var im = O(U(), 1);

// design/react/kit/composer.jsx
var vl = O(jt(), 1);
var fe = O(U(), 1);
function om({ label: t = "Message", placeholder: e, value: a, onChange: l, onSend: n, disabled: u, to: i, tools: o, about: c, onDropAbout: s, commands: f, onCommand: m, className: d }) {
  let p = (0, vl.useRef)(null), b = (0, vl.useId)(), [w, R] = (0, vl.useState)(0), [h, r] = (0, vl.useState)(!1), [v, y] = (0, vl.useState)(!1), C = (0, vl.useRef)(!1), x = !u && !h && !v && /^\/[^\s/]*$/.test(a) ? a.toLowerCase() : null, k = x === null ? [] : (f || []).filter((X) => X.name.toLowerCase().startsWith(x)), D = Math.min(w, k.length - 1), lt = (X) => {
    R(0), m(X);
  }, M = (X) => {
    R(0), r(!1), l(X.target.value);
  }, P = (X) => {
    k.length && X.preventDefault();
  }, te = (X) => {
    !X.currentTarget.contains(X.relatedTarget) && document.activeElement !== X.target && y(!0);
  }, ee = (X) => {
    if (X.preventDefault(), k.length) {
      lt(k[D]);
      return;
    }
    let re = a.trim();
    re && !u && n(re);
  }, Ne = (X) => {
    if (!X.nativeEvent.isComposing) {
      if (X.key === "Enter") {
        if (X.repeat && C.current) {
          X.preventDefault();
          return;
        }
        C.current = !1;
      }
      if (k.length && !X.shiftKey && !X.altKey && !X.ctrlKey && !X.metaKey) {
        let re = { ArrowDown: 1, ArrowUp: -1 }[X.key];
        if (re) {
          X.preventDefault(), R((D + re + k.length) % k.length);
          return;
        }
        if (X.key === "Escape") {
          X.preventDefault(), X.stopPropagation(), r(!0);
          return;
        }
        if (X.key === "Enter") {
          X.preventDefault(), X.repeat || (C.current = !0, lt(k[D]));
          return;
        }
      }
      X.key !== "Enter" || X.shiftKey || X.currentTarget.closest(".app")?.clientWidth < 900 || (X.preventDefault(), X.repeat || p.current.requestSubmit());
    }
  }, _e = k.length > 0;
  return /* @__PURE__ */ (0, fe.jsxs)(fe.Fragment, { children: [
    _e && /* @__PURE__ */ (0, fe.jsx)("ul", { className: "commands", id: b, role: "listbox", "aria-label": "Commands", onMouseDown: P, children: k.map((X, re) => /* @__PURE__ */ (0, fe.jsxs)("li", { id: `${b}-${re}`, role: "option", "aria-selected": re === D, onClick: () => lt(X), children: [
      /* @__PURE__ */ (0, fe.jsx)("b", { children: X.name }),
      /* @__PURE__ */ (0, fe.jsx)("span", { children: X.hint })
    ] }, X.name)) }),
    /* @__PURE__ */ (0, fe.jsxs)("form", { ref: p, className: ft("composer", d), onSubmit: ee, onFocus: () => y(!1), onBlur: te, children: [
      c && /* @__PURE__ */ (0, fe.jsxs)("div", { className: "about-line", children: [
        /* @__PURE__ */ (0, fe.jsx)("span", { children: c }),
        s && /* @__PURE__ */ (0, fe.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: s, children: "\xD7" })
      ] }),
      /* @__PURE__ */ (0, fe.jsx)(
        "textarea",
        {
          rows: 1,
          "aria-label": t,
          placeholder: e,
          value: a,
          onChange: M,
          onKeyDown: Ne,
          "aria-autocomplete": f ? "list" : void 0,
          "aria-controls": _e ? b : void 0,
          "aria-activedescendant": _e ? `${b}-${D}` : void 0
        }
      ),
      /* @__PURE__ */ (0, fe.jsxs)("div", { className: "to", children: [
        /* @__PURE__ */ (0, fe.jsxs)("span", { children: [
          o,
          i
        ] }),
        /* @__PURE__ */ (0, fe.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, onMouseDown: P, children: "\u2191" })
      ] })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var sm = O(jt(), 1);

// design/react/kit/button.jsx
var cm = O(U(), 1);
function _({ variant: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, cm.jsx)("button", { type: e, className: ft("btn", t, a), ...l });
}
function bt({ muted: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, cm.jsx)("button", { type: e, className: ft("link", t && "muted", a), ...l });
}

// design/react/kit/cover.jsx
var x0 = O(U(), 1);

// design/react/kit/field.jsx
var aT = O(jt(), 1);
var Gn = O(U(), 1);
function fo({ rows: t, onChange: e, className: a, ...l }) {
  return /* @__PURE__ */ (0, Gn.jsx)(
    t ? "textarea" : "input",
    {
      className: ft("field", a),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...l,
      onChange: e && ((u) => e(u.target.value, u))
    }
  );
}
function ra({ radio: t, answer: e, hint: a, onChange: l, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, Gn.jsxs)("label", { className: ft("tick", e && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, Gn.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: l && ((o) => l(o.target.checked, o)) }),
    (u || a) && /* @__PURE__ */ (0, Gn.jsxs)("span", { children: [
      u,
      a && /* @__PURE__ */ (0, Gn.jsx)("small", { children: a })
    ] })
  ] });
}

// design/react/kit/list.jsx
var ut = O(U(), 1);
function ke({ title: t, words: e, acts: a, children: l }) {
  return /* @__PURE__ */ (0, ut.jsxs)("section", { className: "group", children: [
    a || e ? /* @__PURE__ */ (0, ut.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, ut.jsxs)("h2", { children: [
        t,
        e && /* @__PURE__ */ (0, ut.jsx)("span", { children: e })
      ] }),
      a && /* @__PURE__ */ (0, ut.jsx)("div", { className: "acts", children: a })
    ] }) : t && /* @__PURE__ */ (0, ut.jsx)("h2", { children: t }),
    /* @__PURE__ */ (0, ut.jsx)("ul", { children: l })
  ] });
}
function xe({ id: t, name: e, why: a, mark: l, num: n, tone: u, picked: i, onPick: o, pickLabel: c, grip: s, current: f, onOpen: m, end: d, inside: p, className: b, href: w, ...R }) {
  let h = w != null, r = h ? "a" : "button";
  return /* @__PURE__ */ (0, ut.jsxs)(ut.Fragment, { children: [
    /* @__PURE__ */ (0, ut.jsxs)("li", { className: ft("line-item", b), "data-row": t, children: [
      o && /* @__PURE__ */ (0, ut.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, ut.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": c || `Pick ${e}`, onChange: (v) => o(v.target.checked) }) }),
      s && /* @__PURE__ */ (0, ut.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, ut.jsxs)(r, { type: h ? void 0 : "button", href: h ? w : void 0, className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": f ? "true" : void 0, onClick: m, ...R, children: [
        /* @__PURE__ */ (0, ut.jsx)("span", { className: "mark", children: l }),
        /* @__PURE__ */ (0, ut.jsx)("span", { className: "name", children: e }),
        /* @__PURE__ */ (0, ut.jsx)("span", { className: ft("why", u), children: a }),
        n && /* @__PURE__ */ (0, ut.jsx)("span", { className: "num", children: n })
      ] }),
      d
    ] }),
    p && /* @__PURE__ */ (0, ut.jsx)("li", { className: "inside", children: p })
  ] });
}
function ro({ done: t, total: e, label: a, open: l, onOpen: n, ...u }) {
  if (!e && !n) return /* @__PURE__ */ (0, ut.jsx)("span", { className: "count-end gap", "aria-hidden": "true" });
  let i = /* @__PURE__ */ (0, ut.jsxs)(ut.Fragment, { children: [
    e > 0 && /* @__PURE__ */ (0, ut.jsx)("span", { className: "meter short", "aria-hidden": "true", children: /* @__PURE__ */ (0, ut.jsx)("i", { style: { width: `${t / e * 100}%` } }) }),
    /* @__PURE__ */ (0, ut.jsx)("span", { className: "n", children: e > 0 && `${t}/${e}` }),
    n && /* @__PURE__ */ (0, ut.jsx)(pe, {})
  ] });
  return n ? /* @__PURE__ */ (0, ut.jsx)("button", { type: "button", className: "count-end", "aria-expanded": !!l, "aria-label": e > 0 ? `${a}, ${t} of ${e}` : a, onClick: n, ...u, children: i }) : /* @__PURE__ */ (0, ut.jsx)("span", { className: "count-end", children: i });
}
var fm = ({ children: t }) => /* @__PURE__ */ (0, ut.jsxs)("span", { className: "drafted", children: [
  /* @__PURE__ */ (0, ut.jsx)("span", { children: t }),
  /* @__PURE__ */ (0, ut.jsx)("span", { className: "muted", children: " \xB7 draft" })
] });

// design/react/kit/layout.jsx
var $u = O(jt(), 1);

// design/react/kit/kept.js
var q0 = O(jt(), 1), Es = "foot", rm = /* @__PURE__ */ new Map();
function dm(t, e) {
  return (0, q0.useCallback)((a) => {
    if (!a) return;
    let l = !1, n = () => a.scrollHeight - a.clientHeight, u = () => {
      if (l || !a.clientHeight) return;
      let f = rm.has(t) ? rm.get(t) : e ? Es : 0;
      (f === Es ? n() <= 0 : n() < f) || (a.scrollTop = f === Es ? a.scrollHeight : f, c());
    }, i = new ResizeObserver(() => u()), o = new MutationObserver(() => u()), c = () => {
      l = !0, i.disconnect(), o.disconnect();
    }, s = () => {
      a.scrollTop && c(), l && a.clientHeight && rm.set(t, e && n() - a.scrollTop < 1 ? Es : a.scrollTop);
    };
    return i.observe(a), o.observe(a, { childList: !0, subtree: !0 }), u(), a.addEventListener("scroll", s, { passive: !0 }), () => {
      c(), a.removeEventListener("scroll", s);
    };
  }, [t, e]);
}

// design/react/kit/layout.jsx
var F = O(U(), 1), mm = (t) => t.closest(".app")?.clientWidth < 900;
function lT() {
  let t = (0, $u.useRef)(null);
  return (0, $u.useLayoutEffect)(() => {
    let e = t.current.parentElement, a = e.querySelector(":scope > .pane"), l = document.activeElement, n = mm(e) ? "pushes-in" : "slides-in";
    a.classList.add(n);
    let u = () => a.classList.remove(n);
    return a.addEventListener("animationend", u), mm(e) && a.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      a.removeEventListener("animationend", u);
      let i = e.querySelector(":scope > .pane"), o = i?.contains(document.activeElement), c = e.querySelector(':scope > .screen > .scroll [aria-current="true"]') || l;
      if (i && e.isConnected && mm(e) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
        let s = i.cloneNode(!0);
        s.classList.remove("pushes-in"), s.classList.add("pops-out"), s.setAttribute("aria-hidden", "true"), s.inert = !0, s.addEventListener("animationend", (f) => {
          f.target === s && s.remove();
        }), queueMicrotask(() => {
          e.append(s), s.querySelector(".read").scrollTop = i.querySelector(".read").scrollTop;
        });
      }
      o && queueMicrotask(() => {
        c?.isConnected && c !== document.body && c.focus({ preventScroll: !0 });
      });
    };
  }, []), /* @__PURE__ */ (0, F.jsx)("span", { ref: t, hidden: !0 });
}
var hm = (t, e) => typeof t == "function" ? t(e) : t, L0 = (t) => ({ size: t.size, short: t.short, talk: t.talk }), j0 = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function We({ name: t, side: e, head: a, banner: l, children: n, foot: u, opened: i, bar: o, cover: c, scrollClass: s, kind: f, usual: m }) {
  let d = dm(t), p = (0, $u.useRef)(null), b = am(f, p, m), w = hm(i, L0(b)), R = !!w && b.active;
  return /* @__PURE__ */ (0, F.jsxs)(F.Fragment, { children: [
    /* @__PURE__ */ (0, F.jsxs)("div", { ref: p, className: ft("frame", w && "opened", R && `sized size-${b.size}`, b.drag && "dragging"), style: j0(b.drag), inert: !!c, children: [
      e,
      /* @__PURE__ */ (0, F.jsxs)("section", { className: ft("screen", o && "with-bar"), children: [
        /* @__PURE__ */ (0, F.jsx)("header", { className: "head", children: a }),
        l,
        /* @__PURE__ */ (0, F.jsx)("div", { ref: d, className: ft("scroll", s), children: n }, t),
        u
      ] }),
      w && /* @__PURE__ */ (0, F.jsx)(lT, {}),
      /* @__PURE__ */ (0, F.jsx)(Ns.Provider, { value: l || null, children: /* @__PURE__ */ (0, F.jsx)(pl.Provider, { value: R ? b : null, children: w }) }),
      R && /* @__PURE__ */ (0, F.jsx)(ws, { sizes: b }),
      o
    ] }),
    c
  ] });
}
var nT = { narrow: "narrow-pane", wide: "wide" };
function mo({ name: t, side: e, title: a, from: l, tabs: n, actions: u, onBack: i, banner: o, top: c, children: s, below: f, pane: m, size: d = "narrow", onPane: p, onTurn: b, paneNames: w, answering: R, cover: h, kind: r, usual: v, start: y = "end" }) {
  let C = dm(`talk:${t}`, y !== "top"), x = (0, $u.useRef)(null), k = am(r, x, v), D = L0(k), lt = hm(m, D), M = !!lt && k.active, P = M && k.build, te = /* @__PURE__ */ (0, F.jsx)("div", { ref: C, className: "talk", children: /* @__PURE__ */ (0, F.jsx)("div", { className: "column", children: s }) }, t), ee = /* @__PURE__ */ (0, F.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, F.jsx)(pl.Provider, { value: M ? k : null, children: hm(f, D) }) }), Ne = /* @__PURE__ */ (0, F.jsx)(pl.Provider, { value: M ? k : null, children: lt }), _e = P ? `build size-${k.size}` : ft(lt && "with-pane", lt && (M ? `sized size-${k.size}` : nT[k.build ? "wide" : d]), lt && p && "on-pane", lt && R && "answering");
  return /* @__PURE__ */ (0, F.jsxs)(F.Fragment, { children: [
    /* @__PURE__ */ (0, F.jsxs)("div", { ref: x, className: "frame", inert: !!h, children: [
      e,
      /* @__PURE__ */ (0, F.jsxs)("section", { className: ft("chat", _e, k.drag && "dragging"), style: j0(k.drag), children: [
        /* @__PURE__ */ (0, F.jsxs)("header", { className: "head tight stacks", children: [
          /* @__PURE__ */ (0, F.jsxs)("div", { className: "head-row", children: [
            i && /* @__PURE__ */ (0, F.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: i, children: "\u2039" }),
            /* @__PURE__ */ (0, F.jsx)("h1", { children: a })
          ] }),
          (l || n || u) && /* @__PURE__ */ (0, F.jsxs)("div", { className: "head-row", children: [
            l && /* @__PURE__ */ (0, F.jsx)("span", { className: "aside", children: l }),
            /* @__PURE__ */ (0, F.jsx)("span", { className: "spacer" }),
            /* @__PURE__ */ (0, F.jsxs)("span", { className: "end-of-row", children: [
              n,
              u
            ] })
          ] })
        ] }),
        /* @__PURE__ */ (0, F.jsxs)("div", { className: "chat-top", children: [
          o,
          c,
          lt && w && /* @__PURE__ */ (0, F.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: w.map((X, re) => /* @__PURE__ */ (0, F.jsx)("button", { type: "button", "aria-pressed": !!p == !!re, onClick: () => b(!!re), children: X }, re)) })
        ] }),
        P ? /* @__PURE__ */ (0, F.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, F.jsx)(ws, { sizes: k }),
          Ne,
          te,
          ee
        ] }) : /* @__PURE__ */ (0, F.jsxs)(F.Fragment, { children: [
          te,
          ee,
          Ne,
          M && /* @__PURE__ */ (0, F.jsx)(ws, { sizes: k })
        ] })
      ] })
    ] }),
    h
  ] });
}

// design/react/kit/menu.jsx
var Qn = O(jt(), 1);
var Ot = O(U(), 1), uT = /* @__PURE__ */ (0, Ot.jsx)(sa, { children: /* @__PURE__ */ (0, Ot.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), pm = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function vm({ item: t }) {
  let { label: e, run: a, href: l, icon: n, tail: u, danger: i, disabled: o, menu: c, className: s, ...f } = t, m = /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, Ot.jsx)("span", { className: "name", children: e }),
    u && /* @__PURE__ */ (0, Ot.jsx)("span", { className: "tail", children: u })
  ] }), d = { className: ft("nav", i && "danger", s), onClick: a, ...f };
  return l ? /* @__PURE__ */ (0, Ot.jsx)("a", { href: l, ...d, children: m }) : /* @__PURE__ */ (0, Ot.jsx)("button", { type: "button", disabled: o, ...d, ...c ? { "data-menu": "" } : {}, children: m });
}
var Y0 = (t, e) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((a) => Y0(a, t.label)) : [{ ...t, label: e ? t.wide || `${e} ${t.label.toLowerCase()}` : t.label }], gm = (t) => t.key ?? t.label;
function G0({ items: t }) {
  return /* @__PURE__ */ (0, Ot.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((e, a) => {
    if (e === "-") return [/* @__PURE__ */ (0, Ot.jsx)("li", { role: "separator" }, `-${a}`)];
    let { items: l, wide: n, key: u, ...i } = e;
    return l ? [
      ...Y0(e).map((o, c) => {
        if (o === "-") return /* @__PURE__ */ (0, Ot.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${gm(e)}-${c}`);
        let { items: s, wide: f, key: m, ...d } = o;
        return /* @__PURE__ */ (0, Ot.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, Ot.jsx)(vm, { item: d }) }, `wide:${d.label}`);
      }),
      /* @__PURE__ */ (0, Ot.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, Ot.jsx)(vm, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, Ot.jsx)(G0, { items: l })
      ] }, gm(e))
    ] : [/* @__PURE__ */ (0, Ot.jsx)("li", { children: /* @__PURE__ */ (0, Ot.jsx)(vm, { item: i }) }, gm(e))];
  }) });
}
function Fe({ label: t, items: e, className: a = "icon-btn", children: l = uT, ...n }) {
  let u = (0, Qn.useRef)(null), i = (0, Qn.useRef)(null), o = e.filter(Boolean), c = (s) => s?.getAttribute("aria-expanded") === "true";
  return (0, Qn.useLayoutEffect)(() => {
    let s = i.current, f = u.current;
    i.current = f, c(f) ? pm(f) : !f && c(s) && pm(document);
  }), (0, Qn.useEffect)(() => () => {
    let s = i.current;
    c(s) && queueMicrotask(() => pm(document));
  }, []), o.length ? /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
    /* @__PURE__ */ (0, Ot.jsx)("button", { ref: u, type: "button", className: a, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: l }),
    /* @__PURE__ */ (0, Ot.jsx)(G0, { items: o })
  ] }) : null;
}

// design/react/kit/panel.jsx
var da = O(U(), 1);
function ma({ label: t, onSubmit: e, children: a }) {
  return /* @__PURE__ */ (0, da.jsx)(e ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: e && ((n) => {
    n.preventDefault(), e(n);
  }), children: a });
}
function ho({ action: t, children: e }) {
  return /* @__PURE__ */ (0, da.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, da.jsx)("p", { children: e }),
    t
  ] });
}
function ym({ title: t, className: e, children: a }) {
  return /* @__PURE__ */ (0, da.jsxs)("div", { className: ft("empty", e), children: [
    /* @__PURE__ */ (0, da.jsx)("h2", { children: t }),
    a
  ] });
}
function bm({ count: t, said: e = `${t} picked`, onClear: a, children: l }) {
  return /* @__PURE__ */ (0, da.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, da.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, da.jsx)("span", { className: "said", role: "status", children: t ? e : "" }),
    /* @__PURE__ */ (0, da.jsxs)("div", { className: "acts", children: [
      l,
      a && /* @__PURE__ */ (0, da.jsx)("button", { type: "button", className: "link", onClick: a, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var Mt = O(U(), 1);
function Nm({ label: t = "Places", title: e, foot: a, children: l }) {
  return /* @__PURE__ */ (0, Mt.jsxs)("nav", { className: "side", "aria-label": t, children: [
    /* @__PURE__ */ (0, Mt.jsx)("h1", { className: "side-title", children: e || t }),
    l,
    a && /* @__PURE__ */ (0, Mt.jsx)("div", { className: "side-foot", children: a })
  ] });
}
function gl({ href: t = "#", current: e, waiting: a, tail: l, icon: n, mark: u, plain: i, className: o, children: c, ...s }) {
  return /* @__PURE__ */ (0, Mt.jsx)("li", { children: /* @__PURE__ */ (0, Mt.jsxs)("a", { href: t, className: ft("nav", n && "with-ico", i && "plain", a && "waiting", o), "aria-current": e ? "page" : void 0, ...s, children: [
    a && /* @__PURE__ */ (0, Mt.jsx)(Pt, {}),
    u,
    n,
    /* @__PURE__ */ (0, Mt.jsx)("span", { className: "name", children: c }),
    l !== void 0 && l !== "" && /* @__PURE__ */ (0, Mt.jsx)("span", { className: "tail", children: l })
  ] }) });
}
function Sm({ name: t, href: e, current: a, menu: l, children: n }) {
  return /* @__PURE__ */ (0, Mt.jsxs)("section", { children: [
    /* @__PURE__ */ (0, Mt.jsxs)("div", { className: "side-group", children: [
      /* @__PURE__ */ (0, Mt.jsx)("h3", { children: e ? /* @__PURE__ */ (0, Mt.jsx)("a", { className: "side-name", href: e, "aria-current": a ? "true" : void 0, children: t }) : t }),
      l && /* @__PURE__ */ (0, Mt.jsx)(Fe, { label: `${t} menu`, items: l })
    ] }),
    /* @__PURE__ */ (0, Mt.jsx)("ul", { children: n })
  ] });
}
var iT = /* @__PURE__ */ (0, Mt.jsx)(sa, { children: /* @__PURE__ */ (0, Mt.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) });
function wm({ places: t, more: e }) {
  return /* @__PURE__ */ (0, Mt.jsxs)("nav", { className: "tabbar", "aria-label": "Places", children: [
    t.map((a) => /* @__PURE__ */ (0, Mt.jsxs)("a", { href: a.href, "aria-current": a.current ? "page" : void 0, children: [
      a.icon,
      a.label
    ] }, a.label)),
    e && /* @__PURE__ */ (0, Mt.jsxs)(Fe, { label: "More", className: "", items: e, children: [
      iT,
      "More"
    ] })
  ] });
}
function Tm({ label: t, href: e, children: a }) {
  return /* @__PURE__ */ (0, Mt.jsx)("a", { className: "fab", href: e, "aria-label": t, children: a || /* @__PURE__ */ (0, Mt.jsx)(sa, { children: /* @__PURE__ */ (0, Mt.jsx)("path", { d: "M12 5v14M5 12h14" }) }) });
}

// design/react/kit/steps.jsx
var Em = O(U(), 1);

// design/react/kit/talk.jsx
var Oe = O(U(), 1);
function zm({ who: t, children: e }) {
  return /* @__PURE__ */ (0, Oe.jsxs)("div", { className: "reply prose", children: [
    t && /* @__PURE__ */ (0, Oe.jsx)("p", { className: "who", children: t }),
    e
  ] });
}
function km({ title: t, label: e = typeof t == "string" ? t : void 0, stacked: a, page: l, answers: n, own: u, children: i }) {
  return /* @__PURE__ */ (0, Oe.jsxs)("div", { className: ft("question", a && "stacked", l && "open-page"), role: e && "group", "aria-label": e, children: [
    /* @__PURE__ */ (0, Oe.jsxs)("div", { className: "what", children: [
      t && /* @__PURE__ */ (0, Oe.jsx)("h3", { children: t }),
      i
    ] }),
    n && /* @__PURE__ */ (0, Oe.jsx)("div", { className: "acts", children: n }),
    u && /* @__PURE__ */ (0, Oe.jsx)("div", { className: "own", children: u })
  ] });
}
var Om = ({ children: t }) => /* @__PURE__ */ (0, Oe.jsx)("ul", { className: "findings", children: t });
function Cm({ title: t, weight: e, must: a, state: l = "todo", label: n, children: u }) {
  return /* @__PURE__ */ (0, Oe.jsxs)("li", { children: [
    e && /* @__PURE__ */ (0, Oe.jsx)("span", { className: ft("weight", a && "must"), children: e }),
    /* @__PURE__ */ (0, Oe.jsx)(fa, { state: l, label: n }),
    /* @__PURE__ */ (0, Oe.jsxs)("div", { children: [
      /* @__PURE__ */ (0, Oe.jsx)("b", { children: t }),
      u
    ] })
  ] });
}

// screens/live.jsx
var zs = O(jt(), 1);
function Q0({ name: t, bind: e, build: a }) {
  let [, l] = (0, zs.useReducer)((n) => n + 1, 0);
  return (0, zs.useLayoutEffect)(() => (e[t] = l, () => {
    delete e[t];
  }), [e, t]), ka(a) || null;
}

// screens/words.jsx
var ks = O(jt(), 1), V0 = O(U(), 1);
function X0({ build: t, className: e }) {
  let a = (0, ks.useRef)(null);
  return (0, ks.useLayoutEffect)(() => {
    globalThis.redraw(a.current, t());
  }), /* @__PURE__ */ (0, V0.jsx)("div", { ref: a, className: e });
}

// screens/card.jsx
var po = O(U(), 1), cT = {
  class: "className",
  tabindex: "tabIndex",
  autocomplete: "autoComplete",
  onclick: "onClick",
  onchange: "onChange",
  oninput: "onInput",
  onkeydown: "onKeyDown",
  onsubmit: "onSubmit",
  ontoggle: "onToggle",
  onmousedown: "onMouseDown",
  onblur: "onBlur",
  viewBox: "viewBox"
}, Z0 = (t, e) => (a) => {
  !a || a.saidAs === String(e) || (a.saidAs = String(e), a[t] !== e && (a[t] = e));
};
function sT(t, e = {}, ...a) {
  if (t === "ae-words") return /* @__PURE__ */ (0, po.jsx)(X0, { className: e.class, build: e.build }, e.name);
  if (t === "ae-live") return /* @__PURE__ */ (0, po.jsx)(Q0, { name: e.name, bind: e.bind, build: e.build }, e.name);
  if (t === "ae-reply") return /* @__PURE__ */ (0, po.jsx)(zm, { who: e.who, children: a }, e.name);
  if (t === "ae-block") return /* @__PURE__ */ (0, po.jsx)(Os.Fragment, { children: a }, e.name);
  let l = { key: e["data-f"] || e["data-row"] || void 0 };
  for (let [n, u] of Object.entries(e))
    u === !1 || u == null || (n === "onwheel" ? l.ref = (i) => {
      i && (i.onwheel = u);
    } : n === "value" && (t === "textarea" || t === "input" && e.type === "text") ? (l.defaultValue = u, l.ref = Z0("value", u)) : n === "ref" ? l.ref = u : n !== "selected" && (l[cT[n] || n] = u), n === "class" && u === "btn yes" && (l.className = "btn needs yes"), n === "class" && u === "underlined" && (l.className = "link underlined"));
  if (t === "input" && ["checkbox", "radio"].includes(e.type) && (l.checked = !!e.checked, l.onChange ||= () => {
  }), t === "textarea" && e["data-f"]?.includes(":box:") && (l.className = "field"), t === "select") {
    let n = a.flat(9).find((u) => u?.props?.["data-chosen"])?.props.value;
    n !== void 0 && (l.defaultValue = n, l.ref = Z0("value", n));
  }
  return t === "option" && e.selected && (l["data-chosen"] = !0), (0, Os.createElement)(t, l, ...a);
}
var ka = (t) => oT(sT, t);

// screens/now.jsx
import * as _m from "../../api.js";
import * as As from "../ask.js";
import { arrivals as t1 } from "../moves.js";
import * as rt from "../now-rules.js";
import { hasDraft as fT } from "../sheet.js";
import { builderChat as rT } from "../work.js";

// screens/shell.jsx
var Ku = O(U(), 1), ye = /* @__PURE__ */ (0, Ku.jsx)("div", { className: "side", "aria-hidden": "true" }), $a = /* @__PURE__ */ (0, Ku.jsx)("span", {}), yl = () => matchMedia("(max-width: 899px)").matches, ha = (t) => t.down && /* @__PURE__ */ (0, Ku.jsxs)(ho, { children: [
  /* @__PURE__ */ (0, Ku.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function nn(t, e, a) {
  let l = history.state;
  location.hash === e ? (location.hash = a, history.replaceState({ list: e }, "")) : history.replaceState(l, "", a), t.draw();
}
function Ka(t, e) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", e), t.draw();
}

// screens/now.jsx
var z = O(U(), 1), $0 = 500, _s = { id: "", at: 0 }, Cs = null, dT = (t, e) => {
  let a = rT(t.kept, e);
  return a ? rt.talk(a.id) : rt.piece(e);
}, e1 = (t, e) => rt.opens(e, dT(t, e.task));
function a1({ context: t, one: e, f: a }) {
  if (!e.task) return e.title;
  let l = !["", "yes", "kept", void 0].includes(t.kept.tasks.get(e.task)?.tidied), n = e.chat || !l && e.conversation;
  return /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: n ? rt.talk(n) : rt.piece(e.task), "data-f": a, children: e.title });
}
var K0 = { running: "at work", ready: "getting ready", pausing: "pausing" }, J0 = { paused: "paused", stopped: "stopped", refused: "not merged", off: "switched off" }, W0 = { limit: "waits", turn: "waits" }, F0 = (t, e) => /* @__PURE__ */ (0, z.jsx)("svg", { className: t, viewBox: "0 0 12 12", "aria-hidden": "true", children: /* @__PURE__ */ (0, z.jsx)("path", { d: e }) });
function mT(t) {
  return K0[t] ? /* @__PURE__ */ (0, z.jsx)(Ta, { label: K0[t] }) : J0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    F0("state-mark", "M4 2.5v7M8 2.5v7"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: J0[t] })
  ] }) : W0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    F0("state-mark todo", "M6 2.2a3.8 3.8 0 1 0 .01 0z"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: W0[t] })
  ] }) : null;
}
var vo = (t, e, a) => e || t?.kind === "held" ? /* @__PURE__ */ (0, z.jsx)(Ea, {}) : t ? /* @__PURE__ */ (0, z.jsx)(Pt, {}) : mT(a);
function bl({ f: t, num: e, sub: a, needs: l, current: n, href: u, onPress: i, ...o }) {
  return /* @__PURE__ */ (0, z.jsx)(
    xe,
    {
      "data-f": t,
      href: u,
      onOpen: i,
      current: n,
      num: e || void 0,
      className: [a && "sub", l && "needs", e !== void 0 && "timed"].filter(Boolean).join(" ") || void 0,
      ...o
    }
  );
}
function hT({ view: t, row: { wait: e, name: a, projectName: l } }) {
  let n = t.ui.lost.has(e.decision), u = [a && l, rt.waitSays(e, t.needs(e))].filter(Boolean).join(" \xB7 "), i = /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    n ? "Your answer didn't get through. " : "",
    u
  ] });
  return /* @__PURE__ */ (0, z.jsx)(
    bl,
    {
      f: `line:${e.decision}`,
      "data-line": e.decision,
      href: `#now/${e.decision}`,
      current: t.ui.shown === e.decision,
      mark: vo(e),
      name: a || l,
      tone: n ? "bad" : "",
      why: fT(e) ? /* @__PURE__ */ (0, z.jsx)(fm, { children: i }) : i
    }
  );
}
function l1({ context: t, row: e }) {
  return /* @__PURE__ */ (0, z.jsx)(
    bl,
    {
      sub: e.sub,
      f: `t:${e.flight.task}`,
      href: e1(t, e.flight),
      mark: vo(null, e.stuck, e.stands),
      name: e.name,
      tone: e.stuck ? "bad" : "muted",
      why: [e.projectName, e.says].filter(Boolean).join(" \xB7 "),
      num: e.time || ""
    }
  );
}
function I0({ view: t, id: e, label: a, done: l, total: n }) {
  return /* @__PURE__ */ (0, z.jsx)(ro, { "data-f": e, done: l, total: n, label: n ? a : `${a}: what's lined up`, open: t.ui.open.has(e), onOpen: () => t.toggle(e) });
}
function P0(t, e) {
  let a = (n) => n.ticket || n.title, l = t1(`next:${t}`, e.map(a));
  return e.map((n) => {
    let u = l(a(n));
    return /* @__PURE__ */ (0, z.jsx)("li", { className: u === null ? void 0 : "just", "data-since": u === null ? void 0 : Date.now() - u, children: n.title }, a(n));
  });
}
function pT({ context: t, view: e, s: a, next: l }) {
  let n = new Map((t.now.done || []).map((o) => [o.task, o])), u = (a.finished || []).map((o) => ({ ...n.get(o.task), ...o })), i = a.state === "paused";
  return /* @__PURE__ */ (0, z.jsxs)("li", { className: "inside", children: [
    a.next.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: `${a.next.length} ${a.state === "planned" ? "not started" : "lined up"}` }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: l })
    ] }),
    u.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: "Done" }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: u.map((o) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)(a1, { context: t, one: o, f: `was:${o.ticket}` }) }, o.ticket)) })
    ] }),
    !t.down && a.state !== "planned" && /* @__PURE__ */ (0, z.jsxs)("p", { className: "acts", children: [
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `pause:${a.id}`, onClick: () => t.tell(() => _m.post(i ? "resume" : "pause", { stream: a.id })), children: i ? "Continue" : "Pause" }),
      rt.finishing(a) && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `stopnow:${a.id}`, onClick: () => t.tell(() => _m.post("pause", { stream: a.id, now: !0 })), children: "Stop now" })
    ] })
  ] });
}
function vT({ context: t, view: e, group: a, row: l }) {
  if (l.type === "agent") return /* @__PURE__ */ (0, z.jsx)(l1, { context: t, row: l });
  let n = { why: l.says, tone: "muted" };
  if (l.type === "planning")
    return /* @__PURE__ */ (0, z.jsx)(bl, { f: `planning:${a.project}`, href: rt.talk(l.conversation), mark: vo(null, l.stuck), name: l.name, ...n, end: /* @__PURE__ */ (0, z.jsx)(ro, {}) });
  if (l.type === "fixes") {
    let m = l.fixes, d = `in:fixes:${a.project}`, p = e.ui.open.has(d), b = P0(`fixes:${a.project}`, m.next);
    return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)(
        bl,
        {
          f: `next:fixes:${a.project}`,
          "aria-expanded": p,
          onPress: () => e.toggle(d),
          mark: vo(null, l.stuck, l.stands),
          name: l.name,
          ...n,
          end: /* @__PURE__ */ (0, z.jsx)(I0, { view: e, id: d, label: l.name, done: 0, total: 0 })
        }
      ),
      p && /* @__PURE__ */ (0, z.jsxs)("li", { className: "inside", children: [
        m.next.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
          /* @__PURE__ */ (0, z.jsx)("h3", { children: `${m.next.length} lined up` }),
          /* @__PURE__ */ (0, z.jsx)("ul", { children: b })
        ] }),
        m.done_since > 0 && /* @__PURE__ */ (0, z.jsx)("p", { children: `${m.done_since} done since you left` })
      ] })
    ] });
  }
  let u = l.stream, i = `in:${u.id}`, o = u.planned ? [] : P0(u.id, u.next), { chat: c, plan: s } = t.now.opens[u.id] || {}, f = e.isBuild(u.id) ? e.planAt(a.project) : c ? rt.talk(c, s) : "";
  return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    /* @__PURE__ */ (0, z.jsx)(
      bl,
      {
        f: `open:${u.id}`,
        href: f || void 0,
        onPress: f ? void 0 : () => e.firstChat(a.project, u.id),
        mark: vo(null, !1, l.stands),
        name: l.name,
        ...n,
        end: u.planned ? /* @__PURE__ */ (0, z.jsx)(ro, {}) : /* @__PURE__ */ (0, z.jsx)(I0, { view: e, id: i, label: u.title, done: u.done, total: u.total })
      }
    ),
    !u.planned && e.ui.open.has(i) && /* @__PURE__ */ (0, z.jsx)(pT, { context: t, view: e, s: u, next: o })
  ] });
}
var n1 = (t, e) => ka(() => As.receipt({ now: t.now, tell: t.tell, draw: t.draw, down: t.down, words: e.lineWords, undone: e.undone }));
function gT({ context: t, view: e }) {
  let { now: a } = t, l = rt.heading(a), n = rt.needs(a, [...t.kept.projects.values()]).find((o) => o.type === "wait"), u = rt.stuckAgents(a)[0], i = n ? `#now/${n.wait.decision}` : u ? e1(t, u.flight) : "#now";
  return /* @__PURE__ */ (0, z.jsxs)("div", { className: "page-head", children: [
    /* @__PURE__ */ (0, z.jsx)("h1", { className: "headline", children: rt.waiting(a) ? /* @__PURE__ */ (0, z.jsxs)("a", { "data-f": "jump", className: "jump", href: i, children: [
      /* @__PURE__ */ (0, z.jsx)(Pt, {}),
      l
    ] }) : l }),
    n1(t, e),
    /* @__PURE__ */ (0, z.jsxs)("p", { className: "asides", children: [
      a.done.length > 0 && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", "data-f": "since", className: "link muted", "aria-expanded": e.ui.open.has("since"), onClick: () => e.toggle("since"), children: `${a.done.length} done since you left` }),
      a.decided.length > 0 && /* @__PURE__ */ (0, z.jsx)("a", { className: "link muted", href: "#decided", "data-f": "decided", children: `${a.decided.length} decided without you` })
    ] })
  ] });
}
var Ms = ({ over: t, answers: e, boxes: a }) => /* @__PURE__ */ (0, z.jsx)(km, { stacked: !0, answers: e, own: a.length > 0 && a, children: t.flat().some(Boolean) && /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: t }) }), yT = (t) => /* @__PURE__ */ (0, z.jsx)(Om, { children: t.map(({ f: e, word: a, head: l, said: n }) => /* @__PURE__ */ (0, z.jsxs)(
  Cm,
  {
    title: l,
    weight: a,
    must: e.weight === "must fix",
    state: e.state === "fixed" ? "done" : e.state === "open" ? "todo" : "paused",
    label: e.state === "fixed" ? "Fixed" : e.state === "open" ? "Not fixed" : "Left as it is",
    children: [
      " ",
      n
    ]
  },
  e.id
)) });
function bT(t, e) {
  let { ui: a } = e, { now: l } = t;
  if (!a.shown) return null;
  let n = l.waits.find((i) => i.decision === a.shown), u = !n && Cs?.shown === a.shown && l.waits.find((i) => i.kind === "work" && i.task === Cs.task);
  if (u) {
    let i = Cs.shown;
    return queueMicrotask(() => {
      a.shown === i && location.replace(`#now/${u.decision}`);
    }), null;
  }
  return n?.kind === "work" && (Cs = { shown: a.shown, task: n.task }), !n && a.answering !== a.shown && queueMicrotask(() => {
    a.shown && !t.now.waits.some((i) => i.decision === a.shown) && /^#now\//.test(location.hash) && location.replace("#now");
  }), n || null;
}
function NT(t, e, a) {
  _s.id !== a.decision && (_s = { id: a.decision, at: Date.now() }, setTimeout(t.draw, $0));
  let l = Date.now() - _s.at < $0 ? "settling" : void 0, n = t.kept.projects.get(a.project)?.name || "", [u, i] = ka(() => As.card(a, { ...e.forPanel(), pinned: Ms, found: (s) => yT(s) })), o = yl() && n1(t, e), c = o && o.props.children ? o : null;
  return /* @__PURE__ */ (0, z.jsxs)(ge, { title: [n, a.title].filter(Boolean).join(", "), onClose: () => {
    location.hash = "#now";
  }, foot: /* @__PURE__ */ (0, z.jsx)("div", { className: l, children: i }), children: [
    c,
    /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: u }),
    a.kind === "merge" && a.task && /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: rt.merging(a.task), "data-f": "mergesteps", children: "Read its steps" })
  ] }, a.decision);
}
function u1({ context: t, view: e }) {
  let { now: a, kept: l, down: n } = t, { ui: u } = e, i = [...l.projects.values()], o = rt.needs(a, i), c = bT(t, e);
  c || (_s = { id: "", at: 0 });
  for (let f of a.projects) f.fixes || t1(`next:fixes:${f.project}`, []);
  let s = rt.held(a);
  return /* @__PURE__ */ (0, z.jsxs)(We, { name: "now", side: ye, bar: $a, kind: "now", usual: "half", opened: c && NT(t, e, c), head: /* @__PURE__ */ (0, z.jsx)("h1", { children: "Now" }), children: [
    n && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.refused || "ae isn't running. This is how it was." }),
    /* @__PURE__ */ (0, z.jsx)(gT, { context: t, view: e }),
    !n && s && /* @__PURE__ */ (0, z.jsx)("p", { className: "held", role: "status", children: s }),
    u.problem && u.problem !== u.refused && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", children: u.problem }),
    u.hint && !u.shown && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.hint }),
    u.open.has("since") && /* @__PURE__ */ (0, z.jsx)("div", { className: "since-list", children: rt.doneBy(a).map((f) => /* @__PURE__ */ (0, z.jsxs)("section", { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: f.name }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: f.done.map((m) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)(a1, { context: t, one: m, f: `pop:${m.task}` }) }, m.task)) })
    ] }, f.name)) }),
    o.length > 0 && /* @__PURE__ */ (0, z.jsx)(ke, { title: "Waits for you", children: o.map((f) => f.type === "wait" ? /* @__PURE__ */ (0, z.jsx)(hT, { view: e, row: f }, f.wait.decision) : /* @__PURE__ */ (0, z.jsx)(l1, { context: t, row: f }, f.flight.task)) }),
    rt.rows(a, i).map((f) => /* @__PURE__ */ (0, z.jsx)(ke, { title: f.name, children: f.rows.map((m) => /* @__PURE__ */ (0, z.jsx)(vT, { context: t, view: e, group: f, row: m }, `${m.type}:${m.stream?.id || m.flight?.task || m.conversation || ""}`)) }, f.project)),
    l.projects.size ? !a.projects.length && !a.waits.length && !a.planned.length && /* @__PURE__ */ (0, z.jsx)("p", { className: "muted", children: "Nothing is under way." }) : /* @__PURE__ */ (0, z.jsxs)("div", { className: "empty", children: [
      /* @__PURE__ */ (0, z.jsx)("h2", { children: "A project is where work begins." }),
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": "firstproject", onClick: t.newProject, children: "New project" })
    ] })
  ] });
}

// screens/chat.jsx
var qe = O(U(), 1), Am = (t, e = "ae-look") => /* @__PURE__ */ (0, qe.jsx)("div", { className: e, children: t });
function i1({ view: t }) {
  let { beside: e } = t, a = e && (e.answering ? /* @__PURE__ */ (0, qe.jsx)(ge, { title: "To answer", actions: e.answering.shut, foot: e.answering.foot, children: e.answering.read }, "answering") : /* @__PURE__ */ (0, qe.jsx)("aside", { className: "pane", children: /* @__PURE__ */ (0, qe.jsx)("div", { className: "ae-look hosted", children: /* @__PURE__ */ (0, qe.jsx)("div", { className: e.className, children: e.nodes }) }) }, e.key));
  return /* @__PURE__ */ (0, qe.jsx)(
    mo,
    {
      name: t.name,
      side: ye,
      title: t.title,
      from: t.from,
      tabs: t.tabs,
      actions: t.actions,
      onBack: t.onBack,
      banner: Am(t.banner),
      top: /* @__PURE__ */ (0, qe.jsxs)(qe.Fragment, { children: [
        Am(t.top),
        t.pictured && Am(t.pictured, "ae-look pictured")
      ] }),
      below: /* @__PURE__ */ (0, qe.jsxs)(qe.Fragment, { children: [
        t.asks,
        t.box && /* @__PURE__ */ (0, qe.jsx)("div", { className: "below-box", children: t.box })
      ] }),
      start: t.start,
      pane: a,
      size: e?.size,
      onPane: t.onPane,
      answering: !!e?.answering,
      children: t.talk
    }
  );
}

// screens/frame.jsx
var G = O(U(), 1), ST = {
  gear: "M12 9a3 3 0 1 0 .01 0zM12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2",
  pulse: "M3 12h4l3-7 4 14 3-7h4",
  plus: "M12 5v14M5 12h14",
  now: "M4 11l8-7 8 7v9H4z",
  chats: "M5 5h14v10H10l-5 4z",
  backlog: "M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01",
  check: "M5 12l4 4 10-10"
}, Mm = (t) => /* @__PURE__ */ (0, G.jsx)(sa, { children: /* @__PURE__ */ (0, G.jsx)("path", { d: ST[t] }) }), Ds = (t) => t.filter(Boolean).map(({ f: e, icon: a, ...l }) => ({ ...l, "data-f": e, ...a && { icon: Mm(a) } })), wT = () => /* @__PURE__ */ (0, G.jsxs)(G.Fragment, { children: [
  /* @__PURE__ */ (0, G.jsx)("i", { className: "dot-ink", "aria-hidden": "true" }),
  "not saved"
] });
function TT({ needs: t, stuck: e, stands: a }) {
  if (e) return /* @__PURE__ */ (0, G.jsx)(Ea, {});
  if (t) return /* @__PURE__ */ (0, G.jsx)(Pt, {});
  if (!a) return null;
  let [l, n] = a;
  return l === "turn" ? /* @__PURE__ */ (0, G.jsx)(Ta, { label: n }) : /* @__PURE__ */ (0, G.jsx)(fa, { state: l === "ring" ? "todo" : "paused", label: n });
}
function o1({ f: t, name: e, tail: a, needs: l, current: n, href: u, make: i, agent: o, title: c }) {
  return o ? /* @__PURE__ */ (0, G.jsx)(
    gl,
    {
      href: u,
      "data-f": t,
      title: c,
      className: o.stuck ? "agent bad" : "agent",
      tail: a,
      mark: /* @__PURE__ */ (0, G.jsx)("span", { className: "agent-mark", children: /* @__PURE__ */ (0, G.jsx)(TT, { ...o }) }),
      children: e
    }
  ) : /* @__PURE__ */ (0, G.jsx)(gl, { href: u || "#", onClick: u ? void 0 : (f) => {
    f.preventDefault(), i();
  }, "data-f": t, title: e, current: n, waiting: l, tail: a, children: e });
}
function ET({ foot: t }) {
  let { form: e, finished: a, open: l, toggle: n, held: u, decided: i, health: o, settings: c, stops: s, newProject: f } = t;
  return /* @__PURE__ */ (0, G.jsxs)(G.Fragment, { children: [
    e && /* @__PURE__ */ (0, G.jsx)("div", { className: "side-add", children: ka(e) }),
    a.length > 0 && /* @__PURE__ */ (0, G.jsxs)(G.Fragment, { children: [
      /* @__PURE__ */ (0, G.jsxs)("button", { type: "button", className: "text-btn", "data-f": "finished", "aria-expanded": l, onClick: n, children: [
        `Finished, ${a.length}`,
        /* @__PURE__ */ (0, G.jsx)(pe, {})
      ] }),
      l && /* @__PURE__ */ (0, G.jsx)("ul", { children: a.map((m) => /* @__PURE__ */ (0, G.jsx)(o1, { ...m }, m.f)) })
    ] }),
    u && /* @__PURE__ */ (0, G.jsx)("p", { className: "held", role: "status", children: u }),
    /* @__PURE__ */ (0, G.jsxs)("ul", { children: [
      /* @__PURE__ */ (0, G.jsx)(gl, { href: "#decided", "data-f": "decided", plain: !0, current: i, children: "Decided without you" }),
      /* @__PURE__ */ (0, G.jsx)(gl, { href: "#health", "data-f": "health", plain: !0, current: o, children: "Health" }),
      /* @__PURE__ */ (0, G.jsx)(gl, { href: "#settings", "data-f": "settings", plain: !0, current: c.current, tail: c.unsaved ? /* @__PURE__ */ (0, G.jsx)(wT, {}) : c.trouble, children: "Settings" })
    ] }),
    /* @__PURE__ */ (0, G.jsxs)("div", { className: "side-group all-work", children: [
      /* @__PURE__ */ (0, G.jsx)("div", { className: "work-stops", children: s.map((m) => /* @__PURE__ */ (0, G.jsx)("button", { type: "button", className: "text-btn", "data-f": m.f, onClick: m.run, children: m.words }, m.f)) }),
      /* @__PURE__ */ (0, G.jsx)(Fe, { label: "Projects menu", title: "Projects menu", "data-f": "menu:projects", items: [{ label: "New project", run: f, "data-f": "addproject" }] })
    ] })
  ] });
}
function zT({ side: t }) {
  let { isNew: e, isNow: a, waiting: l, projects: n, foot: u } = t;
  return /* @__PURE__ */ (0, G.jsxs)(Nm, { label: "All work", title: "Chats", foot: /* @__PURE__ */ (0, G.jsx)(ET, { foot: u }), children: [
    /* @__PURE__ */ (0, G.jsxs)("ul", { children: [
      /* @__PURE__ */ (0, G.jsx)(gl, { href: "#new", "data-f": "new", icon: Mm("plus"), current: e, children: "New" }),
      /* @__PURE__ */ (0, G.jsx)(gl, { href: "#now", "data-f": "gonow", className: "gonow", plain: !0, current: a, tail: l, children: "Now" })
    ] }),
    n.map(({ id: i, name: o, href: c, menu: s, rows: f }) => /* @__PURE__ */ (0, G.jsx)(Sm, { name: o, href: c, menu: Ds(s), children: f.map((m) => /* @__PURE__ */ (0, G.jsx)(o1, { ...m }, m.f)) }, i))
  ] });
}
function kT({ bar: t }) {
  let { view: e, backlog: a, more: l } = t, n = (u, i, o, c) => ({ label: o, href: i, icon: Mm(c), current: e === u });
  return /* @__PURE__ */ (0, G.jsxs)(G.Fragment, { children: [
    /* @__PURE__ */ (0, G.jsx)(wm, { places: [n("now", "#now", "Now", "now"), n("chats", "#chats", "Chats", "chats"), n("backlog", a, "Backlog", "backlog")], more: Ds(l) }),
    /* @__PURE__ */ (0, G.jsx)(Tm, { label: "New", href: "#new" })
  ] });
}
function c1({ side: t, bar: e }) {
  return /* @__PURE__ */ (0, G.jsx)("div", { className: "app", children: /* @__PURE__ */ (0, G.jsxs)("div", { className: "frame", children: [
    t && /* @__PURE__ */ (0, G.jsx)(zT, { side: t }),
    e && /* @__PURE__ */ (0, G.jsx)(kT, { bar: e })
  ] }) });
}

// screens/chats.jsx
var Dt = O(U(), 1), s1 = ({ f: t, name: e, tail: a, needs: l, href: n, make: u }) => /* @__PURE__ */ (0, Dt.jsx)(
  bl,
  {
    f: t,
    href: n || void 0,
    onPress: u,
    needs: l,
    mark: l && /* @__PURE__ */ (0, Dt.jsxs)(Dt.Fragment, { children: [
      /* @__PURE__ */ (0, Dt.jsx)(Pt, {}),
      /* @__PURE__ */ (0, Dt.jsx)("span", { className: "unseen", children: "waits for you" })
    ] }),
    name: e,
    why: "",
    num: a || void 0
  },
  t
);
function f1({ context: t, view: e }) {
  let { projects: a, finished: l } = e.list(), n = ka(() => e.form()), u = e.isOpen();
  return /* @__PURE__ */ (0, Dt.jsxs)(We, { name: "chats", side: ye, bar: $a, head: /* @__PURE__ */ (0, Dt.jsx)("h1", { children: "Chats" }), banner: ha(t), children: [
    a.map(({ p: i, rows: o }) => /* @__PURE__ */ (0, Dt.jsxs)(
      ke,
      {
        title: /* @__PURE__ */ (0, Dt.jsxs)(Dt.Fragment, { children: [
          /* @__PURE__ */ (0, Dt.jsx)("a", { className: "link", "data-f": `name:${i.id}`, href: e.planAt(i.id), children: i.name }),
          e.needs(i.id) && /* @__PURE__ */ (0, Dt.jsx)(Pt, {})
        ] }),
        acts: /* @__PURE__ */ (0, Dt.jsx)(Fe, { label: `${i.name} menu`, "data-f": `menu:${i.id}`, items: Ds(e.menu(i)) }),
        children: [
          o.map(s1),
          e.healthAt(i.id) && /* @__PURE__ */ (0, Dt.jsx)(bl, { f: `sidehealth:${i.id}`, href: e.healthAt(i.id), name: "Health", why: "", num: "slow tests" })
        ]
      },
      i.id
    )),
    n && /* @__PURE__ */ (0, Dt.jsx)("div", { children: n }),
    l.length > 0 && /* @__PURE__ */ (0, Dt.jsxs)(Dt.Fragment, { children: [
      /* @__PURE__ */ (0, Dt.jsx)("button", { type: "button", className: "link muted", "data-f": "finished", "aria-expanded": u, onClick: e.toggle, children: `Finished, ${l.length}` }),
      u && /* @__PURE__ */ (0, Dt.jsx)(ke, { children: l.map(s1) })
    ] }),
    /* @__PURE__ */ (0, Dt.jsx)(ke, { children: /* @__PURE__ */ (0, Dt.jsx)(bl, { f: "settings", href: "#settings", name: "Settings", why: "", num: e.trouble() || void 0 }) })
  ] });
}

// screens/decided.jsx
import * as Bm from "../../api.js";
import { draft as OT, drafts as CT } from "../../kit.js";
import * as Sl from "../now-rules.js";
var I = O(U(), 1), un = { kept: 0, undone: 0 }, Ju = [], Nl = null, go = "", yo = "#decided", Dm = (t) => `${yo}/${encodeURIComponent(t)}`;
function r1() {
  un.kept = un.undone = Ju.length = 0, Nl = null, go = "";
}
function d1({ context: t, at: e }) {
  let { now: a, kept: l } = t, n = t.down, u = a?.decided || [], i = u.find((r) => r.id === e.id);
  i?.id === go && (go = ""), i && Nl?.id !== i.id && (Nl = { id: i.id, since: Date.now() }), e.id && e.id !== go && a && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((r) => r.id === e.id) && location.hash === Dm(e.id) && Ka(t, yo);
  });
  let o = () => !n && (!Nl || Sl.settled(Nl.since, Date.now())), c = (r) => {
    r.repeat && (r.key === "Enter" || r.key === " ") && r.preventDefault();
  }, s = (r) => () => {
    o() && (Nl && (Nl.since = Date.now()), t.tell(r));
  }, f = (r) => nn(t, yo, Dm(r)), m = (r, v) => s(async () => {
    let y = u.map((D) => D.id), C = y.indexOf(r[0].id);
    for (let D of r)
      await Bm.post("look_over", { decided: D.id, how: v }), un[v] += 1, v === "kept" && Ju.push(D.id);
    if (!e.id || location.hash !== Dm(e.id)) return;
    let x = new Set(r.map((D) => D.id)), k = [...y.slice(C + 1), ...y.slice(0, C)].find((D) => !x.has(D));
    k ? f(k) : Ka(t, yo);
  }), d = s(async () => {
    let r = Ju[Ju.length - 1];
    await Bm.post("look_over", { decided: r, how: "again" }), Ju.pop(), un.kept -= 1, go = r, f(r);
  }), p = (r, v, y, C) => /* @__PURE__ */ (0, I.jsx)(_, { "data-f": r, variant: v, disabled: n, onKeyDown: c, onClick: C, children: y }), b = Ju.length > 0 && /* @__PURE__ */ (0, I.jsx)(bt, { "data-f": "oneBack", disabled: n, onKeyDown: c, onClick: d, children: "Back to the one before" }), w = u.filter((r) => !r.undoing), R = un.kept + un.undone, h = null;
  if (i) {
    let r = Sl.preview(a, i), v = l.projects.get(i.project)?.name || "", y = i.chat ? /* @__PURE__ */ (0, I.jsx)("a", { className: "btn", href: Sl.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => OT(i.chat, Sl.aboutDecided(i.what, CT[i.chat])), children: "Talk about it" }) : p(`talk:${i.id}`, void 0, "Talk about it", () => {
      o() && (Nl && (Nl.since = Date.now()), t.start(i.project, a.opens[i.stream] ? i.stream : void 0, { words: Sl.aboutDecided(i.what) }));
    });
    h = /* @__PURE__ */ (0, I.jsxs)(
      ge,
      {
        title: i.what,
        onClose: () => Ka(t, yo),
        foot: /* @__PURE__ */ (0, I.jsxs)("div", { className: "acts", children: [
          p(`keep:${i.id}`, "needs", "Keep", m([i], "kept")),
          i.undo && p(`undo:${i.id}`, void 0, "Undo", m([i], "undone")),
          y
        ] }),
        children: [
          t.hinted && /* @__PURE__ */ (0, I.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
          /* @__PURE__ */ (0, I.jsx)("p", { className: "muted", children: v }),
          /* @__PURE__ */ (0, I.jsx)("h3", { className: "lp-what", children: i.what }),
          /* @__PURE__ */ (0, I.jsxs)("dl", { className: "pairs", children: [
            /* @__PURE__ */ (0, I.jsx)("dt", { children: "Why" }),
            /* @__PURE__ */ (0, I.jsx)("dd", { children: i.why }),
            /* @__PURE__ */ (0, I.jsx)("dt", { children: "What it changed" }),
            /* @__PURE__ */ (0, I.jsx)("dd", { children: i.changed || "ae didn't note this." }),
            /* @__PURE__ */ (0, I.jsx)("dt", { children: "To undo it" }),
            /* @__PURE__ */ (0, I.jsx)("dd", { children: i.back })
          ] }),
          r && /* @__PURE__ */ (0, I.jsxs)("div", { className: "report", children: [
            /* @__PURE__ */ (0, I.jsx)("p", { className: "muted", children: `Next in ${r.title}` }),
            /* @__PURE__ */ (0, I.jsx)("ol", { children: r.tickets.map((C, x) => /* @__PURE__ */ (0, I.jsxs)("li", { className: C.added ? "added" : void 0, children: [
              C.title,
              C.added && /* @__PURE__ */ (0, I.jsx)("em", { children: "added" })
            ] }, x)) })
          ] }),
          i.undoing && /* @__PURE__ */ (0, I.jsx)("p", { children: `Undo didn't finish, so work on this ticket waits. ${i.undo ? "Press Undo again, or Keep." : "Keep lets it go on."}` }),
          /* @__PURE__ */ (0, I.jsx)("p", { className: "muted", children: i.undo ? "Nothing is deleted: a dropped ticket keeps its text." : "ae can't undo this one safely by itself. Talk about it to change it." })
        ]
      },
      i.id
    );
  }
  return /* @__PURE__ */ (0, I.jsxs)(
    We,
    {
      name: "decided",
      side: ye,
      bar: $a,
      kind: "decided",
      usual: "half",
      banner: ha(t),
      opened: h,
      head: /* @__PURE__ */ (0, I.jsxs)(I.Fragment, { children: [
        /* @__PURE__ */ (0, I.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, I.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(yl() && i) && /* @__PURE__ */ (0, I.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, I.jsx)(ke, { title: `${u.length} left`, children: u.map((r) => /* @__PURE__ */ (0, I.jsx)(xe, { id: r.id, name: r.what, why: l.projects.get(r.project)?.name || "", tone: "muted", "data-f": `decided:${r.id}`, current: r.id === e.id, onOpen: () => f(r.id) }, r.id)) }) : a && /* @__PURE__ */ (0, I.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, I.jsx)("h2", { children: R ? "That was all of it" : "Nothing to look over" }),
          R > 0 && /* @__PURE__ */ (0, I.jsx)("p", { children: `${un.kept} kept, ${un.undone} undone.` }),
          /* @__PURE__ */ (0, I.jsx)("a", { className: "btn", href: "#now", "data-f": "home", children: "Back to Now" })
        ] }),
        /* @__PURE__ */ (0, I.jsxs)("p", { className: "lp-under", children: [
          w.length > 1 && /* @__PURE__ */ (0, I.jsx)(bt, { "data-f": "keepAll", disabled: n, onKeyDown: c, onClick: m(w, "kept"), children: `Keep all ${w.length}` }),
          b
        ] })
      ]
    }
  );
}

// screens/health.jsx
var Us = O(jt(), 1);
import { about as AT, facts as MT, hundredths as p1, limitOf as DT, PARTS as Rs, roughly as Rm, SAYS as v1, sizeOf as BT, WRONG_LIMIT as m1 } from "../../health-rules.js";
import * as Y from "../health.js";
import { say as RT } from "../../kit.js";
import { many as Vn } from "../../rules.js";
var N = O(U(), 1), Um = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, h1 = (t, e) => `#health/${encodeURIComponent(t)}${e ? `/${e}` : ""}`, on = (t) => /* @__PURE__ */ (0, N.jsx)("p", { className: "muted", children: t }), Bs = (t) => /* @__PURE__ */ (0, N.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, N.jsx)(Ta, {}),
  " ",
  t
] });
function UT({ all: t }, e) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, N.jsx)(Ea, {}) } : t.says?.length ? { why: v1[t.says[0].what](t.says[0], t, Y.took)[0], mark: /* @__PURE__ */ (0, N.jsx)(Ea, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${Y.took(t.middle)} in the middle of the last ${Vn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: e ? "ae isn't running." : "Working it out.", mark: e ? null : /* @__PURE__ */ (0, N.jsx)(Ta, {}) };
}
function HT({ all: t }) {
  let e = t && !t.wrong ? Object.values(t.share).reduce((l, n) => l + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !e) return { why: "Nothing merged here yet" };
  let a = p1(Rs.map(([l]) => t.share[l]), e);
  return { why: Rs.map(([, l], n) => [l, a[n]]).sort((l, n) => n[1] - l[1]).slice(0, 2).map(([l, n]) => `${l} ${n}%`).join(", ") };
}
function xT({ trees: t, clearing: e }) {
  if (e) return { why: `Clearing ${Vn(e, "worktree")}.`, mark: /* @__PURE__ */ (0, N.jsx)(Ta, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, N.jsx)(Ea, {}) };
  let a = t.worktrees.filter((l) => !l.why).length;
  return { why: t.worktrees.length ? `${Vn(t.worktrees.length, "worktree")}, ${a} can go` : "None" };
}
var qT = { tests: UT, time: HT, trees: xT }, Wu = 320, Fu = 56, Xn = 5;
function LT({ runs: t, limit: e }) {
  let a = t.map((o) => o.seconds), l = Math.max(...a, e || 0) || 1, n = (Wu - 2 * Xn) / Math.max(1, t.length - 1), u = (o) => (Xn + (t.length > 1 ? o * n : Wu - 2 * Xn)).toFixed(1), i = (o) => (Fu - Xn - o / l * (Fu - 2 * Xn)).toFixed(1);
  return /* @__PURE__ */ (0, N.jsxs)("svg", { className: "spark", viewBox: `0 0 ${Wu} ${Fu}`, role: "img", "aria-label": `${Vn(t.length, "run")}, from ${Y.took(Math.min(...a))} to ${Y.took(Math.max(...a))}. The last took ${Y.took(a.at(-1))}.`, children: [
    /* @__PURE__ */ (0, N.jsx)("line", { className: "floor", x1: "0", x2: Wu, y1: Fu - Xn, y2: Fu - Xn }),
    e > 0 && /* @__PURE__ */ (0, N.jsx)("line", { className: "limit", x1: "0", x2: Wu, y1: i(e), y2: i(e) }),
    /* @__PURE__ */ (0, N.jsx)("polyline", { points: a.map((o, c) => `${u(c)},${i(o)}`).join(" ") }),
    /* @__PURE__ */ (0, N.jsx)("circle", { cx: u(t.length - 1), cy: i(a.at(-1)), r: "4" }),
    a.map((o, c) => /* @__PURE__ */ (0, N.jsx)("rect", { className: "hit", x: (u(c) - n / 2).toFixed(1), y: "0", width: Math.min(n, Wu).toFixed(1), height: Fu, children: /* @__PURE__ */ (0, N.jsx)("title", { children: `${Y.took(o)}, run ${c + 1} of ${t.length}` }) }, c))
  ] });
}
function jT({ context: t, project: e, limit: a, typed: l }) {
  let n = l ?? (a || "");
  return /* @__PURE__ */ (0, N.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = DT(String(n).trim());
    i ? Y.setLimit(e, i) : (Y.ui.limitWrong = e, RT(m1), t.draw());
  }, children: [
    /* @__PURE__ */ (0, N.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, N.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      Y.type(e, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, N.jsx)(_, { type: "submit", disabled: t.down, children: a ? "Change it" : "Set it" }),
    a > 0 && /* @__PURE__ */ (0, N.jsx)(_, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => Y.setLimit(e, 0), children: "No limit" }),
    Y.ui.limitWrong === e && /* @__PURE__ */ (0, N.jsx)("p", { className: "trouble", role: "alert", children: m1 })
  ] });
}
function YT({ context: t, project: e, all: a, typed: l }) {
  let { runs: n, limit: u } = a, i = n.map((c) => c.seconds), o = Y.ui.shownRuns === e;
  return /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
    a.says?.length > 0 && /* @__PURE__ */ (0, N.jsxs)("div", { className: "lp-says", children: [
      a.says.map((c) => {
        let [s, f] = v1[c.what](c, a, Y.took);
        return /* @__PURE__ */ (0, N.jsxs)("p", { children: [
          /* @__PURE__ */ (0, N.jsx)("b", { children: s }),
          f
        ] }, c.what);
      }),
      /* @__PURE__ */ (0, N.jsx)(_, { "data-f": "askhealth", disabled: t.down, onClick: () => Y.haveLookedInto(e, a), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
      /* @__PURE__ */ (0, N.jsxs)("p", { children: [
        /* @__PURE__ */ (0, N.jsx)("b", { children: Y.took(a.middle) }),
        ` is the middle of the last ${Vn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, N.jsx)("b", { children: Y.took(a.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, N.jsx)(LT, { runs: n, limit: u }),
      on(`First ${Y.took(i[0])}, last ${Y.took(i.at(-1))}, fastest ${Y.took(Math.min(...i))}, slowest ${Y.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${Y.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, N.jsxs)("div", { children: [
        /* @__PURE__ */ (0, N.jsxs)(bt, { muted: !0, "data-f": "eachrun", "aria-expanded": o, onClick: () => {
          Y.ui.shownRuns = o ? "" : e, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, N.jsx)(pe, {})
        ] }),
        o && /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
          on("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, N.jsx)("ul", { className: "runs", children: [...i].reverse().map((c, s) => /* @__PURE__ */ (0, N.jsxs)("li", { children: [
            /* @__PURE__ */ (0, N.jsx)("span", { children: s ? `${s + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, N.jsx)("span", { children: Y.took(c) })
          ] }, s)) })
        ] })
      ] })
    ] }) : on("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, N.jsx)(jT, { context: t, project: e, limit: u, typed: l })
  ] });
}
function GT({ all: { share: t, pieces: e } }) {
  let a = Object.values(t).reduce((n, u) => n + u, 0);
  if (!e || !a) return on("Nothing was merged here yet that ae kept all the times of.");
  let l = p1(Rs.map(([n]) => t[n]), a);
  return /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
    /* @__PURE__ */ (0, N.jsx)("p", { children: e > 1 ? `The last ${e} merged pieces of work, from proposed to merged. They took ${Rm(a / e)} on average.` : `The one merged piece of work, from proposed to merged. It took ${Rm(a)}.` }),
    /* @__PURE__ */ (0, N.jsx)("ul", { className: "shares", children: Rs.map(([n, u], i) => /* @__PURE__ */ (0, N.jsxs)("li", { children: [
      /* @__PURE__ */ (0, N.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, N.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, N.jsx)("i", { style: { width: `${t[n] / a * 100}%` } }) }),
      /* @__PURE__ */ (0, N.jsx)("span", { children: `${l[i]}%` }),
      /* @__PURE__ */ (0, N.jsx)("span", { className: "muted", children: Rm(t[n] / e) })
    ] }, n)) }),
    on("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function QT({ context: t, project: e, one: a, on: l, looking: n }) {
  let u = /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
    /* @__PURE__ */ (0, N.jsx)("small", { children: MT(a) }),
    /* @__PURE__ */ (0, N.jsx)("small", { id: `about-${a.id}`, children: a.why || AT(a) })
  ] });
  return a.why ? /* @__PURE__ */ (0, N.jsxs)("li", { children: [
    /* @__PURE__ */ (0, N.jsx)("b", { children: a.name }),
    u
  ] }) : /* @__PURE__ */ (0, N.jsxs)("li", { children: [
    /* @__PURE__ */ (0, N.jsx)(
      ra,
      {
        "data-f": `tree${a.id}`,
        "aria-describedby": `about-${a.id}`,
        checked: l.has(a.id),
        disabled: t.down || Y.ui.sure === e || n,
        onChange: (i) => Y.tick(e, a, i),
        children: /* @__PURE__ */ (0, N.jsx)("b", { children: a.name })
      }
    ),
    u
  ] });
}
function XT({ context: t, project: e, going: a }) {
  let l = a.length === 1, n = a.filter((o) => o.branch_goes), u = a.some((o) => o.origin_goes), i = n.length ? ` ${l ? "Its branch goes" : n.length < a.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, N.jsxs)(ma, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, N.jsxs)("p", { children: [
      /* @__PURE__ */ (0, N.jsx)("b", { children: `Delete ${l ? "this folder" : `these ${a.length} folders`} for good? ` }),
      `${a.map((o) => o.name).join(", ")}, with all that's in ${l ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, N.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, N.jsx)(_, { "data-f": "nevermind", onClick: () => {
        Y.ui.sure = "", t.draw(), Y.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, N.jsx)(_, { "data-f": "clearsure", disabled: t.down, onClick: () => Y.clear(e, a.map((o) => o.id)), children: l ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function VT({ context: t, project: e, trees: a, looking: l, clearing: n, came: u, ticked: i }) {
  let o = u && /* @__PURE__ */ (0, N.jsx)("ul", { className: "bullets", children: u.map((h) => /* @__PURE__ */ (0, N.jsx)("li", { children: h }, h)) });
  if (n) return Bs(`Clearing ${Vn(n, "worktree")}. ae looks at each again first.`);
  if (!a) return /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
    o,
    Bs("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let c = l ? Bs("Looking again.") : /* @__PURE__ */ (0, N.jsx)("p", { children: /* @__PURE__ */ (0, N.jsx)(bt, { "data-f": "treesagain", disabled: t.down, onClick: () => Y.lookAgain(e), children: "Look again" }) });
  if (a.wrong) return /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, N.jsx)("p", { children: `They couldn't be looked at. ${a.wrong}` }),
    c
  ] });
  let { worktrees: s, problems: f } = a, m = s.filter((h) => !h.why), d = s.filter((h) => h.why), p = s.reduce((h, r) => h + r.size, 0), b = s.every((h) => h.whole), w = m.filter((h) => i.has(h.id)), R = (h) => /* @__PURE__ */ (0, N.jsx)(QT, { context: t, project: e, one: h, on: i, looking: l }, h.id);
  return /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, N.jsx)("p", { children: s.length ? /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
      /* @__PURE__ */ (0, N.jsx)("b", { children: Vn(s.length, "worktree") }),
      `, ${BT(p, b)}${b || p >= 1e6 ? " together" : ""}. ${m.length ? `${m.length} can go.` : "None can go now."}`
    ] }) : f.length ? "ae could look at none of them." : "There are none of this project in your projects folder." }),
    s.length + f.length > 0 && c,
    f.length > 0 && /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
      /* @__PURE__ */ (0, N.jsx)("h3", { className: "sub", children: "ae couldn't look at these" }),
      /* @__PURE__ */ (0, N.jsx)("ul", { className: "removable", children: f.map((h) => /* @__PURE__ */ (0, N.jsxs)("li", { children: [
        /* @__PURE__ */ (0, N.jsx)("b", { children: h.name }),
        /* @__PURE__ */ (0, N.jsx)("small", { children: h.why })
      ] }, h.name)) })
    ] }),
    m.length > 0 && /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
      /* @__PURE__ */ (0, N.jsx)("ul", { className: "removable", children: m.map(R) }),
      Y.ui.sure === e && w.length ? /* @__PURE__ */ (0, N.jsx)(XT, { context: t, project: e, going: w }) : /* @__PURE__ */ (0, N.jsx)("p", { children: /* @__PURE__ */ (0, N.jsx)(_, { "data-f": "cleartrees", disabled: t.down || !w.length || l, onClick: () => {
        Y.ui.sure = e, t.draw(), Y.focus("nevermind");
      }, children: w.length ? `Clear the ${w.length} ticked` : "Nothing is ticked" }) }),
      on("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    d.length > 0 && /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
      /* @__PURE__ */ (0, N.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, N.jsx)("ul", { className: "removable", children: d.map(R) })
    ] })
  ] });
}
function g1({ context: t, at: e, back: a }) {
  let l = t.kept.projects.get(e.project), n = [...t.kept.projects.values()].filter((m) => Y.withRepo(m) || m.id === e.project), u = l && Um[e.open] ? e.open : "";
  l && queueMicrotask(() => Y.wanted(e.project, !0));
  let i = e.project ? h1(e.project) : "#health", o = () => Ka(t, i);
  u !== "trees" && (Y.ui.sure = "");
  let c = (0, Us.useRef)(null);
  (0, Us.useEffect)(() => {
    if (!l) return;
    let m = c.current;
    c.current = { project: e.project, part: u }, !u && !m?.part && m?.project !== e.project && document.querySelector(`#screens [data-row="${e.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [e.project, u, !!l]);
  let s = u && Y.of(e.project), f = null;
  if (u) {
    let { all: m } = s, d = u === "trees" ? /* @__PURE__ */ (0, N.jsx)(VT, { context: t, project: e.project, ...s }) : t.down && (!m || m.wrong) ? on("ae isn't running.") : m ? m.wrong ? /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
      /* @__PURE__ */ (0, N.jsx)("p", { children: `It couldn't be worked out. ${m.wrong}` }),
      /* @__PURE__ */ (0, N.jsx)(_, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => Y.again(e.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, N.jsx)(YT, { context: t, project: e.project, all: m, typed: s.typed }) : /* @__PURE__ */ (0, N.jsx)(GT, { all: m }) : Bs("Working it out.");
    f = /* @__PURE__ */ (0, N.jsxs)(ge, { title: Um[u], aside: l.name, onClose: o, children: [
      t.hinted && /* @__PURE__ */ (0, N.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      d
    ] }, `${e.project}/${u}`);
  }
  return /* @__PURE__ */ (0, N.jsxs)(
    We,
    {
      name: "health",
      side: ye,
      bar: $a,
      kind: "health",
      usual: "half",
      banner: ha(t),
      opened: f,
      head: /* @__PURE__ */ (0, N.jsxs)(N.Fragment, { children: [
        /* @__PURE__ */ (0, N.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, N.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !l && e.project && t.ready && on("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, N.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((m) => {
          let d = Y.of(m.id);
          return /* @__PURE__ */ (0, N.jsx)(ke, { title: m.name, children: Object.entries(Um).map(([p, b]) => {
            let w = qT[p](d, t.down);
            return /* @__PURE__ */ (0, N.jsx)(
              xe,
              {
                id: `${m.id}/${p}`,
                name: b,
                why: w.why,
                tone: w.tone || "muted",
                mark: w.mark,
                "data-f": `health:${m.id}:${p}`,
                current: m.id === e.project && p === u,
                onOpen: () => nn(t, i, h1(m.id, p))
              },
              p
            );
          }) }, m.id);
        })
      ]
    }
  );
}

// screens/new.jsx
import * as N1 from "../../api.js";
import { draft as Ca, drafts as be, say as S1 } from "../../kit.js";
import { route as ZT } from "../chat-rules.js";
import { talk as $T } from "../now-rules.js";
var $ = O(U(), 1), No = "new", Hs = "new:where", bo = "new:tries", Iu = "new:for", Hm = "new:mode", sn = {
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
}, KT = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], Oa = !1, cn = "", So = !1, fn = "", wo = "", xm = !1;
async function w1(t, e, a, l, n) {
  Oa = !0, t.draw();
  let u = JSON.stringify(l), i = be[bo]?.[u] || crypto.randomUUID();
  Ca(bo, { ...be[bo], [u]: i });
  let o, c = await t.tell(async () => {
    o = await N1.post(e, { ...a, once: i }), t.merge({ conversations: [o] });
  });
  if (Oa = !1, c) {
    let { [u]: s, ...f } = be[bo] || {};
    Ca(bo, Object.keys(f).length ? f : ""), n();
  }
  t.draw(), c && ZT(location.hash).view === "new" && (location.hash = $T(o.id));
}
var T1 = (t) => t.kept.projects.has(be[Hs]) ? be[Hs] : [...t.kept.projects.keys()][0] || "";
async function y1(t) {
  let e = String(be[No] || "").trim(), a = T1(t);
  if (!(Oa || !a)) {
    if (wo = "words", So = !e, So) {
      t.draw(), S1("There's nothing in it yet."), qm();
      return;
    }
    Ca(Hs, a), await w1(t, "start_chat", { project: a, words: e }, [a, e], () => Ca(No, ""));
  }
}
async function b1(t, e) {
  let a = String(be[sn[e].words] || "").trim() || sn[e].otherwise || "", l = t.kept.projects.has(be[Iu]) ? be[Iu] : "", n = e === "bug" && be[Hm] || "prove";
  if (!Oa) {
    if (wo = e, fn = !l && "Choose a project." || !a && sn[e].none || "", fn) {
      t.draw(), S1(fn), document.getElementById(`new-${l ? "what" : "project"}-${e}`)?.focus();
      return;
    }
    await w1(t, "start_flow", { project: l, kind: e, words: a, mode: n }, e === "bug" ? [e, n, l, a] : [e, l, a], () => {
      Ca(sn[e].words, ""), Ca(Iu, ""), cn = "";
    });
  }
}
function JT({ context: t, kind: e, told: a }) {
  let l = sn[e], n = be[Hm] || "prove", u = t.kept.projects.has(be[Iu]) ? be[Iu] : "", i = (o, c, s) => /* @__PURE__ */ (0, $.jsx)(ra, { radio: !0, name: "new-mode", value: o, hint: s, checked: n === o, disabled: Oa, onChange: () => {
    Ca(Hm, o), t.draw();
  }, children: c });
  return /* @__PURE__ */ (0, $.jsxs)("form", { className: "setup", onSubmit: (o) => {
    o.preventDefault(), b1(t, e);
  }, children: [
    /* @__PURE__ */ (0, $.jsx)("label", { htmlFor: `new-project-${e}`, children: "Project" }),
    /* @__PURE__ */ (0, $.jsxs)("select", { className: "field", id: `new-project-${e}`, value: u, disabled: Oa, onChange: (o) => {
      Ca(Iu, o.target.value), fn = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, $.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((o) => /* @__PURE__ */ (0, $.jsx)("option", { value: o.id, children: o.name }, o.id))
    ] }),
    /* @__PURE__ */ (0, $.jsx)("label", { htmlFor: `new-what-${e}`, children: l.ask }),
    /* @__PURE__ */ (0, $.jsx)(
      fo,
      {
        rows: 2,
        id: `new-what-${e}`,
        placeholder: l.hint,
        value: be[l.words] || "",
        readOnly: Oa,
        onChange: (o) => {
          Ca(l.words, o), fn = "", t.draw();
        },
        onKeyDown: (o) => {
          o.key !== "Enter" || o.shiftKey || o.nativeEvent?.isComposing || yl() || (o.preventDefault(), o.repeat || b1(t, e));
        }
      }
    ),
    e === "bug" && /* @__PURE__ */ (0, $.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, $.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, $.jsx)("p", { className: "muted", children: `Steps: ${l.steps}.` }),
    a && /* @__PURE__ */ (0, $.jsx)("p", { className: "trouble", role: "alert", children: a }),
    /* @__PURE__ */ (0, $.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, $.jsx)(_, { type: "submit", variant: "go", "aria-disabled": Oa, children: "Start" }) })
  ] });
}
function E1({ context: t, back: e }) {
  let a = [...t.kept.projects.values()], l = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!cn && wo === cn, u = So && "There's nothing in it yet." || (n ? "" : l), i = /* @__PURE__ */ (0, $.jsx)(ge, { title: "Flows", children: KT.map(([o, c]) => /* @__PURE__ */ (0, $.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, $.jsx)("h2", { children: o }),
    /* @__PURE__ */ (0, $.jsx)("div", { children: c.length ? c.map(([s, f, m]) => /* @__PURE__ */ (0, $.jsxs)("div", { children: [
      /* @__PURE__ */ (0, $.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${s}`,
          disabled: !(s in sn) || !a.length,
          "aria-expanded": s in sn ? cn === s : void 0,
          onClick: () => {
            cn = cn === s ? "" : s, fn = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, $.jsxs)("b", { children: [
              f,
              !(s in sn) && /* @__PURE__ */ (0, $.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, $.jsx)("span", { children: m })
          ]
        }
      ),
      cn === s && /* @__PURE__ */ (0, $.jsx)(JT, { context: t, kind: s, told: wo === s ? fn || (n ? l : "") : "" })
    ] }, s)) : /* @__PURE__ */ (0, $.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, o)) });
  return /* @__PURE__ */ (0, $.jsxs)(
    mo,
    {
      name: "new",
      side: ye,
      title: "New",
      kind: "writeup",
      onBack: e,
      banner: ha(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: xm,
      onTurn: (o) => {
        xm = o, t.draw();
      },
      below: ({ size: o }) => /* @__PURE__ */ (0, $.jsxs)($.Fragment, { children: [
        o === "full" && (t.now ? u : l) && /* @__PURE__ */ (0, $.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : l }),
        t.now && (a.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, $.jsx)("div", { onSubmit: () => {
            String(be[No] || "").trim() || y1(t);
          }, children: /* @__PURE__ */ (0, $.jsx)(
            om,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: be[No] || "",
              disabled: Oa,
              onChange: (c) => {
                Oa || (Ca(No, c), So = !1, t.draw());
              },
              onSend: () => y1(t),
              to: /* @__PURE__ */ (0, $.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: T1(t), disabled: Oa, onChange: (c) => {
                Ca(Hs, c.target.value), t.draw();
              }, children: a.map((c) => /* @__PURE__ */ (0, $.jsx)("option", { value: c.id, children: c.name }, c.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, $.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, $.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, $.jsx)(_, { onClick: () => t.newProject(), children: "New project" })
        ] }))
      ] }),
      children: [
        /* @__PURE__ */ (0, $.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, $.jsx)("p", { className: "trouble", children: l }),
        /* @__PURE__ */ (0, $.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, $.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        u && /* @__PURE__ */ (0, $.jsx)("p", { className: "trouble", role: "alert", children: u })
      ]
    }
  );
}
function z1() {
  cn = "", So = !1, xm = !1, fn = wo = "";
}
var qm = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var K1 = O(jt(), 1);
import { talk as v2 } from "../lead-chat.js";
import * as hn from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as i2 } from "../design.js";
import { clock as o2 } from "../../kit.js";
import { talk as U1 } from "../lead-chat.js";
import { talk as H1 } from "../now-rules.js";
import * as Ut from "../live-rules.js";

// screens/plan/store.js
var Vm = {};
Eb(Vm, {
  address: () => Pu,
  answer: () => Lt,
  ctx: () => $t,
  draw: () => J,
  everyList: () => Eo,
  forget: () => Ym,
  jot: () => Qm,
  jotted: () => Xm,
  listOf: () => ai,
  move: () => Ct,
  on: () => Ie,
  pause: () => ti,
  pick: () => qs,
  send: () => Nt,
  show: () => Gm,
  shut: () => wl,
  stale: () => dn,
  step: () => zo,
  targets: () => Ja,
  toggle: () => Zn,
  ui: () => E,
  where: () => ei
});
import * as rn from "../../api.js";
import { say as FT } from "../../kit.js";
var IT = 3e4, PT = 3e3, _a = /* @__PURE__ */ new Map(), jm = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = jm(), xs = /* @__PURE__ */ new Map(), Ie = "", $t = null, Lm = !1, To = 0, J = () => $t.draw(), Lt = () => _a.get(Ie)?.answer || null, Pu = (t, e) => `#plan/${encodeURIComponent(t)}${e ? `/${encodeURIComponent(e)}` : ""}`;
async function t2(t) {
  _a.set(t, { ..._a.get(t), asked: Date.now() });
  try {
    let e = await rn.get("live", { project: t });
    _a.get(t).asked !== -1 && _a.set(t, { asked: Date.now(), answer: e });
  } catch (e) {
    e instanceof rn.Down || _a.set(t, { asked: Date.now(), answer: { ..._a.get(t).answer || { builds: null }, problem: e.message } });
  }
  J();
}
function dn(t) {
  let e = _a.get(t);
  e && _a.set(t, { ...e, asked: 0 });
}
function Ym() {
  E = jm(), Ie = "", clearTimeout(To), To = 0;
}
function Gm(t, e, a = "") {
  $t = t, e !== Ie && (E = jm(), Ie = e), a !== E.open && (E.open = a, E.edit = null);
  let l = _a.get(e);
  !$t.down && $t.ready && (!l || Date.now() - l.asked >= IT) && t2(e);
  let n = Lt(), u = (i) => i === "looking" || i === "planning";
  !To && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (To = setTimeout(() => {
    To = 0, dn(e), J();
  }, PT));
}
function Zn(t) {
  E.open === t ? wl() : nn($t, Pu(Ie), Pu(Ie, t));
}
var wl = () => Ka($t, Pu(Ie));
function Qm(t) {
  return xs.has(t) || xs.set(t, { title: "", label: "" }), xs.get(t);
}
var Xm = (t) => xs.set(t, { title: "", label: "" });
async function Nt(t, e) {
  if (Lm) return !1;
  Lm = !0;
  let a = Ie, l = !1;
  try {
    let n = await rn.post(t, { project: a, ...e });
    _a.set(a, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? e.to : "" }, l = !0;
  } catch (n) {
    E.receipt = { words: n instanceof rn.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? e.press : "" }, dn(a);
  }
  return Lm = !1, FT(E.receipt.words), J(), l;
}
async function Ct(t, e, a = {}) {
  await Nt("live_move", { tickets: t, to: e, ...a }) && (E.picked.clear(), t.includes(E.open) ? wl() : J());
}
var ti = async (t, e) => {
  try {
    await rn.post(e ? "resume" : "pause", t);
  } catch (a) {
    E.receipt = { words: a.message, bad: !0 };
  }
  dn(Ie), J();
}, k1 = () => Lt().running || [], Eo = () => [...k1().map((t) => [t.id, t.tickets]), ...Lt().builds.map((t) => [t.id, t.tickets]), ["backlog", Lt().backlog]], Ja = () => [...k1(), ...Lt().builds], ei = (t) => Eo().find(([, e]) => e.some((a) => a.id === t))?.[0], ai = (t) => Eo().find(([e]) => e === t)?.[1] || [];
function zo(t, e) {
  let a = ei(t), l = ai(a), n = l.findIndex((o) => o.id === t), u = n + e;
  if (u < 0 || u >= l.length) return;
  let i = l[e < 0 ? u : u + 1]?.id;
  Ct([t], a, i ? { before: i } : {});
}
function qs(t, e) {
  e ? E.picked.add(t) : E.picked.delete(t), J();
}

// screens/plan/parts.jsx
var li = O(U(), 1);
function mn(t, e, a, l) {
  let n = a.filter(Boolean).map(([u, i, o]) => ({ label: u, "data-f": o, run: () => {
    i(), J();
  } }));
  return l ? /* @__PURE__ */ (0, li.jsxs)(Fe, { label: e, items: n, className: "btn", "data-f": t, children: [
    l,
    /* @__PURE__ */ (0, li.jsx)(pe, {})
  ] }) : /* @__PURE__ */ (0, li.jsx)(Fe, { label: e, items: n, "data-f": t });
}
var Wa = ({ into: t, name: e, f: a, rows: l, onWords: n, ...u }) => /* @__PURE__ */ (0, li.jsx)(fo, { rows: l, "data-f": a, value: t[e], onChange: (i) => {
  t[e] = i, n ? n() : J();
}, ...u }), Zm = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as Tl from "../live-rules.js";
var q = O(U(), 1), e2 = (t) => (e) => {
  e.dataTransfer.setData("text/plain", `ticket:${t}`), e.dataTransfer.effectAllowed = "move";
}, Km = (t) => {
  let [e, a] = String(t.dataTransfer.getData("text/plain")).split(":");
  return e === "ticket" ? a : "";
}, O1 = (t) => t?.querySelectorAll(".grip").forEach((e) => e.setAttribute("draggable", "true")), $m = (t, e) => t.currentTarget.parentNode.classList[e ? "add" : "remove"]("drop-here"), C1 = (t) => ({ picked: E.picked.has(t.id), onPick: (e) => qs(t.id, e), pickLabel: `Select ${t.title}` });
function _1({ t, list: e }) {
  let a = e === "backlog" ? null : Lt().builds.find((u) => u.id === e), l = [...Ja().map((u) => [u.name, () => Ct([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => Ct([t.id], "new"), `add:${t.id}:new`]], n = !a && !E.selecting && !t.minutes && (Ja().length ? mn(`add:${t.id}`, `Add ${t.title} to a build`, l, "Add to\u2026") : /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `start:${t.id}`, onClick: () => Ct([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, q.jsx)(
    xe,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, q.jsx)(fa, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [Tl.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? Tl.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && C1(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? qs(t.id, !E.picked.has(t.id)) : Zn(t.id);
      },
      draggable: !0,
      onDragStart: e2(t.id),
      onDragOver: (u) => {
        u.preventDefault(), $m(u, !0);
      },
      onDragLeave: (u) => $m(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), $m(u, !1);
        let i = Km(u);
        i && i !== t.id && Ct([i], e, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), zo(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var a2 = { merged: /* @__PURE__ */ (0, q.jsx)(fa, { state: "done" }), building: /* @__PURE__ */ (0, q.jsx)(Ta, {}), held: /* @__PURE__ */ (0, q.jsx)(Ea, {}) };
function A1({ t, b: e }) {
  return /* @__PURE__ */ (0, q.jsx)(
    xe,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, q.jsx)(fa, { state: "paused" }) : a2[t.state] || /* @__PURE__ */ (0, q.jsx)(fa, { state: "todo" }),
      why: [Tl.state(t, e), Tl.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && Zn(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && C1(t),
      current: E.open === t.id,
      onOpen: () => Zn(t.id)
    }
  );
}
var M1 = ({ t }) => !t.tried && /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `right:${t.id}`, onClick: () => Nt("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `wrong:${t.id}`, onClick: () => Nt("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), D1 = (t) => (e, a, l) => () => {
  E.edit = { ticket: t.id, mode: e, name: a, text: l, was: { title: t.title, text: t.text } }, J();
}, B1 = (t) => Object.entries(Tl.LABELS).filter(([e]) => e !== t.type).map(([e, a]) => [`Label: ${a}`, () => Nt("live_edit", { ticket: t.id, label: e }), `lb:${e}`]);
function l2(t, e, a) {
  let l = ai(e), n = l.findIndex((f) => f.id === t.id), u = a ? l.slice(n).map((f) => f.id) : [], i = Ja().filter((f) => f.id !== e), o = a && Lt().builds.at(-1) === a, c = [
    ...i.map((f) => [f.name, () => Ct([t.id], f.id), `to:${f.id}`]),
    a && o && l.length > 1 && ["A follow-up build", () => Ct([t.id], "new", { after: e }), "tonext"],
    !a && ["A new build", () => Ct([t.id], "new"), "tonew"],
    a && ["Backlog", () => Ct([t.id], "backlog", { top: !0 }), "toback"]
  ], s = D1(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => Ct([t.id], e, { top: !0 }), "top"],
      n > 0 && ["Move up", () => zo(t.id, -1), "up"],
      n < l.length - 1 && ["Move down", () => zo(t.id, 1), "down"],
      ["Split in two", s("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      a && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => Ct(u, "new", { after: e }), "here"],
      ...B1(t),
      ["Drop", () => Nt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `editw:${t.id}`, onClick: s("edit", t.title, t.text), children: "Edit" }),
      mn(`v:${t.id}`, `Move ${t.title}`, c, a ? "Move" : "Add to")
    ] })
  };
}
function n2(t, e) {
  let a = D1(t), l = t.held && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      l,
      /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, q.jsx)(M1, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
        l,
        /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => ti({ task: t.task }, t.paused), "pause"],
        ["Edit words", a("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `stop:${t.id}`, onClick: () => Nt("live_stop", { build: e.id, ticket: t.id }), children: `Stop and move to ${e.follow}` })
    };
  let n = [
    ...Ja().filter((o) => o.id !== e.id).map((o) => [o.name, () => Ct([t.id], o.id), `to:${o.id}`]),
    ["A follow-up build", () => Ct([t.id], "new", { after: e.id }), "tonext"],
    ["Backlog", () => Ct([t.id], "backlog", { top: !0 }), "toback"]
  ], u = e.tickets.findIndex((o) => o.id === t.id), i = e.tickets.slice(u).filter((o) => ["waiting", "new", "held"].includes(o.state)).map((o) => o.id);
  return {
    words: l,
    more: [
      ["Split in two", a("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => Ct(i, "new", { after: e.id }), "here"],
      ...B1(t),
      ["Drop", () => Nt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `editw:${t.id}`, onClick: a("edit", t.title, t.text), children: "Edit" }),
      mn(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function Jm(t) {
  let e = Lt();
  for (let l of e.running || []) {
    let n = l.tickets.find((u) => u.id === t);
    if (n) return { t: n, running: l, where: l.name };
  }
  for (let l of e.builds) {
    let n = l.tickets.find((u) => u.id === t);
    if (n) return { t: n, build: l, key: l.id, where: l.name };
  }
  let a = e.backlog.find((l) => l.id === t);
  if (a) return { t: a, key: "backlog", where: "Backlog" };
  for (let l of e.finished || []) {
    let n = l.tickets.find((u) => u.id === t);
    if (n) return { t: n, finished: l, where: l.name };
  }
  return null;
}
function R1({ found: t, project: e, talk: a }) {
  let { t: l, running: n, build: u, key: i, finished: o } = t, c = E.edit?.ticket === l.id, s = o ? { words: /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: Tl.state({ ...l, state: "merged" }, o) }), more: [], acts: l.tried ? null : /* @__PURE__ */ (0, q.jsx)(M1, { t: l }) } : n ? n2(l, n) : l2(l, i, u);
  return /* @__PURE__ */ (0, q.jsx)(
    ge,
    {
      title: l.title,
      onClose: wl,
      actions: !c && s.more.some(Boolean) ? mn(`m:${l.id}`, `More for ${l.title}`, s.more) : null,
      foot: !c && /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
        s.acts,
        /* @__PURE__ */ (0, q.jsx)(_, { variant: "quiet", "data-f": "talkpane", onClick: a, children: "Talk to the lead" })
      ] }),
      children: /* @__PURE__ */ (0, q.jsxs)("div", { className: "reading", children: [
        /* @__PURE__ */ (0, q.jsxs)("p", { className: "meta", children: [
          e,
          " \xB7 ",
          t.where
        ] }),
        c ? /* @__PURE__ */ (0, q.jsx)(u2, { t: l }) : /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
          /* @__PURE__ */ (0, q.jsx)("p", { children: l.text || "No words yet." }),
          s.words
        ] })
      ] })
    }
  );
}
function u2({ t }) {
  let e = E.edit.mode === "split", a = E.edit;
  return /* @__PURE__ */ (0, q.jsxs)("form", { className: "lp-more", onSubmit: async (n) => {
    n.preventDefault();
    let u = a.name.trim(), i = a.text.trim();
    if (!u || e && !i) {
      E.receipt = { words: e ? "Both parts need a title." : "A ticket needs a title.", bad: !0 }, J();
      return;
    }
    let o = e ? null : { ...u !== a.was.title && { title: u }, ...i !== a.was.text.trim() && { text: i } };
    if (o && !Object.keys(o).length) {
      E.edit = null, J();
      return;
    }
    await Nt(e ? "live_split" : "live_edit", { ticket: t.id, ...e ? { first: u, second: i } : o }) && (E.edit = null, J());
  }, children: [
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "First part" : "Title" }),
      /* @__PURE__ */ (0, q.jsx)(Wa, { into: a, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, q.jsx)(Wa, { into: a, name: "text", f: "edit:text", rows: e ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, q.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": "editok", variant: "go", type: "submit", children: e ? "Split" : "Save" }),
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, J();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var T = O(U(), 1);
function Wm({ tickets: t, list: e, none: a }) {
  return /* @__PURE__ */ (0, T.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      ref: O1,
      onDragOver: (l) => l.preventDefault(),
      onDragStart: (l) => {
        if (!l.target.classList?.contains("grip")) return;
        let n = l.target.closest("[data-row]");
        l.dataTransfer.setData("text/plain", `ticket:${n.dataset.row}`), l.dataTransfer.effectAllowed = "move", l.dataTransfer.setDragImage?.(n, 0, 0);
      },
      onDrop: (l) => {
        l.preventDefault();
        let n = Km(l), u = l.target.closest?.("[data-row]")?.dataset.row;
        n && n !== u && Ct([n], e, u ? { before: u } : {});
      },
      children: t.length ? t.map((l) => /* @__PURE__ */ (0, T.jsx)(_1, { t: l, list: e }, l.id)) : /* @__PURE__ */ (0, T.jsx)("li", { className: "muted", children: a })
    }
  );
}
var ko = () => {
  E.panel = null, J();
}, x1 = (t) => /* @__PURE__ */ (0, T.jsx)(_, { "data-f": t, variant: "quiet", onClick: ko, children: "Keep it as it is" }), q1 = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([e, a]) => /* @__PURE__ */ (0, T.jsx)(ra, { radio: !0, name: "lp-to", "data-f": `to:${e}`, checked: E.panel.to === e, onChange: () => {
  E.panel.to = e, J();
}, children: a }, e));
function c2({ b: t }) {
  let e = E.panel, a = Ut.plural(t.tickets.length);
  return /* @__PURE__ */ (0, T.jsxs)(ma, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: `Nothing has merged. ${a} not started.` }),
    /* @__PURE__ */ (0, T.jsxs)("div", { children: [
      /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: `What's left, ${a}, goes` }),
      q1("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await Nt("live_cancel", { build: t.id, to: e.to }) && ko();
      }, children: "Cancel the build" }),
      x1("keepit")
    ] })
  ] });
}
function s2({ b: t }) {
  let e = E.panel, a = (i) => t.tickets.filter((o) => o.state === i).length, l = a("merged"), n = a("building"), u = t.tickets.length - l - n;
  return /* @__PURE__ */ (0, T.jsxs)(ma, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: l ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: [l ? `${Ut.plural(l)} merged, and stay merged.` : "Nothing has merged.", n ? `${Ut.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${Ut.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, T.jsxs)("div", { children: [
      /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: `What's left, ${Ut.plural(n + u)}, goes` }),
      q1(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await Nt("live_finish", { build: t.id, to: e.to }) && ko();
      }, children: l ? "Finish here" : "Cancel the build" }),
      x1("keepit")
    ] })
  ] });
}
function f2({ b: t }) {
  let e = E.edit;
  return /* @__PURE__ */ (0, T.jsxs)(ma, { onSubmit: async (a) => {
    a.preventDefault(), await Nt("live_rename", { build: t.id, name: e.name, outcome: e.outcome }) && (E.edit = null, J());
  }, children: [
    /* @__PURE__ */ (0, T.jsx)(Wa, { into: e, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, T.jsx)(Wa, { into: e, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, J();
      }, children: "Not now" })
    ] })
  ] });
}
function L1({ b: t }) {
  let e = Lt().backlog, a = t.review ? t.review.look : t.look;
  if (!e.length || a === "looking" || a === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, T.jsx)(bt, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, J();
  }, children: "+ Add from the backlog" }) });
  let l = E.picking.ids;
  return /* @__PURE__ */ (0, T.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, T.jsx)("ul", { children: e.map((n) => /* @__PURE__ */ (0, T.jsx)("li", { children: /* @__PURE__ */ (0, T.jsxs)(ra, { "data-f": `p:${n.id}`, checked: l.has(n.id), onChange: (u) => {
      u ? l.add(n.id) : l.delete(n.id), J();
    }, children: [
      /* @__PURE__ */ (0, T.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, T.jsxs)("span", { className: "muted", children: [
        " ",
        Ut.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = e.filter((u) => l.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? Ct(n, t.id) : J();
      }, children: l.size ? `Add ${l.size}` : "Add" }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, J();
      }, children: "Not now" })
    ] })
  ] });
}
function j1(t, e) {
  let a = !e && !Lt().running?.length, l = () => Nt("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `start:${t.id}`, variant: a ? "needs" : void 0, onClick: () => Nt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: l, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `plan:${t.id}`, variant: "needs", onClick: l, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `retry:${t.id}`, onClick: l, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", J(), Zm(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function Y1({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, T.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (e) => {
    e.preventDefault();
    let a = E.words.trim();
    if (!a) {
      Zm(`reply:${t.id}`)?.focus();
      return;
    }
    await Nt("live_answer", { build: t.id, words: a }) && (E.answering = null, E.words = "", J());
  }, children: [
    /* @__PURE__ */ (0, T.jsx)(Wa, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var G1 = (t) => () => {
  let e = $t.kept.design_sets.get(t.design.set);
  e && i2(e, t.design.key);
}, Q1 = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], r2 = (t, e) => /* @__PURE__ */ (0, T.jsx)(bt, { "data-f": e, onClick: () => {
  location.hash = H1(t);
}, children: "Open its chat" }), d2 = "The design is being changed. This build waits for your sign-off.", X1 = (t) => t.redesign && /* @__PURE__ */ (0, T.jsxs)("p", { className: "muted", children: [
  d2,
  " ",
  r2(t.design_chat, `signat:${t.id}`)
] });
function V1({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let e = Ja().filter((a) => a.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, T.jsxs)(ma, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: Ut.redesign(e) }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `redo:${t.id}`, onClick: async () => {
        await Nt("live_redesign", { build: t.id }) && ko();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: ko, children: "Keep the design" })
    ] })
  ] });
}
function m2({ b: t }) {
  if (!t.gone?.length) return null;
  let e = Ut.without(t), a = t.gone.length === 1 && Lt().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((o) => o.id === t.gone[0].id)), l = async (u) => {
    await Nt("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, J());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, T.jsxs)(ma, { children: [
    /* @__PURE__ */ (0, T.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, T.jsx)(Pt, {}),
      " ",
      e.asks
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: e.agreed }),
    t.without && /* @__PURE__ */ (0, T.jsxs)("p", { children: [
      /* @__PURE__ */ (0, T.jsx)("b", { children: "Recommended: change the outcome " }),
      `to \u201C${t.without.replace(/\.$/, "")}\u201D${a ? `, and build ${t.gone[0].title} next.` : "."}`
    ] }),
    n ? /* @__PURE__ */ (0, T.jsxs)("form", { onSubmit: (u) => {
      u.preventDefault(), l(n.outcome);
    }, children: [
      /* @__PURE__ */ (0, T.jsx)(Wa, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, J();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? l(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, J());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `putback:${t.id}`, onClick: () => Nt("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => U1(Ie, $t), children: "Talk about it" })
    ] })
  ] });
}
function h2({ b: t }) {
  if (!t.ask) return null;
  let e = t.tickets.filter((l) => l.state === "held"), a = Lt().builds[0];
  return /* @__PURE__ */ (0, T.jsxs)(ma, { children: [
    /* @__PURE__ */ (0, T.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, T.jsx)(Pt, {}),
      " ",
      `${t.name} takes ${Ut.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: `${Ut.plural(e.length)} more than you agreed to: ${e.map((l) => l.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => Nt("live_keep", { build: t.id }), children: `Keep, about ${Ut.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `putnext:${t.id}`, onClick: () => Ct(e.map((l) => l.id), a ? a.id : "new", a ? { top: !0 } : { after: t.id }), children: a ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => U1(Ie, $t), children: "Talk about it" })
    ] })
  ] });
}
var p2 = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, T.jsx)(Pt, {});
function Z1({ b: t, index: e }) {
  let a = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, T.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "section-head", children: [
      !a && /* @__PURE__ */ (0, T.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, T.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, T.jsx)(p2, { b: t }),
        " ",
        Ut.status(t, e, o2)
      ] }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, T.jsx)(bt, { "data-f": `design:${t.id}`, onClick: G1(t), children: "Design" }),
        !t.redesign && j1(t, e),
        mn(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          Q1(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    a ? /* @__PURE__ */ (0, T.jsx)(f2, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: Ut.reason(t) }),
    X1(t),
    /* @__PURE__ */ (0, T.jsx)(Y1, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(V1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, T.jsx)(c2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(Wm, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, T.jsx)(L1, { b: t })
  ] });
}
var Fm = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: () => Nt("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function $1({ b: t }) {
  let e = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, a = t.tickets.some((l) => l.state === "merged");
  return /* @__PURE__ */ (0, T.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, T.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, T.jsx)("span", { className: "lp-count", children: Ut.running(t) }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `restart:${t.id}`, onClick: () => Nt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        Fm(t) || ["question", "plan", "failed"].includes(e.look) && j1(e, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, T.jsx)(_, { "data-f": `pause:${t.id}`, onClick: () => ti({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        mn(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => ti({ stream: t.stream }, t.paused), `pause:${t.id}`],
          $t.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = H1($t.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", G1(t), `open:${t.id}`],
          Q1(t),
          [a ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    e.why && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: Ut.reason(e) }),
    X1(t),
    /* @__PURE__ */ (0, T.jsx)(Y1, { b: e }),
    /* @__PURE__ */ (0, T.jsx)(V1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, T.jsx)(s2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(m2, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, T.jsx)(h2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((l) => /* @__PURE__ */ (0, T.jsx)(A1, { t: l, b: t }, l.id)) }),
    /* @__PURE__ */ (0, T.jsx)(L1, { b: t })
  ] });
}

// screens/plan/screen.jsx
var B = O(U(), 1);
function g2({ project: t }) {
  let e = (0, K1.useReducer)((l) => l + 1, 0)[1], a = Qm(t);
  return /* @__PURE__ */ (0, B.jsxs)("form", { className: "lp-adder", onSubmit: async (l) => {
    l.preventDefault();
    let n = a.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await Nt("live_add", { title: n, ...a.label && { label: a.label } }) && (Xm(t), J());
  }, children: [
    /* @__PURE__ */ (0, B.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, B.jsx)(Wa, { into: a, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: e }),
      /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, B.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !a.title, children: Object.entries(hn.LABELS).map(([l, n]) => /* @__PURE__ */ (0, B.jsx)(_, { "data-f": `new:${l}`, "aria-pressed": a.label === l, onClick: () => {
      a.label = a.label === l ? "" : l, J();
    }, children: n }, l)) })
  ] });
}
function y2() {
  let t = Lt()?.builds ? Eo().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], e = t.map((n) => n.id), a = e.length ? ei(e[0]) : "", l = !a || a === "backlog" ? [] : ai(a).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, B.jsx)(bm, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
    /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "selnew", variant: "go", onClick: () => Ct(e, "new", a === "backlog" ? {} : { after: a }), children: a === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    Ja().filter((n) => e.some((u) => ei(u) !== n.id)).map((n) => /* @__PURE__ */ (0, B.jsx)(_, { "data-f": `sel-to:${n.id}`, onClick: () => Ct(e, n.id), children: `To ${n.name}` }, n.id)),
    e.some((n) => ei(n) !== "backlog") && /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "selback", onClick: () => Ct(e, "backlog", { top: !0 }), children: "To backlog" }),
    l.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, B.jsx)(bt, { "data-f": "selallnew", onClick: () => {
      l.forEach((n) => E.picked.add(n.id)), J();
    }, children: `Select all ${l.length} new features` }),
    /* @__PURE__ */ (0, B.jsx)(bt, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), J();
    }, children: "Clear" })
  ] }) });
}
function b2({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, B.jsx)("section", { className: "group", children: t.map((e) => /* @__PURE__ */ (0, B.jsxs)("div", { "data-build": e.id, children: [
    /* @__PURE__ */ (0, B.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${e.id}`, "aria-expanded": E.shown === e.id, onClick: () => {
      E.shown = E.shown === e.id ? "" : e.id, J();
    }, children: `${e.name}, finished. ${e.note}` }),
    E.shown === e.id && /* @__PURE__ */ (0, B.jsx)("ul", { children: e.tickets.map((a) => /* @__PURE__ */ (0, B.jsx)(xe, { id: a.id, name: a.title, "data-f": `t:${a.id}`, mark: /* @__PURE__ */ (0, B.jsx)(fa, { state: "done" }), why: hn.state({ ...a, state: "merged" }, e), tone: "muted", current: E.open === a.id, onOpen: () => Zn(a.id) }, a.id)) })
  ] }, e.id)) }) : null;
}
function N2() {
  let t = Lt(), e = t.running || [], a = t.finished || [];
  return !t.builds.length && !e.length && !t.backlog.length && !t.dropped.length && !a.length ? /* @__PURE__ */ (0, B.jsx)(ym, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
    e.map((l) => /* @__PURE__ */ (0, B.jsx)($1, { b: l }, `running-${l.id}`)),
    t.builds.map((l, n) => /* @__PURE__ */ (0, B.jsx)(Z1, { b: l, index: n }, `build-${l.id}`)),
    /* @__PURE__ */ (0, B.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, B.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, B.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, B.jsx)("span", { className: "lp-count", children: `${hn.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, B.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, B.jsx)(Wm, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, B.jsx)(b2, { done: a }, "finished"),
    t.dropped.length > 0 && /* @__PURE__ */ (0, B.jsxs)("section", { className: "group", children: [
      /* @__PURE__ */ (0, B.jsx)("button", { type: "button", className: "group-head", "data-f": "dropped", "aria-expanded": E.dropped, onClick: () => {
        E.dropped = !E.dropped, J();
      }, children: `Dropped, ${t.dropped.length}` }),
      E.dropped && /* @__PURE__ */ (0, B.jsx)("ul", { children: t.dropped.map((l) => /* @__PURE__ */ (0, B.jsxs)("li", { className: "lp-dropped", children: [
        /* @__PURE__ */ (0, B.jsx)("span", { children: l.title }),
        /* @__PURE__ */ (0, B.jsx)(bt, { "data-f": `back:${l.id}`, onClick: () => Nt("live_put_back", { ticket: l.id }), children: "Put back" })
      ] }, l.id)) })
    ] }, "dropped")
  ] });
}
function S2() {
  let t = Lt(), e = hn.waiting(t.builds, t.running || []);
  return e.length ? /* @__PURE__ */ (0, B.jsxs)(_, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % e.length, J(), document.getElementById("screens")?.querySelector(`[data-build="${e[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, B.jsx)(Pt, {}),
    ` ${e.length} ${e.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function w2({ project: t, name: e, needs: a }) {
  if (!yl()) return /* @__PURE__ */ (0, B.jsx)("h1", { children: e });
  let l = [...$t.kept.projects.values()].map((n) => ({
    label: n.name,
    href: Pu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: a(n.id) ? /* @__PURE__ */ (0, B.jsx)(Pt, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, B.jsx)("h1", { children: /* @__PURE__ */ (0, B.jsxs)(Fe, { label: `Project: ${e}`, items: l, className: "lp-pick", "data-f": "pick", children: [
    e,
    /* @__PURE__ */ (0, B.jsx)(pe, {})
  ] }) });
}
function J1({ project: t, needs: e }) {
  let a = $t.kept.projects.get(t)?.name || "", l = Lt(), n = E.receipt, u = !!l?.builds, i = () => v2(t, $t), o = u && E.open ? Jm(E.open) : null;
  return u && E.open && !o && queueMicrotask(() => {
    E.open && Lt()?.builds && !Jm(E.open) && wl();
  }), /* @__PURE__ */ (0, B.jsxs)(
    We,
    {
      name: `plan:${t}`,
      side: ye,
      bar: $a,
      kind: "ticket",
      head: /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
        /* @__PURE__ */ (0, B.jsx)(w2, { project: t, name: a, needs: e }),
        /* @__PURE__ */ (0, B.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, B.jsx)("span", { className: "spacer" }),
        u && (l.builds.length > 0 || l.backlog.length > 0) && /* @__PURE__ */ (0, B.jsx)(bt, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), J();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, B.jsx)(S2, {}),
        /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: yl() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: ($t.down || n) && /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
        ha($t),
        n && /* @__PURE__ */ (0, B.jsxs)(ho, { action: n.press ? /* @__PURE__ */ (0, B.jsx)(bt, { "data-f": "undo", onClick: () => Nt("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, B.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, B.jsx)("span", { children: n.words }),
          n.joined && Fm(l?.running?.find((c) => c.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, B.jsx)(y2, {}),
      opened: o ? /* @__PURE__ */ (0, B.jsx)(R1, { found: o, project: a, talk: i }, o.t.id) : null,
      children: [
        l?.problem && /* @__PURE__ */ (0, B.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, B.jsxs)("span", { children: [
          l.problem,
          " ",
          /* @__PURE__ */ (0, B.jsx)(bt, { "data-f": "again", onClick: () => {
            dn(t), J();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
          /* @__PURE__ */ (0, B.jsx)(g2, { project: t }),
          /* @__PURE__ */ (0, B.jsx)(N2, {})
        ] }) : !l && /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/settings/screen.jsx
import * as ih from "../alerts.js";
import * as j from "../settings.js";

// screens/settings/laptop.jsx
var I1 = O(jt(), 1);
import * as Ia from "../alerts.js";
import * as it from "../settings.js";
import * as Oo from "../setup.js";

// screens/settings/parts.jsx
import * as Bt from "../settings.js";
var nt = O(U(), 1), Im = (...t) => t.filter(Boolean).join(" "), Ls = () => /* @__PURE__ */ (0, nt.jsxs)("span", { className: "unsaved", children: [
  /* @__PURE__ */ (0, nt.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }),
  "not saved"
] }), $n = (t, e) => Bt.edits.get(t)?.[e] != null, Fa = (t, e) => $n(t, e) && /* @__PURE__ */ (0, nt.jsx)(Ls, {});
function El({ scope: t, field: e }) {
  let a = Bt.ui.wrong[t]?.[e];
  return a ? /* @__PURE__ */ (0, nt.jsx)("p", { className: "trouble", role: "alert", id: `why-${e}`, children: a }) : null;
}
var js = (t, e) => Bt.ui.wrong[t]?.[e] ? { "aria-invalid": "true", "aria-describedby": `why-${e}` } : {}, Ce = ({ title: t, id: e, children: a }) => /* @__PURE__ */ (0, nt.jsxs)("section", { className: "lp-part", id: e, children: [
  t && /* @__PURE__ */ (0, nt.jsx)("h3", { children: t }),
  a
] }), Kt = ({ children: t }) => /* @__PURE__ */ (0, nt.jsx)("p", { className: "hint", children: t }), Ys = ({ f: t, id: e, title: a, open: l, unsaved: n }) => /* @__PURE__ */ (0, nt.jsx)("h3", { children: /* @__PURE__ */ (0, nt.jsxs)("button", { type: "button", className: "fold-head", "data-f": t, "aria-expanded": l, onClick: () => Bt.fold(e, l), children: [
  a,
  n && /* @__PURE__ */ (0, nt.jsx)(Ls, {}),
  /* @__PURE__ */ (0, nt.jsx)(pe, {})
] }) }), T2 = (t) => Array.isArray(t) ? t.map((e, a) => e.code ? /* @__PURE__ */ (0, nt.jsx)("code", { children: e.code }, a) : e) : t, Gs = ({ field: t, about: e }) => e ? /* @__PURE__ */ (0, nt.jsx)("p", { className: "hint", id: `hint-${t}`, children: T2(e) }) : null;
function Pm({ context: t, scope: e, field: a, short: l, ...n }) {
  let u = Im(Bt.HINTS[a] && `hint-${a}`, Bt.ui.wrong[e]?.[a] && `why-${a}`);
  return /* @__PURE__ */ (0, nt.jsx)(
    "input",
    {
      type: "text",
      className: Im("field", l && "short"),
      autoComplete: "off",
      spellCheck: !1,
      "data-f": `${e}${a}`,
      placeholder: Bt.HINTS[a]?.[1],
      ...js(e, a),
      ...n,
      "aria-describedby": u || void 0,
      value: Bt.valueOf(e, a) ?? "",
      onChange: (i) => Bt.change(e, a, i.target.value),
      onKeyDown: (i) => {
        i.key === "Enter" && !t.down && (i.preventDefault(), Bt.enter(e, a));
      }
    }
  );
}
function ni({ context: t, scope: e, field: a, label: l, about: n = Bt.HINTS[a]?.[0], ...u }) {
  return /* @__PURE__ */ (0, nt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, nt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, nt.jsxs)("span", { className: "label", children: [
        l,
        Fa(e, a)
      ] }),
      /* @__PURE__ */ (0, nt.jsx)(Pm, { context: t, scope: e, field: a, ...u })
    ] }),
    /* @__PURE__ */ (0, nt.jsx)(El, { scope: e, field: a }),
    /* @__PURE__ */ (0, nt.jsx)(Gs, { field: a, about: n })
  ] });
}
function zl({ scope: t, field: e, label: a, options: l, about: n, now: u = Bt.valueOf(t, e), pick: i = (o) => Bt.change(t, e, o) }) {
  return /* @__PURE__ */ (0, nt.jsxs)("fieldset", { className: "set", ...js(t, e), children: [
    /* @__PURE__ */ (0, nt.jsxs)("legend", { className: "label", children: [
      a,
      Fa(t, e)
    ] }),
    /* @__PURE__ */ (0, nt.jsx)("div", { className: "segmented", children: l.map(([o, c, s]) => /* @__PURE__ */ (0, nt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, nt.jsx)("input", { type: "radio", name: `${t}${e}`, value: o, checked: o === u, disabled: !!s, "data-f": `${t}${e}${o}`, onChange: () => i(o) }),
      /* @__PURE__ */ (0, nt.jsx)("span", { children: c })
    ] }, o)) }),
    /* @__PURE__ */ (0, nt.jsx)(El, { scope: t, field: e }),
    [n].flat().filter(Boolean).map((o) => /* @__PURE__ */ (0, nt.jsx)(Kt, { children: o }, o))
  ] });
}
function Qs({ scope: t, field: e, options: a, className: l, ...n }) {
  return /* @__PURE__ */ (0, nt.jsx)("select", { className: Im("field", l), "data-f": `${t}${e}`, ...js(t, e), ...n, value: Bt.valueOf(t, e) ?? "", onChange: (u) => Bt.change(t, e, u.target.value), children: a.map(([u, i]) => /* @__PURE__ */ (0, nt.jsx)("option", { value: u, children: i }, u)) });
}
function Xs({ scope: t, field: e, label: a, about: l, off: n = !1 }) {
  let u = Bt.valueOf(t, e) === "yes" && !n;
  return /* @__PURE__ */ (0, nt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, nt.jsxs)(ra, { checked: u, disabled: n, "data-f": `${t}${e}`, hint: l, ...js(t, e), onChange: () => Bt.change(t, e, u ? "no" : "yes"), children: [
      a,
      Fa(t, e)
    ] }),
    /* @__PURE__ */ (0, nt.jsx)(El, { scope: t, field: e })
  ] });
}

// screens/settings/laptop.jsx
var A = O(U(), 1), { LAPTOP: St, WORK: W1, USUAL: E2 } = it;
function z2() {
  let { mode: t } = globalThis;
  return /* @__PURE__ */ (0, A.jsx)(Ce, { title: "How ae looks", children: /* @__PURE__ */ (0, A.jsx)(
    zl,
    {
      scope: "",
      field: "mode",
      label: "Light or dark",
      options: [["dark", "dark"], ["light", "light"], ["system", "like this computer"]],
      now: t.chosen,
      pick: (e) => t.choose(e),
      about: t.chosen === "system" ? `${t.now() === "light" ? "Light" : "Dark"} now, as this computer is. Counts at once.` : "Counts at once. Each browser keeps its own."
    }
  ) });
}
function k2() {
  let { on: t, shut: e, how: a, why: l, still: n, example: u, kinds: i } = Ia.shownNow();
  return /* @__PURE__ */ (0, A.jsxs)(Ce, { title: "Alerts", children: [
    /* @__PURE__ */ (0, A.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, A.jsx)("p", { className: "label", children: t ? "Alerts are on" : e ? /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
        /* @__PURE__ */ (0, A.jsx)("span", { className: "words-bad", children: "! " }),
        "Alerts are blocked"
      ] }) : "Alerts are off" }),
      /* @__PURE__ */ (0, A.jsx)(Kt, { children: l }),
      e && a === "denied" ? /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
        /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "alertscheck", onClick: Ia.check, children: "Check again" }),
        n && /* @__PURE__ */ (0, A.jsx)("p", { className: "hint", role: "status", children: "Checked just now: this browser still blocks them." })
      ] }) : a !== "none" && (t ? /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "alertsoff", onClick: Ia.turnOff, children: "Turn them off" }) : /* @__PURE__ */ (0, A.jsx)(_, { variant: "go", "data-f": "alertson", onClick: Ia.turnOn, children: "Turn them on" })),
      u && /* @__PURE__ */ (0, A.jsxs)("div", { className: "note-box", role: "status", children: [
        /* @__PURE__ */ (0, A.jsx)("small", { children: "How one looks, from your computer:" }),
        /* @__PURE__ */ (0, A.jsx)("b", { children: "Alerts are on" }),
        /* @__PURE__ */ (0, A.jsx)("span", { children: "This is how one looks." })
      ] })
    ] }),
    t && /* @__PURE__ */ (0, A.jsxs)("fieldset", { className: "set", children: [
      /* @__PURE__ */ (0, A.jsx)("legend", { className: "label", children: "Tell me when" }),
      i.map(({ id: o, name: c, about: s, checked: f }) => /* @__PURE__ */ (0, A.jsx)(ra, { checked: f, "data-f": `alert${o}`, hint: s, onChange: () => Ia.flip(o), children: c }, o)),
      /* @__PURE__ */ (0, A.jsx)(Kt, { children: "Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb." })
    ] }),
    /* @__PURE__ */ (0, A.jsx)(Kt, { children: "Saved at once, for this browser only." })
  ] });
}
var O2 = () => /* @__PURE__ */ (0, A.jsxs)("div", { className: "note-box", children: [
  /* @__PURE__ */ (0, A.jsxs)("p", { children: [
    /* @__PURE__ */ (0, A.jsx)("b", { children: Oo.CANT.title }),
    Oo.CANT.what
  ] }),
  /* @__PURE__ */ (0, A.jsxs)("details", { children: [
    /* @__PURE__ */ (0, A.jsx)("summary", { children: Oo.CANT.how }),
    /* @__PURE__ */ (0, A.jsx)("ol", { className: "numbered", children: Oo.CANT.steps.map((t) => /* @__PURE__ */ (0, A.jsx)("li", { children: t }, t)) })
  ] })
] });
function P1({ context: t }) {
  let { most: e, folder_note: a, screens_note: l } = it.told.get(St);
  return /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)(z2, {}),
    /* @__PURE__ */ (0, A.jsx)(k2, {}),
    /* @__PURE__ */ (0, A.jsxs)(Ce, { title: "This laptop", children: [
      /* @__PURE__ */ (0, A.jsx)(ni, { context: t, scope: St, field: "agents_at_once", label: "Agents at once", about: `Over all projects. ${e} at most.`, inputMode: "numeric", short: !0 }),
      /* @__PURE__ */ (0, A.jsx)(ni, { context: t, scope: St, field: "projects_folder", label: "Projects folder", about: `Where your repos are. A whole path, or one starting with ~.${a ? ` ${a}` : ""}` }),
      l && /* @__PURE__ */ (0, A.jsx)(O2, {})
    ] })
  ] });
}
function C2() {
  let t = !it.toolOf("codex")?.there, e = t ? "claude,codex" : it.valueOf(St, "reviewers"), a = it.valueOf(St, "review_out"), [l, n] = e.split(",").map(it.labelOf);
  return /* @__PURE__ */ (0, A.jsxs)(Ce, { title: "Reviews", children: [
    /* @__PURE__ */ (0, A.jsx)(zl, { scope: St, field: "reviewers", label: "Reviews by", now: e, options: [["codex,claude", t ? "Codex (not on this laptop)" : it.labelOf("codex"), t], ["claude,codex", it.labelOf("claude")]] }),
    /* @__PURE__ */ (0, A.jsx)(
      zl,
      {
        scope: St,
        field: "review_out",
        label: "When the reviewer is out of usage",
        options: [["next", "Use the next one", t], ["wait", "Wait for it", t]],
        about: t ? "Only Claude Code is here, so there is no one to wait for." : a === "wait" ? `Reviews wait for ${l}, then go on by themselves.` : `${n} reviews instead. Risky work waits for ${l}.`
      }
    )
  ] });
}
function F1(t, e, a, l) {
  let n = `${t.name}.${e}.${a}`, u = e === "reviews" ? "by level" : E2[t.name]?.[e]?.[a] || "its own", i = [.../* @__PURE__ */ new Set([...t[`${a}s`], it.told.get(St).values[n]])];
  return /* @__PURE__ */ (0, A.jsx)(
    Qs,
    {
      scope: St,
      field: n,
      options: i.map((o) => [o, o === "auto" ? `auto (${u})` : o]),
      "aria-label": `${t.label}, ${l}, ${a}`,
      className: $n(St, n) ? "edited" : ""
    }
  );
}
function _2() {
  return it.told.get(St).tools.filter((t) => t.there || t.name !== "codex").map((t) => {
    let e = W1.some(([a]) => (/* @__PURE__ */ new Set([...t.models, it.told.get(St).values[`${t.name}.${a}.model`]])).size > 1);
    return /* @__PURE__ */ (0, A.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, A.jsx)("h4", { className: "label", children: `${t.label}${t.there ? "" : " (not on this laptop)"}` }),
      /* @__PURE__ */ (0, A.jsxs)("div", { className: "matrix", children: [
        /* @__PURE__ */ (0, A.jsx)("span", { className: "col-head" }),
        /* @__PURE__ */ (0, A.jsx)("span", { className: "col-head", children: e && "model" }),
        /* @__PURE__ */ (0, A.jsx)("span", { className: "col-head", children: "effort" }),
        W1.map(([a, l, n]) => /* @__PURE__ */ (0, A.jsxs)(I1.Fragment, { children: [
          /* @__PURE__ */ (0, A.jsxs)("span", { className: "label", children: [
            l,
            Fa(St, `${t.name}.${a}.model`) || Fa(St, `${t.name}.${a}.effort`)
          ] }),
          e ? F1(t, a, "model", l) : /* @__PURE__ */ (0, A.jsx)("span", { className: "none" }),
          F1(t, a, "effort", l),
          ["model", "effort"].map((u) => it.ui.wrong[St]?.[`${t.name}.${a}.${u}`] && /* @__PURE__ */ (0, A.jsx)("div", { className: "under", children: /* @__PURE__ */ (0, A.jsx)(El, { scope: St, field: `${t.name}.${a}.${u}` }) }, u)),
          t.name === "claude" && /* @__PURE__ */ (0, A.jsx)("p", { className: "hint under", children: n })
        ] }, a))
      ] }),
      !e && /* @__PURE__ */ (0, A.jsx)(Kt, { children: `ae can't list ${t.label}'s models, so it picks its own.` })
    ] }, t.name);
  });
}
function A2() {
  return /* @__PURE__ */ (0, A.jsx)(Ce, { title: "Models and effort", children: it.chosenThemselves() ? /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)(_2, {}),
    /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "bylevel", onClick: it.byLevel, children: "Go back to by level" })
  ] }) : /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)("p", { children: "ae picks them by the level of each ticket. Risky work gets the stronger model and more effort." }),
    /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "choosemodels", onClick: it.chooseMyself, children: "Choose them myself" })
  ] }) });
}
function M2() {
  let t = it.told.get(St).tools.map((l) => [l, `${l.name}.permissions`]).filter(([, l]) => it.told.get(St).values[l] !== void 0);
  if (!t.length) return null;
  let e = t.some(([, l]) => $n(St, l)), a = it.unfolded.has(St) || e || t.some(([, l]) => it.ui.wrong[St]?.[l]);
  return /* @__PURE__ */ (0, A.jsxs)(Ce, { children: [
    /* @__PURE__ */ (0, A.jsx)(Ys, { f: "terminal", id: St, title: "Only for agents in a terminal", open: a, unsaved: e }),
    !a && /* @__PURE__ */ (0, A.jsx)(Kt, { children: `${t.map(([l]) => l.label).join(" and ")}'s permissions.` }),
    a && /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
      /* @__PURE__ */ (0, A.jsx)(Kt, { children: "No agent of this app goes by these." }),
      t.map(([l, n]) => /* @__PURE__ */ (0, A.jsx)(
        zl,
        {
          scope: St,
          field: n,
          label: `${l.label}: permissions`,
          options: [["ask", "ask me"], ["auto", "auto"]],
          about: it.valueOf(St, n) === "auto" ? "It decides what is safe, and asks about the rest." : "It asks before it changes files or runs commands."
        },
        n
      ))
    ] })
  ] });
}
function tb() {
  let t = it.valueOf(St, "tool");
  return /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)(C2, {}),
    /* @__PURE__ */ (0, A.jsx)(A2, {}),
    /* @__PURE__ */ (0, A.jsx)(Ce, { title: "Leads", children: /* @__PURE__ */ (0, A.jsx)(
      zl,
      {
        scope: St,
        field: "tool",
        label: "The leads' AI tool",
        options: it.told.get(St).tools.map((e) => [e.name, `${e.label}${e.there ? "" : " (not on this laptop)"}`, !e.there && e.name !== t]),
        about: ["Leads and builders run on it.", !it.toolOf(t)?.there && it.toolOf(t)?.install]
      }
    ) }),
    /* @__PURE__ */ (0, A.jsx)(M2, {})
  ] });
}

// screens/settings/phone.jsx
import { when as D2 } from "../../kit.js";
import * as kl from "../phone-settings.js";
var Z = O(U(), 1), Vs = (t, e, a, l, n, u) => /* @__PURE__ */ (0, Z.jsx)(_, { variant: l, "data-f": e, disabled: !!kl.ui.busy || t.down, onClick: () => kl.press(a, u), children: n }), Co = (t) => /* @__PURE__ */ (0, Z.jsx)("p", { className: "muted", children: t });
function th(t) {
  let [e, ...a] = t.split(/(?<=\.) +/), l = a.length > 1 && a.pop();
  return /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    /* @__PURE__ */ (0, Z.jsxs)("p", { className: "trouble", role: "alert", children: [
      /* @__PURE__ */ (0, Z.jsx)("b", { children: e }),
      a.length > 0 && ` ${a.join(" ")}`
    ] }),
    l && /* @__PURE__ */ (0, Z.jsx)("p", { children: l })
  ] });
}
function B2({ context: t }) {
  let { said: e, busy: a, failed: l } = kl.ui, n = l || e.problem, u = (i) => Vs(t, "phonesetup", "phone_setup", "go", a === "phone_setup" ? "Setting up\u2026" : i);
  return n ? /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    th(n),
    u("Try again")
  ] }) : /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    /* @__PURE__ */ (0, Z.jsx)("p", { children: "Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet." }),
    /* @__PURE__ */ (0, Z.jsx)("p", { children: "This runs, once:" }),
    /* @__PURE__ */ (0, Z.jsx)("pre", { children: e.command }),
    Co("It's never opened to the internet: ae doesn't use Funnel."),
    u("Set it up")
  ] });
}
function R2({ rows: t }) {
  let e = t.length + 8, a = t.flatMap((l, n) => [...l].map((u, i) => u === "1" ? `M${i} ${n}h1v1h-1z` : "")).join("");
  return /* @__PURE__ */ (0, Z.jsxs)("svg", { className: "qr", viewBox: `-4 -4 ${e} ${e}`, role: "img", "aria-label": "A code for the phone's camera", shapeRendering: "crispEdges", children: [
    /* @__PURE__ */ (0, Z.jsx)("rect", { x: "-4", y: "-4", width: e, height: e, fill: "#fff" }),
    /* @__PURE__ */ (0, Z.jsx)("path", { fill: "#000", d: a })
  ] });
}
function U2({ context: t }) {
  let { code: e, address: a } = kl.ui.said;
  return /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    /* @__PURE__ */ (0, Z.jsx)("p", { children: "Scan this with the phone's camera." }),
    /* @__PURE__ */ (0, Z.jsx)(R2, { rows: e.qr }),
    /* @__PURE__ */ (0, Z.jsxs)("p", { className: "muted", children: [
      "Or open ",
      /* @__PURE__ */ (0, Z.jsx)("b", { children: a }),
      " on your phone and type"
    ] }),
    /* @__PURE__ */ (0, Z.jsx)("p", { className: "codebig", children: e.code }),
    Co("It works once, for 5 minutes."),
    Vs(t, "phonecancel", "phone_cancel", "quiet", "Cancel")
  ] });
}
var H2 = (t) => new Date(t).toDateString() === (/* @__PURE__ */ new Date()).toDateString(), x2 = (t) => H2(t) ? "Paired today." : `Paired ${new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long" })}.`;
function eh(t) {
  let e = kl.ui.said.phones;
  return e.length > 0 && /* @__PURE__ */ (0, Z.jsx)("ul", { className: "holdings", children: e.map((a) => /* @__PURE__ */ (0, Z.jsxs)("li", { children: [
    /* @__PURE__ */ (0, Z.jsxs)("span", { children: [
      /* @__PURE__ */ (0, Z.jsx)("b", { children: a.name }),
      " ",
      /* @__PURE__ */ (0, Z.jsxs)("span", { className: "muted", children: [
        x2(a.paired),
        " ",
        a.here ? "Here now." : `Last here at ${D2(a.seen)}.`
      ] })
    ] }),
    Vs(t, `phoneremove${a.id}`, "phone_remove", void 0, "Remove", { id: a.id })
  ] }, a.id)) });
}
function q2({ context: t }) {
  let { said: e, failed: a, removed: l } = kl.ui, n = e.phones.length > 0, u = (i, o) => Vs(t, "phonepair", "phone_pair", i, o);
  return e.ran_out ? /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    eh(t),
    a && th(a),
    /* @__PURE__ */ (0, Z.jsx)("p", { children: "That code wasn't used in 5 minutes, so it no longer works." }),
    u("go", "Show a new code")
  ] }) : /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    eh(t) || /* @__PURE__ */ (0, Z.jsx)("p", { children: l ? "The phone was removed. It shows nothing of your work any more." : "No phone is paired." }),
    a && th(a),
    u(n ? void 0 : "go", n ? "Pair another phone" : "Pair a phone"),
    Co("A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here."),
    Co("Your Mac does the work, so it has to be awake.")
  ] });
}
function eb({ context: t }) {
  let { said: e } = kl.ui;
  return e ? /* @__PURE__ */ (0, Z.jsx)("div", { className: "lp-phone", children: e.code ? /* @__PURE__ */ (0, Z.jsx)(U2, { context: t }) : e.ready ? /* @__PURE__ */ (0, Z.jsx)(q2, { context: t }) : /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
    /* @__PURE__ */ (0, Z.jsx)(B2, { context: t }),
    eh(t)
  ] }) }) : /* @__PURE__ */ (0, Z.jsx)("div", { className: "lp-phone", children: Co("Looking at Tailscale.") });
}

// screens/settings/project.jsx
var Zs = O(jt(), 1);
import * as ib from "../../api.js";
import * as ob from "../health.js";
import { homeless as L2, when as j2 } from "../../kit.js";
import * as cb from "../now-rules.js";
import * as L from "../settings.js";
import { seeing as Y2, tried as G2 } from "../../rules.js";
import * as Jn from "../setup.js";
import * as kt from "../work-settings.js";
var g = O(U(), 1), ab = "what you said yes to. To change them, tell the lead.", pa = { main: "Main branch", check_command: "Checked with", page_command: "Starts the app", page_address: "Answers at", page_files: "The browser gets", page_setup: "Fetches what it needs", page_data: "Which files are your data", page_listen: "How its command takes the address and port", tickets_repo: "The repo for its tickets" };
function Q2({ context: t, id: e, name: a, ask: l, asked: n }) {
  let { ui: u } = kt, i = kt.onIn(e), o = kt.terminal(e), c = o.length === 1, s = t.down || u.going, f = kt.atWork(e), m = (d, p) => u.failed?.id === e && u.failed.part === d && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `${p} ${u.failed.why}` });
  return /* @__PURE__ */ (0, g.jsxs)(Ce, { title: "Work", id: "at-work", children: [
    i ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on. " }),
        "Agents build here what you approve."
      ] }),
      u.asking === e ? /* @__PURE__ */ (0, g.jsxs)(ma, { label: "Switch work off?", children: [
        /* @__PURE__ */ (0, g.jsxs)("p", { children: [
          /* @__PURE__ */ (0, g.jsx)("b", { children: `Switch work off in ${a}? ` }),
          f > 0 && `${f === 1 ? "The builder that's at work is" : `The ${f} at work are`} stopped. `,
          "Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again."
        ] }),
        /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "nevermind", onClick: kt.shut, children: "Never mind" }),
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoffsure", disabled: s, onClick: () => kt.switchOff(e), children: "Switch it off" })
        ] })
      ] }) : /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoff", disabled: s, onClick: () => kt.ask(e), children: "Switch work off" }),
      m("work", "Not switched off."),
      o.length > 0 && /* @__PURE__ */ (0, g.jsx)(Kt, { children: `${kt.names(o)} may still be open in a terminal. ae can't see what ${c ? "it does" : "they do"} there, or stop ${c ? "it" : "them"}: let ${c ? "it" : "them"} finish, or close ${c ? "it" : "them"}.` })
    ] }) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is off. " }),
        "You can talk to the lead, and nothing is built here."
      ] }),
      !n && /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "asklead", disabled: s || !l, onClick: () => kt.askLead(l), children: "Have the lead ask me" })
    ] }),
    /* @__PURE__ */ (0, g.jsxs)("div", { children: [
      /* @__PURE__ */ (0, g.jsxs)(bt, { muted: !0, "data-f": "holds", "aria-expanded": u.holds, onClick: kt.holds, children: [
        "What holds an agent, and what doesn't",
        /* @__PURE__ */ (0, g.jsx)(pe, {})
      ] }),
      u.holds && /* @__PURE__ */ (0, g.jsx)("ul", { className: "bullets", children: kt.held(e).map((d) => /* @__PURE__ */ (0, g.jsx)("li", { children: d }, d)) })
    ] })
  ] });
}
function X2({ context: t, id: e }) {
  let { ui: a } = kt, l = kt.foldersIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(Ce, { title: "Folders the lead may read", children: [
    l.length ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(Kt, { children: "Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut." }),
      /* @__PURE__ */ (0, g.jsx)("ul", { className: "holdings", children: l.map((n, u) => /* @__PURE__ */ (0, g.jsxs)("li", { children: [
        /* @__PURE__ */ (0, g.jsx)("code", { children: L2(n) }),
        /* @__PURE__ */ (0, g.jsx)(_, { "data-f": `take${u}`, disabled: t.down || a.going, onClick: () => kt.takeBack(e, n, u), children: "Take it back" })
      ] }, n)) })
    ] }) : /* @__PURE__ */ (0, g.jsx)(Kt, { children: "None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here." }),
    a.failed?.id === e && a.failed.part === "folders" && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `Not taken back. ${a.failed.why}` }),
    a.took?.id === e && !l.includes(a.took.folder) && /* @__PURE__ */ (0, g.jsx)("p", { className: "hint folderhead", tabIndex: -1, role: "status", children: "Taken back. The lead asks again from its next look on. What it has read stays in its conversation." })
  ] });
}
var _o = (t) => /* @__PURE__ */ (0, g.jsx)("code", { children: t });
function ah(t, e, a, l, n) {
  let u = pa[a], i = `${e}|${a}`, o = L.told.get(e).values[a] ?? "", c = L.ui.editing === i || !!L.ui.wrong[e]?.[a] || $n(e, a), s = l ?? o, m = l != null && o !== l && (o || a === "check_command") && ["main", "check_command"].includes(a) && (a === "check_command" ? /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved here: ",
    o ? _o(o) : "nothing",
    ". Used when work is next switched on, if the lead names no check. To change it now, have the lead look again."
  ] }) : /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved for next time: ",
    _o(o),
    ". It counts once you switch work off and on again, unless the lead names another."
  ] }));
  if (c) {
    let d = L.valueOf(e, a);
    return /* @__PURE__ */ (0, g.jsxs)(Zs.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
      /* @__PURE__ */ (0, g.jsx)("dd", { children: /* @__PURE__ */ (0, g.jsxs)("div", { className: "edit", "data-key": i, children: [
        l != null && s !== d && /* @__PURE__ */ (0, g.jsxs)("small", { children: [
          "Now: ",
          s ? _o(s) : "nothing"
        ] }),
        a === "main" ? /* @__PURE__ */ (0, g.jsx)(nh, { id: e }) : /* @__PURE__ */ (0, g.jsx)(Pm, { context: t, scope: e, field: a, "aria-label": u }),
        /* @__PURE__ */ (0, g.jsx)(El, { scope: e, field: a }),
        /* @__PURE__ */ (0, g.jsx)(Gs, { field: a, about: L.HINTS[a][0] }),
        Fa(e, a),
        /* @__PURE__ */ (0, g.jsx)(bt, { "data-f": `cancel${i}`, onClick: () => L.cancel(e, a), children: "Cancel" })
      ] }) })
    ] }, a);
  }
  return /* @__PURE__ */ (0, g.jsxs)(Zs.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
    /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
      /* @__PURE__ */ (0, g.jsxs)("div", { className: "value", children: [
        s ? _o(s) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
        /* @__PURE__ */ (0, g.jsx)(bt, { "data-f": `change${i}`, "aria-label": `Change: ${u}`, onClick: () => L.opens(e, a), children: "Change" })
      ] }),
      n,
      m
    ] })
  ] }, a);
}
var Kn = (t, e, a) => /* @__PURE__ */ (0, g.jsxs)(Zs.Fragment, { children: [
  /* @__PURE__ */ (0, g.jsx)("dt", { children: t }),
  /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
    e ? _o(e) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
    a
  ] })
] }, t);
function nh({ id: t }) {
  let e = L.told.get(t), a = ["hint-main", L.ui.wrong[t]?.main && "why-main"].filter(Boolean).join(" ");
  return /* @__PURE__ */ (0, g.jsx)(Qs, { scope: t, field: "main", options: (e.branches.length ? e.branches : [e.values.main]).map((l) => [l, l]), "aria-label": pa.main, "aria-describedby": a });
}
function V2({ context: t, see: e }) {
  let a = Jn.pictureUrl(e, t.draw);
  return a ? /* @__PURE__ */ (0, g.jsx)("figure", { className: "shot small-shot", children: /* @__PURE__ */ (0, g.jsx)("img", { src: a, width: e.width, height: e.height, alt: "Picture of the app" }) }) : /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: Jn.noPicture(a) });
}
function Z2(t, e) {
  let a = L.told.get(e), l = L.onIn(e), n = l || L.lastYes(e), u = L.askedOf(e), i = L.leadOf(e, n), o = { tell: t.tell }, c = () => Jn.tell(o, i, "Please look at how the project is set up again."), s = (x, k, D, lt) => /* @__PURE__ */ (0, g.jsx)(_, { "data-f": x, variant: D, disabled: t.down || !i, onClick: k, children: lt }), f = (x, k) => s("openchat", () => {
    location.hash = cb.talk(u?.conversation || n.outcome.see?.planning || n.conversation);
  }, k, x);
  if (u) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      "The lead has found how. ",
      /* @__PURE__ */ (0, g.jsx)("b", { children: "It waits for your yes." })
    ] }),
    f("Read and answer", "needs")
  ] });
  if (!n) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once." }),
    s("setup", () => Jn.tell(o, i, "I'd like to set this project up. Look up how it's run and checked, and ask me."), void 0, "Set it up now")
  ] });
  let { about: m, outcome: d } = n, p = Y2(n), b = G2(n), w = d.see || {}, R = l && m.page_command && /* @__PURE__ */ (0, g.jsx)(Kt, { children: `Its app's command, address, files and fetch command are ${ab}` });
  if (l && L.trying(n)) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "ae is trying it now." }),
    R,
    f("See how it goes")
  ] });
  if (l && p === "failed") return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "! Agents can't see this app. " }),
      w.why,
      " Planning here waits."
    ] }),
    R,
    /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
      f("See what to do", "go"),
      s("tryagain", () => t.tell(() => ib.post("retry", { decision: n.id, part: "try" })), void 0, "Try again")
    ] })
  ] });
  let h = { passed: "Passed", failed: "Didn't pass when ae tried it", anyway: "Didn't pass, and you said to go on" }[b], r = m.own?.length > 0 && /* @__PURE__ */ (0, g.jsx)("small", { children: `${m.own.join(", ")} is your own data.` }), v = !a.why_not, y = v && L.valueOf(e, "stays") === "yes" && !a.gone, C = () => m.page_command ? l || !v ? [
    Kn(pa.page_command, m.page_command),
    Kn(pa.page_address, m.page_address),
    Kn(pa.page_files, m.page_files, r),
    Kn(pa.page_setup, m.page_setup, l && /* @__PURE__ */ (0, g.jsx)("small", { children: `These four are ${ab}` }))
  ] : L.APP.map((x) => ah(t, e, x, null)) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: "The app" }),
    /* @__PURE__ */ (0, g.jsx)("dd", { children: a.values?.page_command ? "Run as set under More settings." : "No screen yet. ae asks when the first one appears." })
  ] });
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    v && /* @__PURE__ */ (0, g.jsx)(Kt, { children: l ? "Work is on: ae goes by what you said yes to." : "Work is off, so no yes counts. Lines with Change are what's saved here, and the others are from your last yes." }),
    /* @__PURE__ */ (0, g.jsxs)("dl", { className: "pairs", children: [
      y ? ah(t, e, "main", l ? m.into : null) : Kn(pa.main, m.into),
      m.setup && Kn("Gets a copy ready", m.setup),
      v ? ah(t, e, "check_command", l ? m.checks : null, l && m.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: h })) : Kn(pa.check_command, m.checks, m.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: h })),
      C()
    ] }),
    p === "cant" ? /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "No agent can look at it on this laptop. " }),
      "Planning goes on."
    ] }) : p === "passed" && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(V2, { context: t, see: w }),
      /* @__PURE__ */ (0, g.jsx)(Kt, { children: `Seen ${j2(w.at)}. ae looks again each time planning starts.` })
    ] }),
    /* @__PURE__ */ (0, g.jsx)("div", { children: s("lookagain", c, void 0, "Have the lead look again") })
  ] });
}
function $2({ context: t, id: e }) {
  let a = L.told.get(e), l = L.moreFields(e), n = L.onIn(e) || L.lastYes(e), u = L.valueOf(e, "stays") === "yes", i = l.some((f) => $n(e, f)), o = L.unfolded.has(e) || i || l.some((f) => L.ui.wrong[e]?.[f]), c = l.includes("check_command") ? "Its check command, how its app is run, and what's only for a terminal." : l.includes("page_command") ? "How its app is run, and what's only for a terminal." : "Pictures for a walkthrough, and what's only for a terminal.", s = (f) => /* @__PURE__ */ (0, g.jsx)(ni, { context: t, scope: e, field: f, label: pa[f] }, f);
  return /* @__PURE__ */ (0, g.jsxs)(Ce, { id: "at-more", children: [
    /* @__PURE__ */ (0, g.jsx)(Ys, { f: `${e}more`, id: e, title: "More settings", open: o, unsaved: i }),
    !o && /* @__PURE__ */ (0, g.jsx)(Kt, { children: c }),
    o && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      l.includes("main") && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            pa.main,
            Fa(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(nh, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(El, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(Gs, { field: "main", about: L.HINTS.main[0] })
      ] }),
      l.includes("check_command") && s("check_command"),
      l.includes("page_command") && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        /* @__PURE__ */ (0, g.jsx)("h4", { children: "How its app is run" }),
        /* @__PURE__ */ (0, g.jsx)(Kt, { children: "Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these." }),
        L.APP.map(s)
      ] }),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "For a walkthrough's pictures" }),
      s("page_data"),
      s("page_listen"),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "Only for agents in a terminal" }),
      /* @__PURE__ */ (0, g.jsx)(Kt, { children: "No agent of this app goes by these." }),
      /* @__PURE__ */ (0, g.jsx)(Xs, { scope: e, field: "install_dependencies", label: "Install dependencies in each new worktree", about: n?.about.setup ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        "This app gets its copies ready with ",
        /* @__PURE__ */ (0, g.jsx)("code", { children: n.about.setup }),
        "."
      ] }) : "This app uses the command that you say yes to." }),
      /* @__PURE__ */ (0, g.jsx)(Xs, { scope: e, field: "copy_env_files", label: "Copy .env files into each new worktree", about: "This app never does: they stay out of an agent's folder." }),
      /* @__PURE__ */ (0, g.jsx)(
        Xs,
        {
          scope: e,
          field: "lead_may_merge_small_fixes",
          label: "The lead may merge small fixes without asking you",
          off: u || !a.has_gh,
          about: u ? "While its work stays here, you approve every merge." : a.has_gh ? "In this app it changes nothing: here ae merges what is reviewed and checked." : "The lead can't merge without gh."
        }
      )
    ] })
  ] });
}
var lh = (t, e) => /* @__PURE__ */ (0, g.jsx)(bt, { "data-f": `jump${t}`, onClick: () => document.querySelector(`#at-${t}`)?.scrollIntoView({ block: "start" }), children: e }), lb = ({ id: t }) => /* @__PURE__ */ (0, g.jsx)(Ce, { children: /* @__PURE__ */ (0, g.jsx)("p", { children: /* @__PURE__ */ (0, g.jsx)(bt, { "data-f": "tohealth", onClick: () => {
  location.hash = ob.address(t);
}, children: "Health: tests, time and old folders \u203A" }) }) });
function nb(t, e, a) {
  let l = L.onIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    (!a.why_not || l) && /* @__PURE__ */ (0, g.jsx)(Q2, { context: t, id: e, name: L.nameOf(e), ask: L.leadOf(e, l), asked: !!L.askedOf(e) }),
    /* @__PURE__ */ (0, g.jsx)(X2, { context: t, id: e })
  ] });
}
var ub = (t, e) => /* @__PURE__ */ (0, g.jsx)(Ce, { title: "How it's set up", id: "at-setup", children: Z2(t, e) });
function sb({ context: t, id: e }) {
  let a = L.told.get(e);
  if (!a) return /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: L.ui.trouble || "Looking at it." });
  if (a.why_not) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: a.why_not }),
    /* @__PURE__ */ (0, g.jsx)(lb, { id: e }),
    nb(t, e, a),
    ub(t, e)
  ] });
  let l = L.valueOf(e, "stays") === "yes", n = L.valueOf(e, "tickets") === "github", u = L.onIn(e)?.about;
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    a.answered === !1 && /* @__PURE__ */ (0, g.jsxs)("div", { className: "note-box", children: [
      /* @__PURE__ */ (0, g.jsx)("p", { children: "These have no answers from you yet. What's here is a suggestion." }),
      !L.edits.has(e) && /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "asis", onClick: () => L.asIs(e), children: "Use them as they are" })
    ] }),
    u && /* @__PURE__ */ (0, g.jsx)("div", { className: "note-box", children: /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on here, and goes by what you said yes to: " }),
      u.lands === "laptop" ? "it stays on this laptop" : "it goes to GitHub",
      ", into ",
      u.into,
      ". Changing its work, main branch or check here doesn't change that. Only \u201Cstays on this laptop\u201D counts at once: ae then pushes nothing.",
      u.lands === "github" && " Work agreed to go to GitHub is then not merged."
    ] }) }),
    /* @__PURE__ */ (0, g.jsxs)("nav", { className: "jump", "aria-label": "On this page", children: [
      "Go to",
      lh("work", "Work"),
      lh("setup", "How it's set up"),
      lh("more", "More settings")
    ] }),
    /* @__PURE__ */ (0, g.jsxs)(Ce, { children: [
      /* @__PURE__ */ (0, g.jsx)(zl, { scope: e, field: "stays", label: "Its work", options: [["yes", "stays on this laptop"], ["no", a.on_github ? "goes to GitHub" : "may be pushed", !a.may_leave]], about: !a.may_leave && "It has no copy anywhere else." }),
      a.gone && l && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            pa.main,
            Fa(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(nh, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(El, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(Kt, { children: /* @__PURE__ */ (0, g.jsx)("b", { children: `It was ${a.gone}, which isn't there any more. Choose where finished work goes.` }) })
      ] }),
      /* @__PURE__ */ (0, g.jsx)(
        zl,
        {
          scope: e,
          field: "tickets",
          label: "Its tickets",
          options: [["files", "files on this laptop", !a.has_gh && n], ["github", "GitHub Issues", !a.has_gh]],
          about: [!a.has_gh && "GitHub Issues need gh, which isn't on this laptop or doesn't run.", "Tickets it has now stay where they are. It counts at once."]
        }
      ),
      n && /* @__PURE__ */ (0, g.jsx)(ni, { context: t, scope: e, field: "tickets_repo", label: pa.tickets_repo })
    ] }),
    /* @__PURE__ */ (0, g.jsx)(lb, { id: e }),
    nb(t, e, a),
    ub(t, e),
    /* @__PURE__ */ (0, g.jsx)($2, { context: t, id: e })
  ] });
}

// screens/settings/screen.jsx
var H = O(U(), 1), { LAPTOP: ui, LIST: oh } = j, fb = (t, e) => `${oh}/${t}${e ? `/${encodeURIComponent(e)}` : ""}`, rb = (t) => /* @__PURE__ */ (0, H.jsx)("ul", { children: t.map((e, a) => /* @__PURE__ */ (0, H.jsxs)("li", { children: [
  e.what,
  e.now && /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
    ": ",
    /* @__PURE__ */ (0, H.jsx)("span", { className: "muted", children: e.was }),
    " \u2192 ",
    /* @__PURE__ */ (0, H.jsx)("b", { children: e.now })
  ] })
] }, a)) }), $s = (t) => j.narrow() && t.length > 1 ? /* @__PURE__ */ (0, H.jsxs)("details", { open: j.ui.listOpen, onToggle: (e) => {
  j.ui.listOpen = e.target.open;
}, children: [
  /* @__PURE__ */ (0, H.jsx)("summary", { children: `${t.length} changes` }),
  rb(t)
] }) : rb(t), uh = (t) => /* @__PURE__ */ (0, H.jsx)("p", { className: "trouble", role: "alert", children: t });
function K2(t) {
  let { asking: e, saved: a, saving: l, trouble: n, failed: u, wrong: i, elsewhere: o } = j.ui, c = t.down;
  if (e) {
    let [p, ...b] = e.question.split(`
`).sort((R, h) => h.endsWith("?") - R.endsWith("?")), w = j.pending();
    return /* @__PURE__ */ (0, H.jsx)("div", { className: "savebar", role: "group", "aria-label": p, children: /* @__PURE__ */ (0, H.jsxs)("div", { className: "confirm", children: [
      /* @__PURE__ */ (0, H.jsx)("h3", { tabIndex: -1, children: `${j.nameOf(e.scope)}: ${p}` }),
      b.map((R) => /* @__PURE__ */ (0, H.jsx)("p", { children: R }, R)),
      a && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Already saved:" }),
        $s(a.list)
      ] }),
      w.length > 0 && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Yes saves:" }),
        $s(w)
      ] }),
      /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, H.jsx)(_, { variant: "needs", "data-f": "agree", disabled: c, onClick: j.agree, children: "Yes, and save" }),
        /* @__PURE__ */ (0, H.jsx)(_, { "data-f": "goback", onClick: j.goBack, children: "No, go back" })
      ] })
    ] }) });
  }
  let s = j.pending(), f = Object.values(i).reduce((p, b) => p + Object.keys(b).length, 0);
  if (!s.length && !a && !n && !u && !o.size) return null;
  let m = Object.keys(i).filter((p) => i[p].tickets?.includes("Change this once")).map(j.nameOf), d = c || u || n || o.size > 0 || f > 0 || s.length > 0;
  return /* @__PURE__ */ (0, H.jsx)("div", { className: "savebar", children: /* @__PURE__ */ (0, H.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, H.jsxs)("div", { className: "said", children: [
      a && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        /* @__PURE__ */ (0, H.jsxs)("p", { children: [
          /* @__PURE__ */ (0, H.jsx)("b", { children: "Saved." }),
          ` ${j.whenItCounts(a.list)} ${j.besides(a.list)}`,
          " ",
          /* @__PURE__ */ (0, H.jsx)(bt, { "data-f": "closesaved", onClick: j.closeSaved, children: "Close" })
        ] }),
        $s(a.list)
      ] }),
      d && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        c && uh("ae isn't running. What you changed stays here, and can be saved once it's back."),
        u && !c && uh(`Not saved. ${u}`),
        n && !c && uh(`ae couldn't read them. ${n}`),
        [...o].map(([p, b]) => /* @__PURE__ */ (0, H.jsxs)("p", { className: "trouble", role: "alert", children: [
          `${p === ui ? "" : `${j.nameOf(p)}: `}${b} `,
          /* @__PURE__ */ (0, H.jsx)(bt, { "data-f": `read${p}`, onClick: () => j.readAgain(p), children: "Read them again" })
        ] }, p)),
        f > 0 && /* @__PURE__ */ (0, H.jsx)("p", { className: "trouble", children: m.length ? `Not saved. ${m.join(" and ")}: its tickets can't move yet. Why is under \u201CIts tickets\u201D.` : "Not saved. Put right what's marked, and save again." }),
        s.length > 0 && /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
          /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Not saved yet:" }),
          $s(s)
        ] })
      ] })
    ] }),
    s.length > 0 && /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, H.jsx)(_, { variant: "quiet", "data-f": "putback", disabled: l, onClick: j.putBack, children: "Put it back" }),
      /* @__PURE__ */ (0, H.jsx)(_, { variant: "go", "data-f": "savesettings", disabled: l || c || o.size > 0, onClick: () => j.save(), children: l ? "Saving..." : "Save" })
    ] })
  ] }) });
}
var db = (t) => [...j.edits].some(([e, a]) => e === ui && Object.keys(a).some((l) => (/^(projects_folder|agents_at_once)$/.test(l) ? "general" : "tools") === t));
function J2(t) {
  if (t === "general") return ih.trouble() ? `Light or dark, ${ih.trouble()}, this laptop` : "Light or dark, alerts, this laptop";
  if (t === "phone") return "Use ae from your phone";
  if (!j.told.get(ui)) return "";
  let a = j.toolOf("codex")?.there ? j.valueOf(ui, "reviewers").split(",")[0] : "claude";
  return `${j.labelOf(j.valueOf(ui, "tool"))} builds, ${j.labelOf(a)} reviews`;
}
function W2(t, e) {
  return e.id === "projects" ? t.down && !j.told.has(e.project) ? /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "ae isn't running." }) : /* @__PURE__ */ (0, H.jsx)(sb, { context: t, id: e.project }) : e.id === "phone" ? /* @__PURE__ */ (0, H.jsx)(eb, { context: t }) : j.told.get(ui) ? e.id === "tools" ? /* @__PURE__ */ (0, H.jsx)(tb, {}) : /* @__PURE__ */ (0, H.jsx)(P1, { context: t }) : /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: t.down ? "ae isn't running." : j.ui.trouble || "Looking at what's on this laptop." });
}
function mb({ context: t, at: e, back: a }) {
  let l = [...t.kept.projects.values()], n = () => Ka(t, oh), u = K2(t), i = (c, s, f, m, d, p) => /* @__PURE__ */ (0, H.jsx)(
    xe,
    {
      id: c,
      name: f,
      why: d ? `${m ? `${m} \xB7 ` : ""}not saved` : m,
      tone: "muted",
      "data-f": s,
      mark: d ? /* @__PURE__ */ (0, H.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }) : void 0,
      current: p === location.hash,
      onOpen: () => nn(t, oh, p)
    },
    c
  ), o = null;
  if (e.id) {
    let c = e.id !== "projects" || t.kept.projects.has(e.project), s = e.id === "projects" ? j.nameOf(e.project) : j.SECTIONS[e.id], f = e.id === "projects" ? j.edits.has(e.project) : db(e.id);
    o = /* @__PURE__ */ (0, H.jsx)(ge, { label: s || "Settings", title: /* @__PURE__ */ (0, H.jsx)("span", { tabIndex: -1, "data-f": "setitle", children: s || "Settings" }), aside: f && /* @__PURE__ */ (0, H.jsx)(Ls, {}), onClose: n, foot: u, children: /* @__PURE__ */ (0, H.jsx)("div", { className: "lp-form", "data-f": `settings:${e.id}/${e.project}`, inert: j.ui.saving, children: c ? W2(t, e) : t.ready && /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "This project isn't here." }) }) }, `${e.id}/${e.project}`);
  }
  return /* @__PURE__ */ (0, H.jsxs)(
    We,
    {
      name: "settings",
      side: ye,
      kind: "settings",
      usual: "half",
      banner: ha(t),
      opened: o,
      foot: !o && u,
      head: /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
        /* @__PURE__ */ (0, H.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "setback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, H.jsx)("h1", { tabIndex: -1, children: "Settings" })
      ] }),
      children: [
        /* @__PURE__ */ (0, H.jsx)(ke, { title: "This laptop", children: Object.entries(j.SECTIONS).map(([c, s]) => i(c, `sec:${c}`, s, J2(c), db(c), fb(c))) }),
        /* @__PURE__ */ (0, H.jsx)(ke, { title: "Projects", children: l.map((c) => i(`project:${c.id}`, `set${c.id}`, c.name, j.standing(c.id), j.edits.has(c.id), fb("projects", c.id))) }),
        !l.length && t.ready && /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "There are no projects yet." })
      ]
    }
  );
}

// screens/index.jsx
var va = O(U(), 1);
import * as pb from "../settings.js";
var F2 = ["now", "chats", "decided", "health", "new", "plan", "settings"], vk = qm, gk = dn, pn = null;
function yk(t, e) {
  if (pn && pn.host !== t && (pn.root.unmount(), pn = null), !t) return;
  pn ||= { host: t, root: (0, Js.createRoot)(t) };
  let a = ka(() => e(Ms));
  globalThis.redraw.around(t, () => (0, Mo.flushSync)(() => pn.root.render(/* @__PURE__ */ (0, va.jsx)("div", { className: "app", children: /* @__PURE__ */ (0, va.jsx)(i1, { view: a }) })))), t.querySelector("header h1")?.setAttribute("tabindex", "-1"), vb(t);
}
var vb = (t) => t.dispatchEvent?.(new CustomEvent("redraw:done", { bubbles: !0 }));
function bk(t, e) {
  return t[e] ? (globalThis.redraw.around(pn.host, () => (0, Mo.flushSync)(t[e])), vb(pn.host), !0) : !1;
}
var hb = null;
function Nk(t) {
  let e = document.getElementById("frame");
  hb ||= (0, Js.createRoot)(e), globalThis.redraw.around(e, () => (0, Mo.flushSync)(() => hb.render(/* @__PURE__ */ (0, va.jsx)(c1, { ...t }))));
}
var ii = null, Ks = null, Ao = "";
function Sk(t, e, a) {
  let l = F2.includes(e.view) ? e.view : "";
  if (ii || (ii = document.getElementById("screens")), l !== Ao && (Ao === "plan" && (Ym(), document.body.classList.remove("selecting")), Ao === "decided" && r1(), Ao === "new" && z1(), Ao = l), ii.hidden = !l, !l && !Ks) return;
  Ks || (Ks = (0, Js.createRoot)(ii)), l === "plan" && Gm(t, e.project, e.open);
  let n = l && /* @__PURE__ */ (0, va.jsx)("div", { className: "app", children: l === "now" ? /* @__PURE__ */ (0, va.jsx)(u1, { context: t, view: a.now }) : l === "chats" ? /* @__PURE__ */ (0, va.jsx)(f1, { context: t, view: a.chats }) : l === "plan" ? /* @__PURE__ */ (0, va.jsx)(J1, { project: e.project, needs: a.needs }) : l === "health" ? /* @__PURE__ */ (0, va.jsx)(g1, { context: t, at: e, back: a.back }) : l === "decided" ? /* @__PURE__ */ (0, va.jsx)(d1, { context: t, at: e }) : l === "settings" ? /* @__PURE__ */ (0, va.jsx)(mb, { context: t, at: e, back: a.settingsBack }) : /* @__PURE__ */ (0, va.jsx)(E1, { context: t, back: a.newBack }) });
  globalThis.redraw.around(ii, () => (0, Mo.flushSync)(() => Ks.render(n || null)));
}
function wk(t, e) {
  let { ui: a } = Vm;
  if (e.view === "plan") {
    if (a.edit || a.panel || a.picking || a.answering) a.edit = a.panel = a.picking = a.answering = null;
    else if (a.open) {
      wl();
      return;
    } else if (a.picked.size) a.picked.clear();
    else return;
    t.draw();
    return;
  }
  if (e.view === "settings") {
    if (pb.shutAsk()) return;
    if (!e.id) {
      location.hash = "#now";
      return;
    }
  }
  ii?.querySelector(".pane .head .back")?.click?.();
}
export {
  F2 as VIEWS,
  bk as again,
  yk as chat,
  Sk as draw,
  wk as escape,
  vk as focusNew,
  Nk as frame,
  gk as stale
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
