var v1 = Object.create;
var zs = Object.defineProperty;
var g1 = Object.getOwnPropertyDescriptor;
var y1 = Object.getOwnPropertyNames;
var b1 = Object.getPrototypeOf, S1 = Object.prototype.hasOwnProperty;
var il = (t, e) => () => {
  try {
    return e || t((e = { exports: {} }).exports, e), e.exports;
  } catch (l) {
    throw e = 0, l;
  }
}, N1 = (t, e) => {
  for (var l in e)
    zs(t, l, { get: e[l], enumerable: !0 });
}, w1 = (t, e, l, a) => {
  if (e && typeof e == "object" || typeof e == "function")
    for (let n of y1(e))
      !S1.call(t, n) && n !== l && zs(t, n, { get: () => e[n], enumerable: !(a = g1(e, n)) || a.enumerable });
  return t;
};
var D = (t, e, l) => (l = t != null ? v1(b1(t)) : {}, w1(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  e || !t || !t.__esModule ? zs(l, "default", { value: t, enumerable: !0 }) : l,
  t
));

// node_modules/react/cjs/react.production.js
var jm = il((X) => {
  "use strict";
  var Cs = /* @__PURE__ */ Symbol.for("react.transitional.element"), T1 = /* @__PURE__ */ Symbol.for("react.portal"), E1 = /* @__PURE__ */ Symbol.for("react.fragment"), z1 = /* @__PURE__ */ Symbol.for("react.strict_mode"), O1 = /* @__PURE__ */ Symbol.for("react.profiler"), _1 = /* @__PURE__ */ Symbol.for("react.consumer"), C1 = /* @__PURE__ */ Symbol.for("react.context"), A1 = /* @__PURE__ */ Symbol.for("react.forward_ref"), D1 = /* @__PURE__ */ Symbol.for("react.suspense"), M1 = /* @__PURE__ */ Symbol.for("react.memo"), Bm = /* @__PURE__ */ Symbol.for("react.lazy"), k1 = /* @__PURE__ */ Symbol.for("react.activity"), B1 = /* @__PURE__ */ Symbol.for("react.view_transition"), Am = Symbol.iterator;
  function R1(t) {
    return t === null || typeof t != "object" ? null : (t = Am && t[Am] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var Rm = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, Um = Object.assign, Hm = {};
  function Un(t, e, l) {
    this.props = t, this.context = e, this.refs = Hm, this.updater = l || Rm;
  }
  Un.prototype.isReactComponent = {};
  Un.prototype.setState = function(t, e) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, e, "setState");
  };
  Un.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function xm() {
  }
  xm.prototype = Un.prototype;
  function As(t, e, l) {
    this.props = t, this.context = e, this.refs = Hm, this.updater = l || Rm;
  }
  var Ds = As.prototype = new xm();
  Ds.constructor = As;
  Um(Ds, Un.prototype);
  Ds.isPureReactComponent = !0;
  var Dm = Array.isArray;
  function _s() {
  }
  var vt = { H: null, A: null, T: null, S: null }, qm = Object.prototype.hasOwnProperty;
  function Ms(t, e, l) {
    var a = l.ref;
    return {
      $$typeof: Cs,
      type: t,
      key: e,
      ref: a !== void 0 ? a : null,
      props: l
    };
  }
  function U1(t, e) {
    return Ms(t.type, e, t.props);
  }
  function ks(t) {
    return typeof t == "object" && t !== null && t.$$typeof === Cs;
  }
  function H1(t) {
    var e = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(l) {
      return e[l];
    });
  }
  var Mm = /\/+/g;
  function Os(t, e) {
    return typeof t == "object" && t !== null && t.key != null ? H1("" + t.key) : e.toString(36);
  }
  function x1(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(_s, _s) : (t.status = "pending", t.then(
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
  function Rn(t, e, l, a, n) {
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
            case Cs:
            case T1:
              i = !0;
              break;
            case Bm:
              return i = t._init, Rn(
                i(t._payload),
                e,
                l,
                a,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = a === "" ? "." + Os(t, 0) : a, Dm(n) ? (l = "", i != null && (l = i.replace(Mm, "$&/") + "/"), Rn(n, e, l, "", function(s) {
        return s;
      })) : n != null && (ks(n) && (n = U1(
        n,
        l + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          Mm,
          "$&/"
        ) + "/") + i
      )), e.push(n)), 1;
    i = 0;
    var o = a === "" ? "." : a + ":";
    if (Dm(t))
      for (var c = 0; c < t.length; c++)
        a = t[c], u = o + Os(a, c), i += Rn(
          a,
          e,
          l,
          u,
          n
        );
    else if (c = R1(t), typeof c == "function")
      for (t = c.call(t), c = 0; !(a = t.next()).done; )
        a = a.value, u = o + Os(a, c++), i += Rn(
          a,
          e,
          l,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return Rn(
          x1(t),
          e,
          l,
          a,
          n
        );
      throw e = String(t), Error(
        "Objects are not valid as a React child (found: " + (e === "[object Object]" ? "object with keys {" + Object.keys(t).join(", ") + "}" : e) + "). If you meant to render a collection of children, use an array instead."
      );
    }
    return i;
  }
  function ho(t, e, l) {
    if (t == null) return t;
    var a = [], n = 0;
    return Rn(t, a, "", "", function(u) {
      return e.call(l, u, n++);
    }), a;
  }
  function q1(t) {
    if (t._status === -1) {
      var e = t._result, l = e();
      l.then(
        function(a) {
          (t._status === 0 || t._status === -1) && (t._status = 1, t._result = a, l.status === void 0 && (l.status = "fulfilled", l.value = a));
        },
        function(a) {
          (t._status === 0 || t._status === -1) && (t._status = 2, t._result = a, l.status === void 0 && (l.status = "rejected", l.reason = a));
        }
      ), t._status === -1 && (t._status = 0, t._result = l);
    }
    if (t._status === 1) return t._result.default;
    throw t._result;
  }
  var km = typeof reportError == "function" ? reportError : function(t) {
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
  function Lm(t) {
    var e = vt.T, l = {};
    l.types = e !== null ? e.types : null, vt.T = l;
    try {
      var a = t(), n = vt.S;
      n !== null && n(l, a), typeof a == "object" && a !== null && typeof a.then == "function" && a.then(_s, km);
    } catch (u) {
      km(u);
    } finally {
      e !== null && l.types !== null && (e.types = l.types), vt.T = e;
    }
  }
  function Ym(t) {
    var e = vt.T;
    if (e !== null) {
      var l = e.types;
      l === null ? e.types = [t] : l.indexOf(t) === -1 && l.push(t);
    } else Lm(Ym.bind(null, t));
  }
  var L1 = {
    map: ho,
    forEach: function(t, e, l) {
      ho(
        t,
        function() {
          e.apply(this, arguments);
        },
        l
      );
    },
    count: function(t) {
      var e = 0;
      return ho(t, function() {
        e++;
      }), e;
    },
    toArray: function(t) {
      return ho(t, function(e) {
        return e;
      }) || [];
    },
    only: function(t) {
      if (!ks(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  X.Activity = k1;
  X.Children = L1;
  X.Component = Un;
  X.Fragment = E1;
  X.Profiler = O1;
  X.PureComponent = As;
  X.StrictMode = z1;
  X.Suspense = D1;
  X.ViewTransition = B1;
  X.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = vt;
  X.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return vt.H.useMemoCache(t);
    }
  };
  X.addTransitionType = Ym;
  X.cache = function(t) {
    return function() {
      return t.apply(null, arguments);
    };
  };
  X.cacheSignal = function() {
    return null;
  };
  X.cloneElement = function(t, e, l) {
    if (t == null)
      throw Error(
        "The argument must be a React element, but you passed " + t + "."
      );
    var a = Um({}, t.props), n = t.key;
    if (e != null)
      for (u in e.key !== void 0 && (n = "" + e.key), e)
        !qm.call(e, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && e.ref === void 0 || (a[u] = e[u]);
    var u = arguments.length - 2;
    if (u === 1) a.children = l;
    else if (1 < u) {
      for (var i = Array(u), o = 0; o < u; o++)
        i[o] = arguments[o + 2];
      a.children = i;
    }
    return Ms(t.type, n, a);
  };
  X.createContext = function(t) {
    return t = {
      $$typeof: C1,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: _1,
      _context: t
    }, t;
  };
  X.createElement = function(t, e, l) {
    var a, n = {}, u = null;
    if (e != null)
      for (a in e.key !== void 0 && (u = "" + e.key), e)
        qm.call(e, a) && a !== "key" && a !== "__self" && a !== "__source" && (n[a] = e[a]);
    var i = arguments.length - 2;
    if (i === 1) n.children = l;
    else if (1 < i) {
      for (var o = Array(i), c = 0; c < i; c++)
        o[c] = arguments[c + 2];
      n.children = o;
    }
    if (t && t.defaultProps)
      for (a in i = t.defaultProps, i)
        n[a] === void 0 && (n[a] = i[a]);
    return Ms(t, u, n);
  };
  X.createRef = function() {
    return { current: null };
  };
  X.forwardRef = function(t) {
    return { $$typeof: A1, render: t };
  };
  X.isValidElement = ks;
  X.lazy = function(t) {
    return {
      $$typeof: Bm,
      _payload: { _status: -1, _result: t },
      _init: q1
    };
  };
  X.memo = function(t, e) {
    return {
      $$typeof: M1,
      type: t,
      compare: e === void 0 ? null : e
    };
  };
  X.startTransition = Lm;
  X.unstable_useCacheRefresh = function() {
    return vt.H.useCacheRefresh();
  };
  X.use = function(t) {
    return vt.H.use(t);
  };
  X.useActionState = function(t, e, l) {
    return vt.H.useActionState(t, e, l);
  };
  X.useCallback = function(t, e) {
    return vt.H.useCallback(t, e);
  };
  X.useContext = function(t) {
    return vt.H.useContext(t);
  };
  X.useDebugValue = function() {
  };
  X.useDeferredValue = function(t, e) {
    return vt.H.useDeferredValue(t, e);
  };
  X.useEffect = function(t, e) {
    return vt.H.useEffect(t, e);
  };
  X.useEffectEvent = function(t) {
    return vt.H.useEffectEvent(t);
  };
  X.useId = function() {
    return vt.H.useId();
  };
  X.useImperativeHandle = function(t, e, l) {
    return vt.H.useImperativeHandle(t, e, l);
  };
  X.useInsertionEffect = function(t, e) {
    return vt.H.useInsertionEffect(t, e);
  };
  X.useLayoutEffect = function(t, e) {
    return vt.H.useLayoutEffect(t, e);
  };
  X.useMemo = function(t, e) {
    return vt.H.useMemo(t, e);
  };
  X.useOptimistic = function(t, e) {
    return vt.H.useOptimistic(t, e);
  };
  X.useReducer = function(t, e, l) {
    return vt.H.useReducer(t, e, l);
  };
  X.useRef = function(t) {
    return vt.H.useRef(t);
  };
  X.useState = function(t) {
    return vt.H.useState(t);
  };
  X.useSyncExternalStore = function(t, e, l) {
    return vt.H.useSyncExternalStore(
      t,
      e,
      l
    );
  };
  X.useTransition = function() {
    return vt.H.useTransition();
  };
  X.version = "19.3.1";
});

// node_modules/react/index.js
var Zt = il((AT, Gm) => {
  "use strict";
  Gm.exports = jm();
});

// node_modules/react-dom/cjs/react-dom.production.js
var Vm = il((ee) => {
  "use strict";
  var Y1 = Zt();
  function Qm(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var l = 2; l < arguments.length; l++)
        e += "&args[]=" + encodeURIComponent(arguments[l]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function aa() {
  }
  var oe = {
    d: {
      f: aa,
      r: function() {
        throw Error(Qm(522));
      },
      D: aa,
      C: aa,
      L: aa,
      m: aa,
      X: aa,
      S: aa,
      M: aa
    },
    p: 0,
    findDOMNode: null
  }, j1 = /* @__PURE__ */ Symbol.for("react.portal"), G1 = /* @__PURE__ */ Symbol.for("react.recoverable"), Xm = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function X1(t, e, l) {
    var a = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: j1,
      key: a == null ? null : a === Xm ? Xm : "" + a,
      children: t,
      containerInfo: e,
      implementation: l
    };
  }
  var Ku = Y1.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function po(t, e) {
    if (t === "font") return "";
    if (typeof e == "string")
      return e === "use-credentials" ? e : "";
  }
  ee.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = oe;
  ee.browser = function(t) {
    return { $$typeof: G1, _reason: t };
  };
  ee.createPortal = function(t, e) {
    var l = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!e || e.nodeType !== 1 && e.nodeType !== 9 && e.nodeType !== 11)
      throw Error(Qm(299));
    return X1(t, e, null, l);
  };
  ee.flushSync = function(t) {
    var e = Ku.T, l = oe.p;
    try {
      if (Ku.T = null, oe.p = 2, t) return t();
    } finally {
      Ku.T = e, oe.p = l, oe.d.f();
    }
  };
  ee.preconnect = function(t, e) {
    typeof t == "string" && (e ? (e = e.crossOrigin, e = typeof e == "string" ? e === "use-credentials" ? e : "" : void 0) : e = null, oe.d.C(t, e));
  };
  ee.prefetchDNS = function(t) {
    typeof t == "string" && oe.d.D(t);
  };
  ee.preinit = function(t, e) {
    if (typeof t == "string" && e && typeof e.as == "string") {
      var l = e.as, a = po(l, e.crossOrigin), n = typeof e.integrity == "string" ? e.integrity : void 0, u = typeof e.fetchPriority == "string" ? e.fetchPriority : void 0;
      l === "style" ? oe.d.S(
        t,
        typeof e.precedence == "string" ? e.precedence : void 0,
        {
          crossOrigin: a,
          integrity: n,
          fetchPriority: u
        }
      ) : l === "script" && oe.d.X(t, {
        crossOrigin: a,
        integrity: n,
        fetchPriority: u,
        nonce: typeof e.nonce == "string" ? e.nonce : void 0
      });
    }
  };
  ee.preinitModule = function(t, e) {
    if (typeof t == "string")
      if (typeof e == "object" && e !== null) {
        if (e.as == null || e.as === "script") {
          var l = po(
            e.as,
            e.crossOrigin
          );
          oe.d.M(t, {
            crossOrigin: l,
            integrity: typeof e.integrity == "string" ? e.integrity : void 0,
            nonce: typeof e.nonce == "string" ? e.nonce : void 0,
            fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
          });
        }
      } else e == null && oe.d.M(t);
  };
  ee.preload = function(t, e) {
    if (typeof t == "string" && typeof e == "object" && e !== null && typeof e.as == "string") {
      var l = e.as, a = po(l, e.crossOrigin);
      oe.d.L(t, l, {
        crossOrigin: a,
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
  ee.preloadModule = function(t, e) {
    if (typeof t == "string")
      if (e) {
        var l = po(e.as, e.crossOrigin);
        oe.d.m(t, {
          as: typeof e.as == "string" && e.as !== "script" ? e.as : void 0,
          crossOrigin: l,
          integrity: typeof e.integrity == "string" ? e.integrity : void 0,
          nonce: typeof e.nonce == "string" ? e.nonce : void 0,
          fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
        });
      } else oe.d.m(t);
  };
  ee.requestFormReset = function(t) {
    oe.d.r(t);
  };
  ee.unstable_batchedUpdates = function(t, e) {
    return t(e);
  };
  ee.useFormState = function(t, e, l) {
    return Ku.H.useFormState(t, e, l);
  };
  ee.useFormStatus = function() {
    return Ku.H.useHostTransitionStatus();
  };
  ee.version = "19.3.1";
});

// node_modules/react-dom/index.js
var vo = il((MT, Km) => {
  "use strict";
  function Zm() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Zm);
      } catch (t) {
        console.error(t);
      }
  }
  Zm(), Km.exports = Vm();
});

// node_modules/scheduler/cjs/scheduler.production.js
var ah = il((Et) => {
  "use strict";
  function Rs(t, e) {
    var l = t.length;
    t.push(e);
    t: for (; 0 < l; ) {
      var a = l - 1 >>> 1, n = t[a];
      if (0 < go(n, e))
        t[a] = e, t[l] = n, l = a;
      else break t;
    }
  }
  function ol(t) {
    return t.length === 0 ? null : t[0];
  }
  function bo(t) {
    if (t.length === 0) return null;
    var e = t[0], l = t.pop();
    if (l !== e) {
      t[0] = l;
      t: for (var a = 0, n = t.length, u = n >>> 1; a < u; ) {
        var i = 2 * (a + 1) - 1, o = t[i], c = i + 1, s = t[c];
        if (0 > go(o, l))
          c < n && 0 > go(s, o) ? (t[a] = s, t[c] = l, a = c) : (t[a] = o, t[i] = l, a = i);
        else if (c < n && 0 > go(s, l))
          t[a] = s, t[c] = l, a = c;
        else break t;
      }
    }
    return e;
  }
  function go(t, e) {
    var l = t.sortIndex - e.sortIndex;
    return l !== 0 ? l : t.id - e.id;
  }
  Et.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? ($m = performance, Et.unstable_now = function() {
    return $m.now();
  }) : (Bs = Date, Jm = Bs.now(), Et.unstable_now = function() {
    return Bs.now() - Jm;
  });
  var $m, Bs, Jm, Ml = [], na = [], Q1 = 1, ke = null, le = 3, Us = !1, $u = !1, Ju = !1, Hs = !1, Im = typeof setTimeout == "function" ? setTimeout : null, Pm = typeof clearTimeout == "function" ? clearTimeout : null, Wm = typeof setImmediate < "u" ? setImmediate : null;
  function yo(t) {
    for (var e = ol(na); e !== null; ) {
      if (e.callback === null) bo(na);
      else if (e.startTime <= t)
        bo(na), e.sortIndex = e.expirationTime, Rs(Ml, e);
      else break;
      e = ol(na);
    }
  }
  function xs(t) {
    if (Ju = !1, yo(t), !$u)
      if (ol(Ml) !== null)
        $u = !0, Hn || (Hn = !0, Fu());
      else {
        var e = ol(na);
        e !== null && qs(xs, e.startTime - t);
      }
  }
  var Hn = !1, Wu = -1, th = 5, eh = -1;
  function lh() {
    return Hs ? !0 : !(Et.unstable_now() - eh < th);
  }
  function Fm() {
    if (Hs = !1, Hn) {
      var t = Et.unstable_now();
      eh = t;
      var e = !0;
      try {
        t: {
          $u = !1, Ju && (Ju = !1, Pm(Wu), Wu = -1), Us = !0;
          var l = le;
          try {
            e: {
              for (yo(t), ke = ol(Ml); ke !== null && !(ke.expirationTime > t && lh()); ) {
                var a = ke.callback;
                if (typeof a == "function") {
                  ke.callback = null, le = ke.priorityLevel;
                  var n = a(
                    ke.expirationTime <= t
                  );
                  if (t = Et.unstable_now(), typeof n == "function") {
                    ke.callback = n, yo(t), e = !0;
                    break e;
                  }
                  ke === ol(Ml) && bo(Ml), yo(t);
                } else bo(Ml);
                ke = ol(Ml);
              }
              if (ke !== null) e = !0;
              else {
                var u = ol(na);
                u !== null && qs(
                  xs,
                  u.startTime - t
                ), e = !1;
              }
            }
            break t;
          } finally {
            ke = null, le = l, Us = !1;
          }
          e = void 0;
        }
      } finally {
        e ? Fu() : Hn = !1;
      }
    }
  }
  var Fu;
  typeof Wm == "function" ? Fu = function() {
    Wm(Fm);
  } : Fu = function() {
    Im(Fm, 0);
  };
  var kT, BT;
  function qs(t, e) {
    Wu = Im(function() {
      t(Et.unstable_now());
    }, e);
  }
  Et.unstable_IdlePriority = 5;
  Et.unstable_ImmediatePriority = 1;
  Et.unstable_LowPriority = 4;
  Et.unstable_NormalPriority = 3;
  Et.unstable_Profiling = null;
  Et.unstable_UserBlockingPriority = 2;
  Et.unstable_cancelCallback = function(t) {
    t.callback = null;
  };
  Et.unstable_forceFrameRate = function(t) {
    0 > t || 125 < t ? console.error(
      "forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"
    ) : th = 0 < t ? Math.floor(1e3 / t) : 5;
  };
  Et.unstable_getCurrentPriorityLevel = function() {
    return le;
  };
  Et.unstable_next = function(t) {
    switch (le) {
      case 1:
      case 2:
      case 3:
        var e = 3;
        break;
      default:
        e = le;
    }
    var l = le;
    le = e;
    try {
      return t();
    } finally {
      le = l;
    }
  };
  Et.unstable_requestPaint = function() {
    Hs = !0;
  };
  Et.unstable_runWithPriority = function(t, e) {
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
    var l = le;
    le = t;
    try {
      return e();
    } finally {
      le = l;
    }
  };
  Et.unstable_scheduleCallback = function(t, e, l) {
    var a = Et.unstable_now();
    switch (typeof l == "object" && l !== null ? (l = l.delay, l = typeof l == "number" && 0 < l ? a + l : a) : l = a, t) {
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
    return n = l + n, t = {
      id: Q1++,
      callback: e,
      priorityLevel: t,
      startTime: l,
      expirationTime: n,
      sortIndex: -1
    }, l > a ? (t.sortIndex = l, Rs(na, t), ol(Ml) === null && t === ol(na) && (Ju ? (Pm(Wu), Wu = -1) : Ju = !0, qs(xs, l - a))) : (t.sortIndex = n, Rs(Ml, t), $u || Us || ($u = !0, Hn || (Hn = !0, Fu()))), t;
  };
  Et.unstable_shouldYield = lh;
  Et.unstable_wrapCallback = function(t) {
    var e = le;
    return function() {
      var l = le;
      le = e;
      try {
        return t.apply(this, arguments);
      } finally {
        le = l;
      }
    };
  };
});

// node_modules/scheduler/index.js
var uh = il((UT, nh) => {
  "use strict";
  nh.exports = ah();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var V0 = il((ts) => {
  "use strict";
  var Lt = uh(), Qp = Zt(), V1 = vo();
  function N(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var l = 2; l < arguments.length; l++)
        e += "&args[]=" + encodeURIComponent(arguments[l]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function Vp(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function qi(t) {
    for (var e = t, l = e; l && !l.alternate; )
      e = l, (e.flags & 4098) !== 0 && (t = e.return), l = e.return;
    for (; e.return; ) e = e.return;
    return e.tag === 3 ? t : null;
  }
  function Zp(t) {
    if (t.tag === 13) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Kp(t) {
    if (t.tag === 31) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function ih(t) {
    if (qi(t) !== t)
      throw Error(N(188));
  }
  function Z1(t) {
    var e = t.alternate;
    if (!e) {
      if (e = qi(t), e === null) throw Error(N(188));
      return e !== t ? null : t;
    }
    for (var l = t, a = e; ; ) {
      var n = l.return;
      if (n === null) break;
      var u = n.alternate;
      if (u === null) {
        if (a = n.return, a !== null) {
          l = a;
          continue;
        }
        break;
      }
      if (n.child === u.child) {
        for (u = n.child; u; ) {
          if (u === l) return ih(n), t;
          if (u === a) return ih(n), e;
          u = u.sibling;
        }
        throw Error(N(188));
      }
      if (l.return !== a.return) l = n, a = u;
      else {
        for (var i = !1, o = n.child; o; ) {
          if (o === l) {
            i = !0, l = n, a = u;
            break;
          }
          if (o === a) {
            i = !0, a = n, l = u;
            break;
          }
          o = o.sibling;
        }
        if (!i) {
          for (o = u.child; o; ) {
            if (o === l) {
              i = !0, l = u, a = n;
              break;
            }
            if (o === a) {
              i = !0, a = u, l = n;
              break;
            }
            o = o.sibling;
          }
          if (!i) throw Error(N(189));
        }
      }
      if (l.alternate !== a) throw Error(N(190));
    }
    if (l.tag !== 3) throw Error(N(188));
    return l.stateNode.current === l ? t : e;
  }
  function $p(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t;
    for (t = t.child; t !== null; ) {
      if (e = $p(t), e !== null) return e;
      t = t.sibling;
    }
    return null;
  }
  function ye(t, e, l, a, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && l(t, a, n, u) || (t.tag !== 22 || t.memoizedState === null) && (e || t.tag !== 5 && t.tag !== 27) && ye(
        t.child,
        e,
        l,
        a,
        n,
        u
      ))
        return !0;
      t = t.sibling;
    }
    return !1;
  }
  function vn(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function oh(t) {
    var e = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (e = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return e;
  }
  function Jp(t) {
    var e = [null, null], l = vn(t);
    return l === null || Wp(
      e,
      t,
      l.child,
      { foundSelf: !1 }
    ), e;
  }
  function Wp(t, e, l, a) {
    for (; l !== null; ) {
      if (l === e) a.foundSelf = !0;
      else if (l.tag === 5 || l.tag === 27 || l.tag === 6) {
        if (a.foundSelf) return t[1] = l, !0;
        t[0] = l;
      } else if ((l.tag !== 22 || l.memoizedState === null) && Wp(
        t,
        e,
        l.child,
        a
      ))
        return !0;
      l = l.sibling;
    }
    return !1;
  }
  function qt(t) {
    switch (t.tag) {
      case 5:
      case 27:
      case 6:
        return t.stateNode;
      case 3:
        return t.stateNode.containerInfo;
      default:
        throw Error(N(559));
    }
  }
  var Xn = null, gf = null;
  function K1(t, e, l) {
    return t === l ? !0 : t === e ? (Xn = t, !0) : !1;
  }
  function $1(t, e, l) {
    return t === l ? (gf = t, !1) : t === e ? (gf !== null && (Xn = t), !0) : !1;
  }
  function ch(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function yf(t, e, l) {
    for (var a = 0, n = t; n; n = l(n)) a++;
    n = 0;
    for (var u = e; u; u = l(u)) n++;
    for (; 0 < a - n; ) t = l(t), a--;
    for (; 0 < n - a; ) e = l(e), n--;
    for (; a--; ) {
      if (t === e || e !== null && t === e.alternate)
        return t;
      t = l(t), e = l(e);
    }
    return null;
  }
  var rt = Object.assign, J1 = /* @__PURE__ */ Symbol.for("react.element"), So = /* @__PURE__ */ Symbol.for("react.transitional.element"), ni = /* @__PURE__ */ Symbol.for("react.portal"), Qn = /* @__PURE__ */ Symbol.for("react.fragment"), Fp = /* @__PURE__ */ Symbol.for("react.strict_mode"), bf = /* @__PURE__ */ Symbol.for("react.profiler"), Ip = /* @__PURE__ */ Symbol.for("react.consumer"), ml = /* @__PURE__ */ Symbol.for("react.context"), Cr = /* @__PURE__ */ Symbol.for("react.forward_ref"), Sf = /* @__PURE__ */ Symbol.for("react.suspense"), Nf = /* @__PURE__ */ Symbol.for("react.suspense_list"), Ar = /* @__PURE__ */ Symbol.for("react.memo"), ca = /* @__PURE__ */ Symbol.for("react.lazy"), wf = /* @__PURE__ */ Symbol.for("react.activity"), W1 = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), F1 = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Tf = /* @__PURE__ */ Symbol.for("react.view_transition"), I1 = /* @__PURE__ */ Symbol.for("react.recoverable"), sh = Symbol.iterator;
  function Iu(t) {
    return t === null || typeof t != "object" ? null : (t = sh && t[sh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var P1 = /* @__PURE__ */ Symbol.for("react.client.reference");
  function Ef(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === P1 ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case Qn:
        return "Fragment";
      case bf:
        return "Profiler";
      case Fp:
        return "StrictMode";
      case Sf:
        return "Suspense";
      case Nf:
        return "SuspenseList";
      case wf:
        return "Activity";
      case Tf:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case ni:
          return "Portal";
        case ml:
          return t.displayName || "Context";
        case Ip:
          return (t._context.displayName || "Context") + ".Consumer";
        case Cr:
          var e = t.render;
          return t = t.displayName, t || (t = e.displayName || e.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case Ar:
          return e = t.displayName || null, e !== null ? e : Ef(t.type) || "Memo";
        case ca:
          e = t._payload, t = t._init;
          try {
            return Ef(t(e));
          } catch {
          }
      }
    return null;
  }
  var ui = Array.isArray, G = Qp.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, nt = V1.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, ln = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, zf = [], Vn = -1;
  function Sl(t) {
    return { current: t };
  }
  function Wt(t) {
    0 > Vn || (t.current = zf[Vn], zf[Vn] = null, Vn--);
  }
  function bt(t, e) {
    Vn++, zf[Vn] = t.current, t.current = e;
  }
  var gl = Sl(null), wi = Sl(null), ga = Sl(null), ic = Sl(null);
  function oc(t, e) {
    switch (bt(ga, e), bt(wi, t), bt(gl, null), e.nodeType) {
      case 9:
      case 11:
        t = (t = e.documentElement) && (t = t.namespaceURI) ? Tp(t) : 0;
        break;
      default:
        if (t = e.tagName, e = e.namespaceURI)
          e = Tp(e), t = S0(e, t);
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
    Wt(gl), bt(gl, t);
  }
  function ru() {
    Wt(gl), Wt(wi), Wt(ga);
  }
  function Of(t) {
    var e = t.memoizedState;
    e !== null && (Nu._currentValue = e.memoizedState, bt(ic, t)), e = gl.current;
    var l = S0(e, t.type);
    e !== l && (bt(wi, t), bt(gl, l));
  }
  function cc(t) {
    wi.current === t && (Wt(gl), Wt(wi)), ic.current === t && (Wt(ic), Nu._currentValue = ln);
  }
  var Ls, fh;
  function ia(t) {
    if (Ls === void 0)
      try {
        throw Error();
      } catch (l) {
        var e = l.stack.trim().match(/\n( *(at )?)/);
        Ls = e && e[1] || "", fh = -1 < l.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < l.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + Ls + t + fh;
  }
  var Ys = !1;
  function js(t, e) {
    if (!t || Ys) return "";
    Ys = !0;
    var l = Error.prepareStackTrace;
    Error.prepareStackTrace = void 0;
    try {
      var a = {
        DetermineComponentFrameRoot: function() {
          try {
            if (e) {
              var p = function() {
                throw Error();
              };
              if (Object.defineProperty(p.prototype, "props", {
                set: function() {
                  throw Error();
                }
              }), typeof Reflect == "object" && Reflect.construct) {
                try {
                  Reflect.construct(p, []);
                } catch (b) {
                  var d = b;
                }
                Reflect.construct(t, [], p);
              } else {
                try {
                  p.call();
                } catch (b) {
                  d = b;
                }
                p = !1;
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
                  }), p = !0, new t();
                } finally {
                  p && (h !== void 0 ? Object.defineProperty(t.prototype, "props", h) : delete t.prototype.props);
                }
              }
            } else {
              try {
                throw Error();
              } catch (b) {
                d = b;
              }
              (p = t()) && typeof p.catch == "function" && p.catch(function() {
              });
            }
          } catch (b) {
            if (b && d && typeof b.stack == "string")
              return [b.stack, d.stack];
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
      var u = a.DetermineComponentFrameRoot(), i = u[0], o = u[1];
      if (i && o) {
        var c = i.split(`
`), s = o.split(`
`);
        for (n = a = 0; a < c.length && !c[a].includes("DetermineComponentFrameRoot"); )
          a++;
        for (; n < s.length && !s[n].includes(
          "DetermineComponentFrameRoot"
        ); )
          n++;
        if (a === c.length || n === s.length)
          for (a = c.length - 1, n = s.length - 1; 1 <= a && 0 <= n && c[a] !== s[n]; )
            n--;
        for (; 1 <= a && 0 <= n; a--, n--)
          if (c[a] !== s[n]) {
            if (a !== 1 || n !== 1)
              do
                if (a--, n--, 0 > n || c[a] !== s[n]) {
                  var f = `
` + c[a].replace(" at new ", " at ");
                  return t.displayName && f.includes("<anonymous>") && (f = f.replace("<anonymous>", t.displayName)), f;
                }
              while (1 <= a && 0 <= n);
            break;
          }
      }
    } finally {
      Ys = !1, Error.prepareStackTrace = l;
    }
    return (l = t ? t.displayName || t.name : "") ? ia(l) : "";
  }
  function tb(t, e) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return ia(t.type);
      case 16:
        return ia("Lazy");
      case 13:
        return t.child !== e && e !== null ? ia("Suspense Fallback") : ia("Suspense");
      case 19:
        return ia("SuspenseList");
      case 0:
      case 15:
        return js(t.type, !1);
      case 11:
        return js(t.type.render, !1);
      case 1:
        return js(t.type, !0);
      case 31:
        return ia("Activity");
      case 30:
        return ia("ViewTransition");
      default:
        return "";
    }
  }
  function rh(t) {
    try {
      var e = "", l = null;
      do
        e += tb(t, l), l = t, t = t.return;
      while (t);
      return e;
    } catch (a) {
      return `
Error generating stack: ` + a.message + `
` + a.stack;
    }
  }
  var _f = Object.prototype.hasOwnProperty, Dr = Lt.unstable_scheduleCallback, Gs = Lt.unstable_cancelCallback, eb = Lt.unstable_shouldYield, lb = Lt.unstable_requestPaint, ze = Lt.unstable_now, ab = Lt.unstable_getCurrentPriorityLevel, Pp = Lt.unstable_ImmediatePriority, tv = Lt.unstable_UserBlockingPriority, sc = Lt.unstable_NormalPriority, nb = Lt.unstable_LowPriority, ev = Lt.unstable_IdlePriority, ub = Lt.log, ib = Lt.unstable_setDisableYieldValue, Li = null, Oe = null;
  function ra(t) {
    if (typeof ub == "function" && ib(t), Oe && typeof Oe.setStrictMode == "function")
      try {
        Oe.setStrictMode(Li, t);
      } catch {
      }
  }
  var _e = Math.clz32 ? Math.clz32 : sb, ob = Math.log, cb = Math.LN2;
  function sb(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (ob(t) / cb | 0) | 0;
  }
  var No = 256, wo = 262144, To = 4194304;
  function Fa(t) {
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
  function Uc(t, e, l) {
    var a = t.pendingLanes;
    if (a === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var o = a & 134217727;
    return o !== 0 ? (a = o & ~u, a !== 0 ? n = Fa(a) : (i &= o, i !== 0 ? n = Fa(i) : l || (l = o & ~t, l !== 0 && (n = Fa(l))))) : (o = a & ~u, o !== 0 ? n = Fa(o) : i !== 0 ? n = Fa(i) : l || (l = a & ~t, l !== 0 && (n = Fa(l)))), n === 0 ? 0 : e !== 0 && e !== n && (e & u) === 0 && (u = n & -n, l = e & -e, u >= l || u === 32 && (l & 4194048) !== 0) ? e : n;
  }
  function Yi(t, e) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & e) === 0;
  }
  function lv(t, e) {
    (e & 8) !== 0 && (e |= e & 32);
    var l = t.entangledLanes;
    if (l !== 0)
      for (t = t.entanglements, l &= e; 0 < l; ) {
        var a = 31 - _e(l), n = 1 << a;
        e |= t[a], l &= ~n;
      }
    return e;
  }
  function fb(t, e) {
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
  function av() {
    var t = To;
    return To <<= 1, (To & 62914560) === 0 && (To = 4194304), t;
  }
  function Xs(t) {
    for (var e = [], l = 0; 31 > l; l++) e.push(t);
    return e;
  }
  function ji(t, e) {
    t.pendingLanes |= e, e !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function rb(t, e, l, a, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = l, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= l, t.entangledLanes &= l, t.errorRecoveryDisabledLanes &= l, t.shellSuspendCounter = 0;
    var o = t.entanglements, c = t.expirationTimes, s = t.hiddenUpdates;
    for (l = i & ~l; 0 < l; ) {
      var f = 31 - _e(l), p = 1 << f;
      o[f] = 0, c[f] = -1;
      var d = s[f];
      if (d !== null)
        for (s[f] = null, f = 0; f < d.length; f++) {
          var h = d[f];
          h !== null && (h.lane &= -536870913);
        }
      l &= ~p;
    }
    a !== 0 && nv(t, a, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~e));
  }
  function nv(t, e, l) {
    t.pendingLanes |= e, t.suspendedLanes &= ~e;
    var a = 31 - _e(e);
    t.entangledLanes |= e, t.entanglements[a] = t.entanglements[a] | 1073741824 | l & 261930;
  }
  function uv(t, e) {
    var l = t.entangledLanes |= e;
    for (t = t.entanglements; l; ) {
      var a = 31 - _e(l), n = 1 << a;
      n & e | t[a] & e && (t[a] |= e), l &= ~n;
    }
  }
  function iv(t, e) {
    var l = e & -e;
    return l = (l & 42) !== 0 ? 1 : Mr(l), (l & (t.suspendedLanes | e)) !== 0 ? 0 : l;
  }
  function Mr(t) {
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
  function kr(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function ov() {
    var t = nt.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : G0(t.type));
  }
  function dh(t, e) {
    var l = nt.p;
    try {
      return nt.p = t, e();
    } finally {
      nt.p = l;
    }
  }
  var Ql = Math.random().toString(36).slice(2), $t = "__reactFiber$" + Ql, be = "__reactProps$" + Ql, Eu = "__reactContainer$" + Ql, mh = "__reactEvents$" + Ql, db = "__reactListeners$" + Ql, mb = "__reactHandles$" + Ql, hh = "__reactResources$" + Ql, Gi = "__reactMarker$" + Ql, fc = "__reactLoad$" + Ql;
  function Hc(t) {
    delete t[$t], delete t[be], delete t[db], delete t[mb];
  }
  function tn(t) {
    var e;
    if (e = t[$t]) return e;
    for (var l = t.parentNode; l; ) {
      if (e = l[Eu] || l[$t]) {
        if (l = e.alternate, e.child !== null || l !== null && l.child !== null)
          for (t = Mp(t); t !== null; ) {
            if (l = t[$t]) return l;
            t = Mp(t);
          }
        return e;
      }
      t = l, l = t.parentNode;
    }
    return null;
  }
  function zu(t) {
    if (t = t[$t] || t[Eu]) {
      var e = t.tag;
      if (e === 5 || e === 6 || e === 13 || e === 31 || e === 26 || e === 27 || e === 3)
        return t;
    }
    return null;
  }
  function ii(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t.stateNode;
    throw Error(N(33));
  }
  function eu(t) {
    var e = t[hh];
    return e || (e = t[hh] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), e;
  }
  function Qt(t) {
    t[Gi] = !0;
  }
  function cv(t) {
    t[fc] = void 0;
  }
  var sv = /* @__PURE__ */ new Set(), fv = {};
  function gn(t, e) {
    du(t, e), du(t + "Capture", e);
  }
  function du(t, e) {
    for (fv[t] = e, t = 0; t < e.length; t++)
      sv.add(e[t]);
  }
  var hb = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), ph = {}, vh = {};
  function pb(t) {
    return _f.call(vh, t) ? !0 : _f.call(ph, t) ? !1 : hb.test(t) ? vh[t] = !0 : (ph[t] = !0, !1);
  }
  var lt = !1;
  function gh() {
    var t = lt;
    return lt = !1, t;
  }
  function jo(t, e, l) {
    if (pb(e))
      if (l === null) t.removeAttribute(e);
      else {
        switch (typeof l) {
          case "undefined":
          case "function":
          case "symbol":
            t.removeAttribute(e);
            return;
          case "boolean":
            var a = e.toLowerCase().slice(0, 5);
            if (a !== "data-" && a !== "aria-") {
              t.removeAttribute(e);
              return;
            }
        }
        t.setAttribute(e, l);
      }
  }
  function Eo(t, e, l) {
    if (l === null) t.removeAttribute(e);
    else {
      switch (typeof l) {
        case "undefined":
        case "function":
        case "symbol":
        case "boolean":
          t.removeAttribute(e);
          return;
      }
      t.setAttribute(e, l);
    }
  }
  function kl(t, e, l, a) {
    if (a === null) t.removeAttribute(l);
    else {
      switch (typeof a) {
        case "undefined":
        case "function":
        case "symbol":
        case "boolean":
          t.removeAttribute(l);
          return;
      }
      t.setAttributeNS(e, l, a);
    }
  }
  function Ne(t) {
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
  function rv(t) {
    var e = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (e === "checkbox" || e === "radio");
  }
  function vb(t, e, l) {
    var a = Object.getOwnPropertyDescriptor(
      t.constructor.prototype,
      e
    );
    if (!t.hasOwnProperty(e) && typeof a < "u" && typeof a.get == "function" && typeof a.set == "function") {
      var n = a.get, u = a.set;
      return Object.defineProperty(t, e, {
        configurable: !0,
        get: function() {
          return n.call(this);
        },
        set: function(i) {
          l = "" + i, u.call(this, i);
        }
      }), Object.defineProperty(t, e, {
        enumerable: a.enumerable
      }), {
        getValue: function() {
          return l;
        },
        setValue: function(i) {
          l = "" + i;
        },
        stopTracking: function() {
          t._valueTracker = null, delete t[e];
        }
      };
    }
  }
  function Cf(t) {
    if (!t._valueTracker) {
      var e = rv(t) ? "checked" : "value";
      t._valueTracker = vb(
        t,
        e,
        "" + t[e]
      );
    }
  }
  function dv(t) {
    if (!t) return !1;
    var e = t._valueTracker;
    if (!e) return !0;
    var l = e.getValue(), a = "";
    return t && (a = rv(t) ? t.checked ? "true" : "false" : t.value), t = a, t !== l ? (e.setValue(t), !0) : !1;
  }
  var gb = /[\n"\\]/g;
  function xe(t) {
    return t.replace(
      gb,
      function(e) {
        return "\\" + e.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function Af(t, e, l, a, n, u, i, o) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), e != null ? i === "number" ? (e === 0 && t.value === "" || t.value != e) && (t.value = "" + Ne(e)) : t.value !== "" + Ne(e) && (t.value = "" + Ne(e)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), e != null ? i === "number" && t.value == e ? Qs(t, Ne(t.value)) : Qs(t, Ne(e)) : l != null ? Qs(t, Ne(l)) : a != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), o != null && typeof o != "function" && typeof o != "symbol" && typeof o != "boolean" ? t.name = "" + Ne(o) : t.removeAttribute("name");
  }
  function mv(t, e, l, a, n, u, i, o) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), e != null || l != null) {
      if (!(u !== "submit" && u !== "reset" || e != null)) {
        Cf(t);
        return;
      }
      l = l != null ? "" + Ne(l) : "", e = e != null ? "" + Ne(e) : l, o || e === t.value || (t.value = e), t.defaultValue = e;
    }
    a = a ?? n, a = typeof a != "function" && typeof a != "symbol" && !!a, t.checked = o ? t.checked : !!a, t.defaultChecked = !!a, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), Cf(t);
  }
  function Qs(t, e) {
    t.defaultValue !== "" + e && (t.defaultValue = "" + e);
  }
  function lu(t, e, l, a) {
    if (t = t.options, e) {
      e = {};
      for (var n = 0; n < l.length; n++)
        e["$" + l[n]] = !0;
      for (l = 0; l < t.length; l++)
        n = e.hasOwnProperty("$" + t[l].value), t[l].selected !== n && (t[l].selected = n), n && a && (t[l].defaultSelected = !0);
    } else {
      for (l = "" + Ne(l), e = null, n = 0; n < t.length; n++) {
        if (t[n].value === l) {
          t[n].selected = !0, a && (t[n].defaultSelected = !0);
          return;
        }
        e !== null || t[n].disabled || (e = t[n]);
      }
      e !== null && (e.selected = !0);
    }
  }
  function hv(t, e, l) {
    if (e != null && (e = "" + Ne(e), e !== t.value && (t.value = e), l == null)) {
      t.defaultValue !== e && (t.defaultValue = e);
      return;
    }
    t.defaultValue = l != null ? "" + Ne(l) : "";
  }
  function pv(t, e, l, a) {
    if (e == null) {
      if (a != null) {
        if (l != null) throw Error(N(92));
        if (ui(a)) {
          if (1 < a.length) throw Error(N(93));
          a = a[0];
        }
        l = a;
      }
      l == null && (l = ""), e = l;
    }
    l = Ne(e), t.defaultValue = l, a = t.textContent, a === l && a !== "" && a !== null && (t.value = a), Cf(t);
  }
  function mu(t, e) {
    if (e) {
      var l = t.firstChild;
      if (l && l === t.lastChild && l.nodeType === 3) {
        l.nodeValue = e;
        return;
      }
    }
    t.textContent = e;
  }
  var yb = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function yh(t, e, l) {
    var a = e.indexOf("--") === 0;
    l == null || typeof l == "boolean" || l === "" ? a ? t.setProperty(e, "") : e === "float" ? t.cssFloat = "" : t[e] = "" : a ? t.setProperty(e, l) : typeof l != "number" || l === 0 || yb.has(e) ? e === "float" ? t.cssFloat = l : t[e] = ("" + l).trim() : t[e] = l + "px";
  }
  function vv(t, e, l) {
    if (e != null && typeof e != "object")
      throw Error(N(62));
    if (t = t.style, l != null) {
      for (var a in l)
        !l.hasOwnProperty(a) || e != null && e.hasOwnProperty(a) || (a.indexOf("--") === 0 ? t.setProperty(a, "") : a === "float" ? t.cssFloat = "" : t[a] = "", lt = !0);
      for (var n in e)
        a = e[n], e.hasOwnProperty(n) && l[n] !== a && (yh(t, n, a), lt = !0);
    } else
      for (var u in e)
        e.hasOwnProperty(u) && yh(t, u, e[u]);
  }
  function Br(t) {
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
  var bb = /* @__PURE__ */ new Map([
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
  ]), Sb = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function Go(t) {
    return Sb.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function hl() {
  }
  var Df = null;
  function Rr(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var Zn = null, au = null;
  function bh(t) {
    var e = zu(t);
    if (e && (t = e.stateNode)) {
      var l = t[be] || null;
      t: switch (t = e.stateNode, e.type) {
        case "input":
          if (Af(
            t,
            l.value,
            l.defaultValue,
            l.defaultValue,
            l.checked,
            l.defaultChecked,
            l.type,
            l.name
          ), e = l.name, l.type === "radio" && e != null) {
            for (l = t; l.parentNode; ) l = l.parentNode;
            for (l = l.querySelectorAll(
              'input[name="' + xe(
                "" + e
              ) + '"][type="radio"]'
            ), e = 0; e < l.length; e++) {
              var a = l[e];
              if (a !== t && a.form === t.form) {
                var n = a[be] || null;
                if (!n) throw Error(N(90));
                Af(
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
            for (e = 0; e < l.length; e++)
              a = l[e], a.form === t.form && dv(a);
          }
          break t;
        case "textarea":
          hv(t, l.value, l.defaultValue);
          break t;
        case "select":
          e = l.value, e != null && lu(t, !!l.multiple, e, !1);
      }
    }
  }
  var Vs = !1;
  function gv(t, e, l) {
    if (Vs) return t(e, l);
    Vs = !0;
    try {
      var a = t(e);
      return a;
    } finally {
      if (Vs = !1, (Zn !== null || au !== null) && (Wc(), Zn && (e = Zn, t = au, au = Zn = null, bh(e), t)))
        for (e = 0; e < t.length; e++) bh(t[e]);
    }
  }
  function Ti(t, e) {
    var l = t.stateNode;
    if (l === null) return null;
    var a = l[be] || null;
    if (a === null) return null;
    l = a[e];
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
        (a = !a.disabled) || (t = t.type, a = !(t === "button" || t === "input" || t === "select" || t === "textarea")), t = !a;
        break t;
      default:
        t = !1;
    }
    if (t) return null;
    if (l && typeof l != "function")
      throw Error(
        N(231, e, typeof l)
      );
    return l;
  }
  var ql = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), Mf = !1;
  if (ql)
    try {
      xn = {}, Object.defineProperty(xn, "passive", {
        get: function() {
          Mf = !0;
        }
      }), window.addEventListener("test", xn, xn), window.removeEventListener("test", xn, xn);
    } catch {
      Mf = !1;
    }
  var xn, da = null, Ur = null, Xo = null;
  function yv() {
    if (Xo) return Xo;
    var t, e = Ur, l = e.length, a, n = "value" in da ? da.value : da.textContent, u = n.length;
    for (t = 0; t < l && e[t] === n[t]; t++) ;
    var i = l - t;
    for (a = 1; a <= i && e[l - a] === n[u - a]; a++) ;
    return Xo = n.slice(t, 1 < a ? 1 - a : void 0);
  }
  function Qo(t) {
    var e = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && e === 13 && (t = 13)) : t = e, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function zo() {
    return !0;
  }
  function Sh() {
    return !1;
  }
  function re(t) {
    function e(l, a, n, u, i) {
      this._reactName = l, this._targetInst = n, this.type = a, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var o in t)
        t.hasOwnProperty(o) && (l = t[o], this[o] = l ? l(u) : u[o]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? zo : Sh, this.isPropagationStopped = Sh, this;
    }
    return rt(e.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var l = this.nativeEvent;
        l && (l.preventDefault ? l.preventDefault() : typeof l.returnValue != "unknown" && (l.returnValue = !1), this.isDefaultPrevented = zo);
      },
      stopPropagation: function() {
        var l = this.nativeEvent;
        l && (l.stopPropagation ? l.stopPropagation() : typeof l.cancelBubble != "unknown" && (l.cancelBubble = !0), this.isPropagationStopped = zo);
      },
      persist: function() {
      },
      isPersistent: zo
    }), e;
  }
  var ka = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, xc = re(ka), Xi = rt({}, ka, { view: 0, detail: 0 }), Nb = re(Xi), Zs, Ks, Pu, qc = rt({}, Xi, {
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
    getModifierState: Hr,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== Pu && (Pu && t.type === "mousemove" ? (Zs = t.screenX - Pu.screenX, Ks = t.screenY - Pu.screenY) : Ks = Zs = 0, Pu = t), Zs);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : Ks;
    }
  }), Nh = re(qc), wb = rt({}, qc, { dataTransfer: 0 }), Tb = re(wb), Eb = rt({}, Xi, { relatedTarget: 0 }), $s = re(Eb), zb = rt({}, ka, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), Ob = re(zb), _b = rt({}, ka, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), Cb = re(_b), Ab = rt({}, ka, { data: 0 }), wh = re(Ab), Db = {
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
  }, Mb = {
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
  }, kb = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function Bb(t) {
    var e = this.nativeEvent;
    return e.getModifierState ? e.getModifierState(t) : (t = kb[t]) ? !!e[t] : !1;
  }
  function Hr() {
    return Bb;
  }
  var Rb = rt({}, Xi, {
    key: function(t) {
      if (t.key) {
        var e = Db[t.key] || t.key;
        if (e !== "Unidentified") return e;
      }
      return t.type === "keypress" ? (t = Qo(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? Mb[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: Hr,
    charCode: function(t) {
      return t.type === "keypress" ? Qo(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? Qo(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), Ub = re(Rb), Hb = rt({}, qc, {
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
  }), Th = re(Hb), xb = rt({}, ka, { submitter: 0 }), qb = re(xb), Lb = rt({}, Xi, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: Hr
  }), Yb = re(Lb), jb = rt({}, ka, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), Gb = re(jb), Xb = rt({}, qc, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), Qb = re(Xb), Vb = rt({}, ka, {
    newState: 0,
    oldState: 0,
    source: 0
  }), Zb = re(Vb), Kb = [9, 13, 27, 32], xr = ql && "CompositionEvent" in window, si = null;
  ql && "documentMode" in document && (si = document.documentMode);
  var $b = ql && "TextEvent" in window && !si, bv = ql && (!xr || si && 8 < si && 11 >= si), Eh = " ", zh = !1;
  function Sv(t, e) {
    switch (t) {
      case "keyup":
        return Kb.indexOf(e.keyCode) !== -1;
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
  function Nv(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var Kn = !1;
  function Jb(t, e) {
    switch (t) {
      case "compositionend":
        return Nv(e);
      case "keypress":
        return e.which !== 32 ? null : (zh = !0, Eh);
      case "textInput":
        return t = e.data, t === Eh && zh ? null : t;
      default:
        return null;
    }
  }
  function Wb(t, e) {
    if (Kn)
      return t === "compositionend" || !xr && Sv(t, e) ? (t = yv(), Xo = Ur = da = null, Kn = !1, t) : null;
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
        return bv && e.locale !== "ko" ? null : e.data;
      default:
        return null;
    }
  }
  var Fb = {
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
  function Oh(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e === "input" ? !!Fb[t.type] : e === "textarea";
  }
  function wv(t, e, l, a) {
    Zn ? au ? au.push(a) : au = [a] : Zn = a, e = kc(e, "onChange"), 0 < e.length && (l = new xc(
      "onChange",
      "change",
      null,
      l,
      a
    ), t.push({ event: l, listeners: e }));
  }
  var fi = null, Ei = null;
  function Ib(t) {
    g0(t, 0);
  }
  function Lc(t) {
    var e = ii(t);
    if (dv(e)) return t;
  }
  function _h(t, e) {
    if (t === "change") return e;
  }
  var Tv = !1;
  ql && (ql ? (_o = "oninput" in document, _o || (Js = document.createElement("div"), Js.setAttribute("oninput", "return;"), _o = typeof Js.oninput == "function"), Oo = _o) : Oo = !1, Tv = Oo && (!document.documentMode || 9 < document.documentMode));
  var Oo, _o, Js;
  function Ch() {
    fi && (fi.detachEvent("onpropertychange", Ev), Ei = fi = null);
  }
  function Ev(t) {
    if (t.propertyName === "value" && Lc(Ei)) {
      var e = [];
      wv(
        e,
        Ei,
        t,
        Rr(t)
      ), gv(Ib, e);
    }
  }
  function Pb(t, e, l) {
    t === "focusin" ? (Ch(), fi = e, Ei = l, fi.attachEvent("onpropertychange", Ev)) : t === "focusout" && Ch();
  }
  function tS(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return Lc(Ei);
  }
  function eS(t, e) {
    if (t === "click") return Lc(e);
  }
  function lS(t, e) {
    if (t === "input" || t === "change")
      return Lc(e);
  }
  function aS(t, e) {
    return t === e && (t !== 0 || 1 / t === 1 / e) || t !== t && e !== e;
  }
  var Ae = typeof Object.is == "function" ? Object.is : aS;
  function zi(t, e) {
    if (Ae(t, e)) return !0;
    if (typeof t != "object" || t === null || typeof e != "object" || e === null)
      return !1;
    var l = Object.keys(t), a = Object.keys(e);
    if (l.length !== a.length) return !1;
    for (a = 0; a < l.length; a++) {
      var n = l[a];
      if (!_f.call(e, n) || !Ae(t[n], e[n]))
        return !1;
    }
    return !0;
  }
  function kf(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function Ah(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function Dh(t, e) {
    var l = Ah(t);
    t = 0;
    for (var a; l; ) {
      if (l.nodeType === 3) {
        if (a = t + l.textContent.length, t <= e && a >= e)
          return { node: l, offset: e - t };
        t = a;
      }
      t: {
        for (; l; ) {
          if (l.nextSibling) {
            l = l.nextSibling;
            break t;
          }
          l = l.parentNode;
        }
        l = void 0;
      }
      l = Ah(l);
    }
  }
  function zv(t, e) {
    return t && e ? t === e ? !0 : t && t.nodeType === 3 ? !1 : e && e.nodeType === 3 ? zv(t, e.parentNode) : "contains" in t ? t.contains(e) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(e) & 16) : !1 : !1;
  }
  function Ov(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var e = kf(t.document); e instanceof t.HTMLIFrameElement; ) {
      try {
        var l = typeof e.contentWindow.location.href == "string";
      } catch {
        l = !1;
      }
      if (l) t = e.contentWindow;
      else break;
      e = kf(t.document);
    }
    return e;
  }
  function qr(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e && (e === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || e === "textarea" || t.contentEditable === "true");
  }
  var nS = ql && "documentMode" in document && 11 >= document.documentMode, $n = null, Bf = null, ri = null, Rf = !1;
  function Mh(t, e, l) {
    var a = l.window === l ? l.document : l.nodeType === 9 ? l : l.ownerDocument;
    Rf || $n == null || $n !== kf(a) || (a = $n, "selectionStart" in a && qr(a) ? a = { start: a.selectionStart, end: a.selectionEnd } : (a = (a.ownerDocument && a.ownerDocument.defaultView || window).getSelection(), a = {
      anchorNode: a.anchorNode,
      anchorOffset: a.anchorOffset,
      focusNode: a.focusNode,
      focusOffset: a.focusOffset
    }), ri && zi(ri, a) || (ri = a, a = kc(Bf, "onSelect"), 0 < a.length && (e = new xc(
      "onSelect",
      "select",
      null,
      e,
      l
    ), t.push({ event: e, listeners: a }), e.target = $n)));
  }
  function Ja(t, e) {
    var l = {};
    return l[t.toLowerCase()] = e.toLowerCase(), l["Webkit" + t] = "webkit" + e, l["Moz" + t] = "moz" + e, l;
  }
  var Jn = {
    animationend: Ja("Animation", "AnimationEnd"),
    animationiteration: Ja("Animation", "AnimationIteration"),
    animationstart: Ja("Animation", "AnimationStart"),
    transitionrun: Ja("Transition", "TransitionRun"),
    transitionstart: Ja("Transition", "TransitionStart"),
    transitioncancel: Ja("Transition", "TransitionCancel"),
    transitionend: Ja("Transition", "TransitionEnd")
  }, Ws = {}, _v = {};
  ql && (_v = document.createElement("div").style, "AnimationEvent" in window || (delete Jn.animationend.animation, delete Jn.animationiteration.animation, delete Jn.animationstart.animation), "TransitionEvent" in window || delete Jn.transitionend.transition);
  function yn(t) {
    if (Ws[t]) return Ws[t];
    if (!Jn[t]) return t;
    var e = Jn[t], l;
    for (l in e)
      if (e.hasOwnProperty(l) && l in _v)
        return Ws[t] = e[l];
    return t;
  }
  var Cv = yn("animationend"), Av = yn("animationiteration"), Dv = yn("animationstart"), uS = yn("transitionrun"), iS = yn("transitionstart"), oS = yn("transitioncancel"), Mv = yn("transitionend"), kv = /* @__PURE__ */ new Map(), Uf = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  Uf.push("scrollEnd");
  function Pe(t, e) {
    kv.set(t, e), gn(e, [t]);
  }
  var cS = 0;
  function Ll(t, e) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (e.autoName !== null) return e.autoName;
    t = Ie.identifierPrefix;
    var l = cS++;
    return t = "_" + t + "t_" + l.toString(32) + "_", e.autoName = t;
  }
  function kh(t) {
    if (t == null || typeof t == "string")
      return t;
    var e = null, l = fu;
    if (l !== null)
      for (var a = 0; a < l.length; a++) {
        var n = t[l[a]];
        if (n != null) {
          if (n === "none") return "none";
          e = e == null ? n : e + (" " + n);
        }
      }
    return e ?? t.default;
  }
  function Vl(t, e) {
    return t = kh(t), e = kh(e), e == null ? t === "auto" ? null : t : e === "auto" ? null : e;
  }
  var rc = typeof reportError == "function" ? reportError : function(t) {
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
  }, Re = [], Wn = 0, Lr = 0;
  function Yc() {
    for (var t = Wn, e = Lr = Wn = 0; e < t; ) {
      var l = Re[e];
      Re[e++] = null;
      var a = Re[e];
      Re[e++] = null;
      var n = Re[e];
      Re[e++] = null;
      var u = Re[e];
      if (Re[e++] = null, a !== null && n !== null) {
        var i = a.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), a.pending = n;
      }
      u !== 0 && Bv(l, n, u);
    }
  }
  function jc(t, e, l, a) {
    Re[Wn++] = t, Re[Wn++] = e, Re[Wn++] = l, Re[Wn++] = a, Lr |= a, t.lanes |= a, t = t.alternate, t !== null && (t.lanes |= a);
  }
  function Yr(t, e, l, a) {
    return jc(t, e, l, a), dc(t);
  }
  function bn(t, e) {
    return jc(t, null, null, e), dc(t);
  }
  function Bv(t, e, l) {
    t.lanes |= l;
    var a = t.alternate;
    a !== null && (a.lanes |= l);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= l, a = u.alternate, a !== null && (a.childLanes |= l), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && e !== null && (n = 31 - _e(l), t = u.hiddenUpdates, a = t[n], a === null ? t[n] = [e] : a.push(e), e.lane = l | 536870912), u) : null;
  }
  function dc(t) {
    if (50 < Ni)
      throw Ni = 0, tc = null, Error(N(185));
    for (var e = t.return; e !== null; )
      t = e, e = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var Fn = {};
  function sS(t, e, l, a) {
    this.tag = t, this.key = l, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = e, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = a, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function ve(t, e, l, a) {
    return new sS(t, e, l, a);
  }
  function jr(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function Hl(t, e) {
    var l = t.alternate;
    return l === null ? (l = ve(
      t.tag,
      e,
      t.key,
      t.mode
    ), l.elementType = t.elementType, l.type = t.type, l.stateNode = t.stateNode, l.alternate = t, t.alternate = l) : (l.pendingProps = e, l.type = t.type, l.flags = 0, l.subtreeFlags = 0, l.deletions = null), l.flags = t.flags & 1206910976, l.childLanes = t.childLanes, l.lanes = t.lanes, l.child = t.child, l.memoizedProps = t.memoizedProps, l.memoizedState = t.memoizedState, l.updateQueue = t.updateQueue, e = t.dependencies, l.dependencies = e === null ? null : { lanes: e.lanes, firstContext: e.firstContext }, l.sibling = t.sibling, l.index = t.index, l.ref = t.ref, l.refCleanup = t.refCleanup, l;
  }
  function Rv(t, e) {
    t.flags &= 1206910978;
    var l = t.alternate;
    return l === null ? (t.childLanes = 0, t.lanes = e, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = l.childLanes, t.lanes = l.lanes, t.child = l.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = l.memoizedProps, t.memoizedState = l.memoizedState, t.updateQueue = l.updateQueue, t.type = l.type, e = l.dependencies, t.dependencies = e === null ? null : {
      lanes: e.lanes,
      firstContext: e.firstContext
    }), t;
  }
  function Vo(t, e, l, a, n, u) {
    var i = 0;
    if (a = t, typeof a == "function") jr(a) && (i = 1);
    else if (typeof a == "string")
      i = UN(
        t,
        l,
        gl.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (a) {
        case wf:
          return t = ve(31, l, e, n), t.elementType = wf, t.lanes = u, t;
        case Qn:
          return an(l.children, n, u, e);
        case Fp:
          i = 8, n |= 24;
          break;
        case bf:
          return t = ve(12, l, e, n | 2), t.elementType = bf, t.lanes = u, t;
        case Sf:
          return t = ve(13, l, e, n), t.elementType = Sf, t.lanes = u, t;
        case Nf:
          return t = ve(19, l, e, n), t.elementType = Nf, t.lanes = u, t;
        case W1:
        case Tf:
          return t = n | 32, t = ve(30, l, e, t), t.elementType = Tf, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof a == "object" && a !== null)
            switch (a.$$typeof) {
              case ml:
                i = 10;
                break t;
              case Ip:
                i = 9;
                break t;
              case Cr:
                i = 11;
                break t;
              case Ar:
                i = 14;
                break t;
              case ca:
                i = 16, a = null;
                break t;
            }
          i = 29, l = Error(
            N(130, t === null ? "null" : typeof t, "")
          ), a = null;
      }
    return e = ve(i, l, e, n), e.elementType = t, e.type = a, e.lanes = u, e;
  }
  function an(t, e, l, a) {
    return t = ve(7, t, a, e), t.lanes = l, t;
  }
  function Fs(t, e, l) {
    return t = ve(6, t, null, e), t.lanes = l, t;
  }
  function Uv(t) {
    var e = ve(18, null, null, 0);
    return e.stateNode = t, e;
  }
  function Is(t, e, l) {
    return e = ve(
      4,
      t.children !== null ? t.children : [],
      t.key,
      e
    ), e.lanes = l, e.stateNode = {
      containerInfo: t.containerInfo,
      pendingChildren: null,
      implementation: t.implementation
    }, e;
  }
  var Bh = /* @__PURE__ */ new WeakMap();
  function qe(t, e) {
    if (typeof t == "object" && t !== null) {
      var l = Bh.get(t);
      return l !== void 0 ? l : (e = {
        value: t,
        source: e,
        stack: rh(e)
      }, Bh.set(t, e), e);
    }
    return {
      value: t,
      source: e,
      stack: rh(e)
    };
  }
  var In = [], Pn = 0, mc = null, Oi = 0, Ue = [], He = 0, _a = null, pl = 1, vl = "";
  function Rl(t, e) {
    In[Pn++] = Oi, In[Pn++] = mc, mc = t, Oi = e;
  }
  function Hv(t, e, l) {
    Ue[He++] = pl, Ue[He++] = vl, Ue[He++] = _a, _a = t;
    var a = pl;
    t = vl;
    var n = 32 - _e(a) - 1;
    a &= ~(1 << n), l += 1;
    var u = 32 - _e(e) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (a & (1 << i) - 1).toString(32), a >>= i, n -= i, pl = 1 << 32 - _e(e) + n | l << n | a, vl = u + t;
    } else
      pl = 1 << u | l << n | a, vl = t;
  }
  function Gc(t) {
    t.return !== null && (Rl(t, 1), Hv(t, 1, 0));
  }
  function Gr(t) {
    for (; t === mc; )
      mc = In[--Pn], In[Pn] = null, Oi = In[--Pn], In[Pn] = null;
    for (; t === _a; )
      _a = Ue[--He], Ue[He] = null, vl = Ue[--He], Ue[He] = null, pl = Ue[--He], Ue[He] = null;
  }
  function xv(t, e) {
    Ue[He++] = pl, Ue[He++] = vl, Ue[He++] = _a, pl = e.id, vl = e.overflow, _a = t;
  }
  var Vt = null, yt = null, $ = !1, ya = null, Le = !1, Hf = Error(N(519));
  function Ca(t) {
    var e = Error(
      N(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw _i(qe(e, t)), Hf;
  }
  function Rh(t) {
    var e = t.stateNode, l = t.type, a = t.memoizedProps;
    switch (e[$t] = t, e[be] = a, l) {
      case "dialog":
        F("cancel", e), F("close", e);
        break;
      case "iframe":
      case "object":
      case "embed":
        F("load", e);
        break;
      case "video":
      case "audio":
        for (l = 0; l < Mi.length; l++)
          F(Mi[l], e);
        break;
      case "source":
        F("error", e);
        break;
      case "img":
      case "image":
      case "link":
        F("error", e), F("load", e);
        break;
      case "details":
        F("toggle", e);
        break;
      case "input":
        F("invalid", e), mv(
          e,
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
        F("invalid", e);
        break;
      case "textarea":
        F("invalid", e), pv(e, a.value, a.defaultValue, a.children);
    }
    l = a.children, typeof l != "string" && typeof l != "number" && typeof l != "bigint" || e.textContent === "" + l || a.suppressHydrationWarning === !0 || b0(e.textContent, l) ? (a.popover != null && (F("beforetoggle", e), F("toggle", e)), a.onScroll != null && F("scroll", e), a.onScrollEnd != null && F("scrollend", e), a.onClick != null && (e.onclick = hl), e = !0) : e = !1, e || Ca(t, !0);
  }
  function hc(t) {
    for (Vt = t.return; Vt; )
      switch (Vt.tag) {
        case 5:
        case 31:
        case 13:
          Le = !1;
          return;
        case 27:
        case 3:
          Le = !0;
          return;
        default:
          Vt = Vt.return;
      }
  }
  function qn(t) {
    if (t !== Vt) return !1;
    if (!$) return hc(t), $ = !0, !1;
    var e = t.tag, l;
    if ((l = e !== 3 && e !== 27) && ((l = e === 5) && (l = t.type, l = !(l !== "form" && l !== "button") || Sr(t.type, t.memoizedProps)), l = !l), l && yt && Ca(t), hc(t), e === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      yt = Dp(t);
    } else if (e === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      yt = Dp(t);
    } else
      e === 27 ? (e = yt, Ba(t.type) ? (t = Er, Er = null, yt = t) : yt = e) : yt = Vt ? Ye(t.stateNode.nextSibling) : null;
    return !0;
  }
  function cn() {
    yt = Vt = null, $ = !1;
  }
  function Ps() {
    var t = ya;
    return t !== null && (he === null ? he = t : he.push.apply(
      he,
      t
    ), ya = null), t;
  }
  function _i(t) {
    ya === null ? ya = [t] : ya.push(t);
  }
  var xf = Sl(null), Sn = null, Ul = null;
  function ma(t, e, l) {
    bt(xf, e._currentValue), e._currentValue = l;
  }
  function xl(t) {
    t._currentValue = xf.current, Wt(xf);
  }
  function Zo(t, e, l) {
    for (; t !== null; ) {
      var a = t.alternate;
      if ((t.childLanes & e) !== e ? (t.childLanes |= e, a !== null && (a.childLanes |= e)) : a !== null && (a.childLanes & e) !== e && (a.childLanes |= e), t === l) break;
      t = t.return;
    }
  }
  function qf(t, e, l, a) {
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
              u.lanes |= l, o = u.alternate, o !== null && (o.lanes |= l), Zo(
                u.return,
                l,
                t
              ), a || (i = null);
              break t;
            }
          u = o.next;
        }
      } else if (n.tag === 18) {
        if (i = n.return, i === null) throw Error(N(341));
        i.lanes |= l, u = i.alternate, u !== null && (u.lanes |= l), Zo(i, l, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= l, i = n.alternate, i !== null && (i.lanes |= l), Zo(
          n.return,
          l,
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
  function sn(t, e, l, a) {
    t = null;
    for (var n = e, u = !1; n !== null; ) {
      if (!u) {
        if ((n.flags & 524288) !== 0) u = !0;
        else if ((n.flags & 262144) !== 0) break;
      }
      if (n.tag === 10) {
        var i = n.alternate;
        if (i === null) throw Error(N(387));
        if (i = i.memoizedProps, i !== null) {
          var o = n.type;
          Ae(n.pendingProps.value, i.value) || (t !== null ? t.push(o) : t = [o]);
        }
      } else if (n === ic.current) {
        if (i = n.alternate, i === null) throw Error(N(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(Nu) : t = [Nu]);
      }
      n = n.return;
    }
    return t !== null && qf(
      e,
      t,
      l,
      a
    ), e.flags |= 262144, t !== null;
  }
  function pc(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!Ae(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function fn(t) {
    Sn = t, Ul = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function Jt(t) {
    return qv(Sn, t);
  }
  function Co(t, e) {
    return Sn === null && fn(t), qv(t, e);
  }
  function qv(t, e) {
    var l = e._currentValue;
    if (e = { context: e, memoizedValue: l, next: null }, Ul === null) {
      if (t === null) throw Error(N(308));
      Ul = e, t.dependencies = { lanes: 0, firstContext: e }, t.flags |= 524288;
    } else Ul = Ul.next = e;
    return l;
  }
  var fS = typeof AbortController < "u" ? AbortController : function() {
    var t = [], e = this.signal = {
      aborted: !1,
      addEventListener: function(l, a) {
        t.push(a);
      }
    };
    this.abort = function() {
      e.aborted = !0, t.forEach(function(l) {
        return l();
      });
    };
  }, rS = Lt.unstable_scheduleCallback, dS = Lt.unstable_NormalPriority, Ut = {
    $$typeof: ml,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function Xr() {
    return {
      controller: new fS(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function Qi(t) {
    t.refCount--, t.refCount === 0 && rS(dS, function() {
      t.controller.abort();
    });
  }
  function Uh(t, e) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var l = t.transitionTypes;
      for (l === null && (l = t.transitionTypes = []), t = 0; t < e.length; t++) {
        var a = e[t];
        l.indexOf(a) === -1 && l.push(a);
      }
    }
  }
  var oi = null;
  function mS(t) {
    var e = t.transitionTypes;
    return t.transitionTypes = null, e;
  }
  var di = null, Lf = 0, rn = 0, nu = null;
  function hS(t, e) {
    if (di === null) {
      var l = di = [];
      Lf = 0, rn = gd(), nu = {
        status: "pending",
        value: void 0,
        then: function(a) {
          l.push(a);
        }
      };
    }
    return Lf++, e.then(Hh, Hh), e;
  }
  function Hh() {
    if (--Lf === 0 && (oi = null, di !== null)) {
      nu !== null && (nu.status = "fulfilled");
      var t = di;
      di = null, rn = 0, nu = null;
      for (var e = 0; e < t.length; e++) (0, t[e])();
    }
  }
  function pS(t, e) {
    var l = [], a = {
      status: "pending",
      value: null,
      reason: null,
      then: function(n) {
        l.push(n);
      }
    };
    return t.then(
      function() {
        a.status = "fulfilled", a.value = e;
        for (var n = 0; n < l.length; n++) (0, l[n])(e);
      },
      function(n) {
        for (a.status = "rejected", a.reason = n, n = 0; n < l.length; n++)
          (0, l[n])(void 0);
      }
    ), a;
  }
  var xh = G.S;
  G.S = function(t, e) {
    if (l0 = ze(), typeof e == "object" && e !== null && typeof e.then == "function" && hS(t, e), oi !== null)
      for (var l = yu; l !== null; )
        Uh(l, oi), l = l.next;
    if (l = t.types, l !== null) {
      for (var a = yu; a !== null; )
        Uh(a, l), a = a.next;
      if (rn !== 0) {
        a = oi, a === null && (a = oi = []);
        for (var n = 0; n < l.length; n++) {
          var u = l[n];
          a.indexOf(u) === -1 && a.push(u);
        }
      }
    }
    xh !== null && xh(t, e);
  };
  var nn = Sl(null);
  function Qr() {
    var t = nn.current;
    return t !== null ? t : ft.pooledCache;
  }
  function Ko(t, e) {
    e === null ? bt(nn, nn.current) : bt(nn, e.pool);
  }
  function Lv() {
    var t = Qr();
    return t === null ? null : { parent: Ut._currentValue, pool: t };
  }
  var Ou = Error(N(460)), Vr = Error(N(474)), Xc = Error(N(542)), vc = { then: function() {
  } };
  function qh(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function Yv(t, e, l) {
    switch (l = t[l], l === void 0 ? t.push(e) : l !== e && (e.then(hl, hl), e = l), e.status) {
      case "fulfilled":
        return e.value;
      case "rejected":
        throw t = e.reason, Yh(t), t === void 0 && !("reason" in e) ? Error(N(600)) : t;
      default:
        if (typeof e.status == "string") e.then(hl, hl);
        else {
          if (t = ft, t !== null && 100 < t.shellSuspendCounter)
            throw Error(N(482));
          t = e, t.status = "pending", t.then(
            function(a) {
              if (e.status === "pending") {
                var n = e;
                n.status = "fulfilled", n.value = a;
              }
            },
            function(a) {
              if (e.status === "pending") {
                var n = e;
                n.status = "rejected", n.reason = a;
              }
            }
          );
        }
        switch (e.status) {
          case "fulfilled":
            return e.value;
          case "rejected":
            throw t = e.reason, Yh(t), t;
        }
        throw un = e, Ou;
    }
  }
  function Ia(t) {
    try {
      var e = t._init;
      return e(t._payload);
    } catch (l) {
      throw l !== null && typeof l == "object" && typeof l.then == "function" ? (un = l, Ou) : l;
    }
  }
  var un = null;
  function Lh() {
    if (un === null) throw Error(N(459));
    var t = un;
    return un = null, t;
  }
  function Yh(t) {
    if (t === Ou || t === Xc)
      throw Error(N(483));
  }
  var uu = null, Ci = 0;
  function Ao(t) {
    var e = Ci;
    return Ci += 1, uu === null && (uu = []), Yv(uu, t, e);
  }
  function ua(t, e) {
    e = e.props.ref, t.ref = e !== void 0 ? e : null;
  }
  function Do(t, e) {
    throw e.$$typeof === J1 ? Error(N(525)) : (t = Object.prototype.toString.call(e), Error(
      N(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(e).join(", ") + "}" : t
      )
    ));
  }
  function jv(t) {
    function e(m, r) {
      if (t) {
        var v = m.deletions;
        v === null ? (m.deletions = [r], m.flags |= 16) : v.push(r);
      }
    }
    function l(m, r) {
      if (!t) return null;
      for (; r !== null; )
        e(m, r), r = r.sibling;
      return null;
    }
    function a(m) {
      for (var r = /* @__PURE__ */ new Map(); m !== null; )
        m.key === null ? r.set(m.index, m) : r.set(m.key, m), m = m.sibling;
      return r;
    }
    function n(m, r) {
      return m = Hl(m, r), m.index = 0, m.sibling = null, m;
    }
    function u(m, r, v) {
      return m.index = v, t ? (v = m.alternate, v !== null ? (v = v.index, v < r ? (m.flags |= 2, r) : v) : (m.flags |= 134217730, r)) : (m.flags |= 1048576, r);
    }
    function i(m) {
      return t && m.alternate === null && (m.flags |= 134217730), m;
    }
    function o(m, r, v, y) {
      return r === null || r.tag !== 6 ? (r = Fs(v, m.mode, y), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function c(m, r, v, y) {
      var z = v.type;
      return z === Qn ? (m = f(
        m,
        r,
        v.props.children,
        y,
        v.key
      ), ua(m, v), m) : r !== null && (r.elementType === z || typeof z == "object" && z !== null && z.$$typeof === ca && Ia(z) === r.type) ? (r = n(r, v.props), ua(r, v), r.return = m, r) : (r = Vo(
        v.type,
        v.key,
        v.props,
        null,
        m.mode,
        y
      ), ua(r, v), r.return = m, r);
    }
    function s(m, r, v, y) {
      return r === null || r.tag !== 4 || r.stateNode.containerInfo !== v.containerInfo || r.stateNode.implementation !== v.implementation ? (r = Is(v, m.mode, y), r.return = m, r) : (r = n(r, v.children || []), r.return = m, r);
    }
    function f(m, r, v, y, z) {
      return r === null || r.tag !== 7 ? (r = an(
        v,
        m.mode,
        y,
        z
      ), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function p(m, r, v) {
      if (typeof r == "string" && r !== "" || typeof r == "number" || typeof r == "bigint")
        return r = Fs(
          "" + r,
          m.mode,
          v
        ), r.return = m, r;
      if (typeof r == "object" && r !== null) {
        switch (r.$$typeof) {
          case So:
            return v = Vo(
              r.type,
              r.key,
              r.props,
              null,
              m.mode,
              v
            ), ua(v, r), v.return = m, v;
          case ni:
            return r = Is(
              r,
              m.mode,
              v
            ), r.return = m, r;
          case ca:
            return r = Ia(r), p(m, r, v);
        }
        if (ui(r) || Iu(r))
          return r = an(
            r,
            m.mode,
            v,
            null
          ), r.return = m, r;
        if (typeof r.then == "function")
          return p(m, Ao(r), v);
        if (r.$$typeof === ml)
          return p(
            m,
            Co(m, r),
            v
          );
        Do(m, r);
      }
      return null;
    }
    function d(m, r, v, y) {
      var z = r !== null ? r.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return z !== null ? null : o(m, r, "" + v, y);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case So:
            return v.key === z ? c(m, r, v, y) : null;
          case ni:
            return v.key === z ? s(m, r, v, y) : null;
          case ca:
            return v = Ia(v), d(m, r, v, y);
        }
        if (ui(v) || Iu(v))
          return z !== null ? null : f(m, r, v, y, null);
        if (typeof v.then == "function")
          return d(
            m,
            r,
            Ao(v),
            y
          );
        if (v.$$typeof === ml)
          return d(
            m,
            r,
            Co(m, v),
            y
          );
        Do(m, v);
      }
      return null;
    }
    function h(m, r, v, y, z) {
      if (typeof y == "string" && y !== "" || typeof y == "number" || typeof y == "bigint")
        return m = m.get(v) || null, o(r, m, "" + y, z);
      if (typeof y == "object" && y !== null) {
        switch (y.$$typeof) {
          case So:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, c(r, m, y, z);
          case ni:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, s(r, m, y, z);
          case ca:
            return y = Ia(y), h(
              m,
              r,
              v,
              y,
              z
            );
        }
        if (ui(y) || Iu(y))
          return m = m.get(v) || null, f(r, m, y, z, null);
        if (typeof y.then == "function")
          return h(
            m,
            r,
            v,
            Ao(y),
            z
          );
        if (y.$$typeof === ml)
          return h(
            m,
            r,
            v,
            Co(r, y),
            z
          );
        Do(r, y);
      }
      return null;
    }
    function b(m, r, v, y) {
      for (var z = null, U = null, A = r, T = r = 0, Y = null; A !== null && T < v.length; T++) {
        A.index > T ? (Y = A, A = null) : Y = A.sibling;
        var j = d(
          m,
          A,
          v[T],
          y
        );
        if (j === null) {
          A === null && (A = Y);
          break;
        }
        t && A && j.alternate === null && e(m, A), r = u(j, r, T), U === null ? z = j : U.sibling = j, U = j, A = Y;
      }
      if (T === v.length)
        return l(m, A), $ && Rl(m, T), z;
      if (A === null) {
        for (; T < v.length; T++)
          A = p(m, v[T], y), A !== null && (r = u(
            A,
            r,
            T
          ), U === null ? z = A : U.sibling = A, U = A);
        return $ && Rl(m, T), z;
      }
      for (A = a(A); T < v.length; T++)
        Y = h(
          A,
          m,
          T,
          v[T],
          y
        ), Y !== null && (t && (j = Y.alternate, j !== null && A.delete(j.key === null ? T : j.key)), r = u(
          Y,
          r,
          T
        ), U === null ? z = Y : U.sibling = Y, U = Y);
      return t && A.forEach(function(Tt) {
        return e(m, Tt);
      }), $ && Rl(m, T), z;
    }
    function O(m, r, v, y) {
      if (v == null) throw Error(N(151));
      for (var z = null, U = null, A = r, T = r = 0, Y = null, j = v.next(); A !== null && !j.done; T++, j = v.next()) {
        A.index > T ? (Y = A, A = null) : Y = A.sibling;
        var Tt = d(m, A, j.value, y);
        if (Tt === null) {
          A === null && (A = Y);
          break;
        }
        t && A && Tt.alternate === null && e(m, A), r = u(Tt, r, T), U === null ? z = Tt : U.sibling = Tt, U = Tt, A = Y;
      }
      if (j.done)
        return l(m, A), $ && Rl(m, T), z;
      if (A === null) {
        for (; !j.done; T++, j = v.next())
          j = p(m, j.value, y), j !== null && (r = u(j, r, T), U === null ? z = j : U.sibling = j, U = j);
        return $ && Rl(m, T), z;
      }
      for (A = a(A); !j.done; T++, j = v.next())
        j = h(A, m, T, j.value, y), j !== null && (t && (Y = j.alternate, Y !== null && A.delete(
          Y.key === null ? T : Y.key
        )), r = u(j, r, T), U === null ? z = j : U.sibling = j, U = j);
      return t && A.forEach(function(ie) {
        return e(m, ie);
      }), $ && Rl(m, T), z;
    }
    function k(m, r, v, y) {
      if (typeof v == "object" && v !== null && v.type === Qn && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case So:
            t: {
              for (var z = v.key; r !== null; ) {
                if (r.key === z) {
                  if (z = v.type, z === Qn) {
                    if (r.tag === 7) {
                      l(
                        m,
                        r.sibling
                      ), y = n(
                        r,
                        v.props.children
                      ), ua(y, v), y.return = m, m = y;
                      break t;
                    }
                  } else if (r.elementType === z || typeof z == "object" && z !== null && z.$$typeof === ca && Ia(z) === r.type) {
                    l(
                      m,
                      r.sibling
                    ), y = n(r, v.props), ua(y, v), y.return = m, m = y;
                    break t;
                  }
                  l(m, r);
                  break;
                } else e(m, r);
                r = r.sibling;
              }
              v.type === Qn ? (y = an(
                v.props.children,
                m.mode,
                y,
                v.key
              ), ua(y, v), y.return = m, m = y) : (y = Vo(
                v.type,
                v.key,
                v.props,
                null,
                m.mode,
                y
              ), ua(y, v), y.return = m, m = y);
            }
            return i(m);
          case ni:
            t: {
              for (z = v.key; r !== null; ) {
                if (r.key === z)
                  if (r.tag === 4 && r.stateNode.containerInfo === v.containerInfo && r.stateNode.implementation === v.implementation) {
                    l(
                      m,
                      r.sibling
                    ), y = n(r, v.children || []), y.return = m, m = y;
                    break t;
                  } else {
                    l(m, r);
                    break;
                  }
                else e(m, r);
                r = r.sibling;
              }
              y = Is(v, m.mode, y), y.return = m, m = y;
            }
            return i(m);
          case ca:
            return v = Ia(v), k(
              m,
              r,
              v,
              y
            );
        }
        if (ui(v))
          return b(
            m,
            r,
            v,
            y
          );
        if (Iu(v)) {
          if (z = Iu(v), typeof z != "function") throw Error(N(150));
          return v = z.call(v), O(
            m,
            r,
            v,
            y
          );
        }
        if (typeof v.then == "function")
          return k(
            m,
            r,
            Ao(v),
            y
          );
        if (v.$$typeof === ml)
          return k(
            m,
            r,
            Co(m, v),
            y
          );
        Do(m, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, r !== null && r.tag === 6 ? (l(m, r.sibling), y = n(r, v), y.return = m, m = y) : (l(m, r), y = Fs(v, m.mode, y), y.return = m, m = y), i(m)) : l(m, r);
    }
    return function(m, r, v, y) {
      try {
        Ci = 0;
        var z = k(
          m,
          r,
          v,
          y
        );
        return uu = null, z;
      } catch (A) {
        if (A === Ou || A === Xc) throw A;
        var U = ve(29, A, null, m.mode);
        return U.lanes = y, U.return = m, U;
      }
    };
  }
  var dn = jv(!0), Gv = jv(!1), sa = !1;
  function Zr(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function Yf(t, e) {
    t = t.updateQueue, e.updateQueue === t && (e.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function ba(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function Sa(t, e, l) {
    var a = t.updateQueue;
    if (a === null) return null;
    if (a = a.shared, (at & 2) !== 0) {
      var n = a.pending;
      return n === null ? e.next = e : (e.next = n.next, n.next = e), a.pending = e, e = dc(t), Bv(t, null, l), e;
    }
    return jc(t, a, e, l), dc(t);
  }
  function mi(t, e, l) {
    if (e = e.updateQueue, e !== null && (e = e.shared, (l & 4194048) !== 0)) {
      var a = e.lanes;
      a &= t.pendingLanes, l |= a, e.lanes = l, uv(t, l);
    }
  }
  function tf(t, e) {
    var l = t.updateQueue, a = t.alternate;
    if (a !== null && (a = a.updateQueue, l === a)) {
      var n = null, u = null;
      if (l = l.firstBaseUpdate, l !== null) {
        do {
          var i = {
            lane: l.lane,
            tag: l.tag,
            payload: l.payload,
            callback: null,
            next: null
          };
          u === null ? n = u = i : u = u.next = i, l = l.next;
        } while (l !== null);
        u === null ? n = u = e : u = u.next = e;
      } else n = u = e;
      l = {
        baseState: a.baseState,
        firstBaseUpdate: n,
        lastBaseUpdate: u,
        shared: a.shared,
        callbacks: a.callbacks
      }, t.updateQueue = l;
      return;
    }
    t = l.lastBaseUpdate, t === null ? l.firstBaseUpdate = e : t.next = e, l.lastBaseUpdate = e;
  }
  var jf = !1;
  function hi() {
    if (jf) {
      var t = nu;
      if (t !== null) throw t;
    }
  }
  function pi(t, e, l, a) {
    jf = !1;
    var n = t.updateQueue;
    sa = !1;
    var u = n.firstBaseUpdate, i = n.lastBaseUpdate, o = n.shared.pending;
    if (o !== null) {
      n.shared.pending = null;
      var c = o, s = c.next;
      c.next = null, i === null ? u = s : i.next = s, i = c;
      var f = t.alternate;
      f !== null && (f = f.updateQueue, o = f.lastBaseUpdate, o !== i && (o === null ? f.firstBaseUpdate = s : o.next = s, f.lastBaseUpdate = c));
    }
    if (u !== null) {
      var p = n.baseState;
      i = 0, f = s = c = null, o = u;
      do {
        var d = o.lane & -536870913, h = d !== o.lane;
        if (h ? (P & d) === d : (a & d) === d) {
          d !== 0 && d === rn && (jf = !0), f !== null && (f = f.next = {
            lane: 0,
            tag: o.tag,
            payload: o.payload,
            callback: null,
            next: null
          });
          t: {
            var b = t, O = o;
            d = e;
            var k = l;
            switch (O.tag) {
              case 1:
                if (b = O.payload, typeof b == "function") {
                  p = b.call(k, p, d);
                  break t;
                }
                p = b;
                break t;
              case 3:
                b.flags = b.flags & -65537 | 128;
              case 0:
                if (b = O.payload, d = typeof b == "function" ? b.call(k, p, d) : b, d == null) break t;
                p = rt({}, p, d);
                break t;
              case 2:
                sa = !0;
            }
          }
          d = o.callback, d !== null && (t.flags |= 64, h && (t.flags |= 8192), h = n.callbacks, h === null ? n.callbacks = [d] : h.push(d));
        } else
          h = {
            lane: d,
            tag: o.tag,
            payload: o.payload,
            callback: o.callback,
            next: null
          }, f === null ? (s = f = h, c = p) : f = f.next = h, i |= d;
        if (o = o.next, o === null) {
          if (o = n.shared.pending, o === null)
            break;
          h = o, o = h.next, h.next = null, n.lastBaseUpdate = h, n.shared.pending = null;
        }
      } while (!0);
      f === null && (c = p), n.baseState = c, n.firstBaseUpdate = s, n.lastBaseUpdate = f, u === null && (n.shared.lanes = 0), Ma |= i, t.lanes = i, t.memoizedState = p;
    }
  }
  function Xv(t, e) {
    if (typeof t != "function")
      throw Error(N(191, t));
    t.call(e);
  }
  function Qv(t, e) {
    var l = t.callbacks;
    if (l !== null)
      for (t.callbacks = null, t = 0; t < l.length; t++)
        Xv(l[t], e);
  }
  var Aa = Sl(null), gc = Sl(0);
  function jh(t, e) {
    t = Xl, bt(gc, t), bt(Aa, e), Xl = t | e.baseLanes;
  }
  function Gf() {
    bt(gc, Xl), bt(Aa, Aa.current);
  }
  function Kr() {
    Xl = gc.current, Wt(Aa), Wt(gc);
  }
  var Pt = Sl(null), ae = null;
  function Na(t) {
    var e = t.alternate;
    bt(Ft, Ft.current & 1), bt(Pt, t), ae === null && (e === null || Aa.current !== null || e.memoizedState !== null) && (ae = t);
  }
  function Xf(t) {
    bt(Ft, Ft.current), bt(Pt, t), ae === null && (ae = t);
  }
  function Vv(t) {
    t.tag === 22 ? (bt(Ft, Ft.current), bt(Pt, t), ae === null && (ae = t)) : wa();
  }
  function wa() {
    bt(Ft, Ft.current), bt(Pt, Pt.current);
  }
  function we(t) {
    Wt(Pt), ae === t && (ae = null), Wt(Ft);
  }
  var Ft = Sl(0);
  function Ai(t, e) {
    bt(Pt, Pt.current), bt(Ft, e);
  }
  function $r(t) {
    Wt(Ft), Wt(Pt), ae === t && (ae = null);
  }
  function yc(t) {
    for (var e = t; e !== null; ) {
      if (e.tag === 13) {
        var l = e.memoizedState;
        if (l !== null && (l = l.dehydrated, l === null || Tr(l) || Nd(l)))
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
  var Yl = 0, Z = null, st = null, Rt = null, bc = !1, iu = !1, mn = !1, Sc = 0, Di = 0, ou = null, vS = 0;
  function At() {
    throw Error(N(321));
  }
  function Jr(t, e) {
    if (e === null) return !1;
    for (var l = 0; l < e.length && l < t.length; l++)
      if (!Ae(t[l], e[l])) return !1;
    return !0;
  }
  function Wr(t, e, l, a, n, u) {
    return Yl = u, Z = e, e.memoizedState = null, e.updateQueue = null, e.lanes = 0, G.H = t === null || t.memoizedState === null ? wg : Tg, mn = !1, u = l(a, n), mn = !1, iu && (u = Kv(
      e,
      l,
      a,
      n
    )), Zv(t), u;
  }
  function Zv(t) {
    G.H = Nc;
    var e = st !== null && st.next !== null;
    if (Yl = 0, Rt = st = Z = null, bc = !1, Di = 0, ou = null, e) throw Error(N(300));
    t === null || Ht || (t = t.dependencies, t !== null && pc(t) && (Ht = !0));
  }
  function Kv(t, e, l, a) {
    Z = t;
    var n = 0;
    do {
      if (iu && (ou = null), Di = 0, iu = !1, 25 <= n) throw Error(N(301));
      if (n += 1, Rt = st = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      G.H = ES, u = e(l, a);
    } while (iu);
    return u;
  }
  function gS() {
    var t = G.H, e = t.useState()[0];
    return e = typeof e.then == "function" ? Vi(e) : e, t = t.useState()[0], (st !== null ? st.memoizedState : null) !== t && (Z.flags |= 1024), e;
  }
  function Fr() {
    var t = Sc !== 0;
    return Sc = 0, t;
  }
  function Ir(t, e, l) {
    e.updateQueue = t.updateQueue, e.flags &= -2053, t.lanes &= ~l;
  }
  function Pr(t) {
    if (bc) {
      for (t = t.memoizedState; t !== null; ) {
        var e = t.queue;
        e !== null && (e.pending = null), t = t.next;
      }
      bc = !1;
    }
    Yl = 0, Rt = st = Z = null, iu = !1, Di = Sc = 0, ou = null;
  }
  function fe() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Rt === null ? Z.memoizedState = Rt = t : Rt = Rt.next = t, Rt;
  }
  function kt() {
    if (st === null) {
      var t = Z.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = st.next;
    var e = Rt === null ? Z.memoizedState : Rt.next;
    if (e !== null)
      Rt = e, st = t;
    else {
      if (t === null)
        throw Z.alternate === null ? Error(N(467)) : Error(N(310));
      st = t, t = {
        memoizedState: st.memoizedState,
        baseState: st.baseState,
        baseQueue: st.baseQueue,
        queue: st.queue,
        next: null
      }, Rt === null ? Z.memoizedState = Rt = t : Rt = Rt.next = t;
    }
    return Rt;
  }
  function Qc() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function Vi(t) {
    var e = Di;
    return Di += 1, ou === null && (ou = []), t = Yv(ou, t, e), e = Z, (Rt === null ? e.memoizedState : Rt.next) === null && (e = e.alternate, G.H = e === null || e.memoizedState === null ? wg : Tg), t;
  }
  function Vc(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return Vi(t);
      if (t.$$typeof === I1) return;
      if (t.$$typeof === ml) return Jt(t);
    }
    throw Error(N(438, String(t)));
  }
  function td(t) {
    var e = null, l = Z.updateQueue;
    if (l !== null && (e = l.memoCache), e == null) {
      var a = Z.alternate;
      a !== null && (a = a.updateQueue, a !== null && (a = a.memoCache, a != null && (e = {
        data: a.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (e == null && (e = { data: [], index: 0 }), l === null && (l = Qc(), Z.updateQueue = l), l.memoCache = e, l = e.data[e.index], l === void 0)
      for (l = e.data[e.index] = Array(t), a = 0; a < t; a++)
        l[a] = F1;
    return e.index++, l;
  }
  function jl(t, e) {
    return typeof e == "function" ? e(t) : e;
  }
  function $o(t) {
    var e = kt();
    return ed(e, st, t);
  }
  function ed(t, e, l) {
    var a = t.queue;
    if (a === null) throw Error(N(311));
    a.lastRenderedReducer = l;
    var n = t.baseQueue, u = a.pending;
    if (u !== null) {
      if (n !== null) {
        var i = n.next;
        n.next = u.next, u.next = i;
      }
      e.baseQueue = n = u, a.pending = null;
    }
    if (u = t.baseState, n === null) t.memoizedState = u;
    else {
      e = n.next;
      var o = i = null, c = null, s = e, f = !1;
      do {
        var p = s.lane & -536870913;
        if (p !== s.lane ? (P & p) === p : (Yl & p) === p) {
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
            }), p === rn && (f = !0);
          else if ((Yl & d) === d) {
            s = s.next, d === rn && (f = !0);
            continue;
          } else
            p = {
              lane: 0,
              revertLane: s.revertLane,
              gesture: null,
              action: s.action,
              hasEagerState: s.hasEagerState,
              eagerState: s.eagerState,
              next: null
            }, c === null ? (o = c = p, i = u) : c = c.next = p, Z.lanes |= d, Ma |= d;
          p = s.action, mn && l(u, p), u = s.hasEagerState ? s.eagerState : l(u, p);
        } else
          d = {
            lane: p,
            revertLane: s.revertLane,
            gesture: s.gesture,
            action: s.action,
            hasEagerState: s.hasEagerState,
            eagerState: s.eagerState,
            next: null
          }, c === null ? (o = c = d, i = u) : c = c.next = d, Z.lanes |= p, Ma |= p;
        s = s.next;
      } while (s !== null && s !== e);
      if (c === null ? i = u : c.next = o, !Ae(u, t.memoizedState) && (Ht = !0, f && (l = nu, l !== null)))
        throw l;
      t.memoizedState = u, t.baseState = i, t.baseQueue = c, a.lastRenderedState = u;
    }
    return n === null && (a.lanes = 0), [t.memoizedState, a.dispatch];
  }
  function ef(t) {
    var e = kt(), l = e.queue;
    if (l === null) throw Error(N(311));
    l.lastRenderedReducer = t;
    var a = l.dispatch, n = l.pending, u = e.memoizedState;
    if (n !== null) {
      l.pending = null;
      var i = n = n.next;
      do
        u = t(u, i.action), i = i.next;
      while (i !== n);
      Ae(u, e.memoizedState) || (Ht = !0), e.memoizedState = u, e.baseQueue === null && (e.baseState = u), l.lastRenderedState = u;
    }
    return [u, a];
  }
  function $v(t, e, l) {
    var a = Z, n = kt(), u = $;
    if (u) {
      if (l === void 0) throw Error(N(407));
      l = l();
    } else l = e();
    var i = !Ae(
      (st || n).memoizedState,
      l
    );
    if (i && (n.memoizedState = l, Ht = !0), n = n.queue, ld(Fv.bind(null, a, n, t), [
      t
    ]), t = n.getSnapshot !== e || i || Rt !== null && (Rt.memoizedState.tag & 1) !== 0, hu(
      t ? 9 : 8,
      { destroy: void 0 },
      Wv.bind(null, a, n, l, e),
      null
    ), t) {
      if (a.flags |= 2048, ft === null) throw Error(N(349));
      u || (Yl & 127) !== 0 || Jv(a, e, l);
    }
    return l;
  }
  function Jv(t, e, l) {
    t.flags |= 16384, t = { getSnapshot: e, value: l }, e = Z.updateQueue, e === null ? (e = Qc(), Z.updateQueue = e, e.stores = [t]) : (l = e.stores, l === null ? e.stores = [t] : l.push(t));
  }
  function Wv(t, e, l, a) {
    e.value = l, e.getSnapshot = a, Iv(e) && Pv(t);
  }
  function Fv(t, e, l) {
    return l(function() {
      Iv(e) && Pv(t);
    });
  }
  function Iv(t) {
    var e = t.getSnapshot;
    t = t.value;
    try {
      var l = e();
      return !Ae(t, l);
    } catch {
      return !0;
    }
  }
  function Pv(t) {
    var e = bn(t, 2);
    e !== null && ge(e, t, 2);
  }
  function Qf(t) {
    var e = fe();
    if (typeof t == "function") {
      var l = t;
      if (t = l(), mn) {
        ra(!0);
        try {
          l();
        } finally {
          ra(!1);
        }
      }
    }
    return e.memoizedState = e.baseState = t, e.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: jl,
      lastRenderedState: t
    }, e;
  }
  function tg(t, e, l, a) {
    return t.baseState = l, ed(
      t,
      st,
      typeof a == "function" ? a : jl
    );
  }
  function yS(t, e, l, a, n) {
    if (Kc(t)) throw Error(N(485));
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
      G.T !== null ? l(!0) : u.isTransition = !1, a(u), l = e.pending, l === null ? (u.next = e.pending = u, eg(e, u)) : (u.next = l.next, e.pending = l.next = u);
    }
  }
  function eg(t, e) {
    var l = e.action, a = e.payload, n = t.state;
    if (e.isTransition) {
      var u = G.T, i = {};
      i.types = u !== null ? u.types : null, G.T = i;
      try {
        var o = l(n, a), c = G.S;
        c !== null && c(i, o), Gh(t, e, o);
      } catch (s) {
        Vf(t, e, s);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), G.T = u;
      }
    } else
      try {
        u = l(n, a), Gh(t, e, u);
      } catch (s) {
        Vf(t, e, s);
      }
  }
  function Gh(t, e, l) {
    l !== null && typeof l == "object" && typeof l.then == "function" ? l.then(
      function(a) {
        Xh(t, e, a);
      },
      function(a) {
        return Vf(t, e, a);
      }
    ) : Xh(t, e, l);
  }
  function Xh(t, e, l) {
    e.status = "fulfilled", e.value = l, lg(e), t.state = l, e = t.pending, e !== null && (l = e.next, l === e ? t.pending = null : (l = l.next, e.next = l, eg(t, l)));
  }
  function Vf(t, e, l) {
    var a = t.pending;
    if (t.pending = null, a !== null) {
      a = a.next;
      do
        e.status = "rejected", e.reason = l, lg(e), e = e.next;
      while (e !== a);
    }
    t.action = null;
  }
  function lg(t) {
    t = t.listeners;
    for (var e = 0; e < t.length; e++) (0, t[e])();
  }
  function ag(t, e) {
    return e;
  }
  function Qh(t, e) {
    if ($) {
      var l = ft.formState;
      if (l !== null) {
        t: {
          var a = Z;
          if ($) {
            if (yt) {
              e: {
                for (var n = yt, u = Le; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break e;
                  }
                  if (n = Ye(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break e;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                yt = Ye(
                  n.nextSibling
                ), a = n.data === "F!";
                break t;
              }
            }
            Ca(a);
          }
          a = !1;
        }
        a && (e = l[0]);
      }
    }
    return l = fe(), l.memoizedState = l.baseState = e, a = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: ag,
      lastRenderedState: e
    }, l.queue = a, l = bg.bind(
      null,
      Z,
      a
    ), a.dispatch = l, a = Qf(!1), u = id.bind(
      null,
      Z,
      !1,
      a.queue
    ), a = fe(), n = {
      state: e,
      dispatch: null,
      action: t,
      pending: null
    }, a.queue = n, l = yS.bind(
      null,
      Z,
      n,
      u,
      l
    ), n.dispatch = l, a.memoizedState = t, [e, l, !1];
  }
  function Vh(t) {
    var e = kt();
    return ng(e, st, t);
  }
  function ng(t, e, l) {
    if (e = ed(
      t,
      e,
      ag
    )[0], t = $o(jl)[0], typeof e == "object" && e !== null && typeof e.then == "function")
      try {
        var a = Vi(e);
      } catch (i) {
        throw i === Ou ? Xc : i;
      }
    else a = e;
    e = kt();
    var n = e.queue, u = n.dispatch;
    return l !== e.memoizedState && (Z.flags |= 2048, hu(
      9,
      { destroy: void 0 },
      bS.bind(null, n, l),
      null
    )), [a, u, t];
  }
  function bS(t, e) {
    t.action = e;
  }
  function Zh(t) {
    var e = kt(), l = st;
    if (l !== null)
      return ng(e, l, t);
    kt(), e = e.memoizedState, l = kt();
    var a = l.queue.dispatch;
    return l.memoizedState = t, [e, a, !1];
  }
  function hu(t, e, l, a) {
    return t = { tag: t, create: l, deps: a, inst: e, next: null }, e = Z.updateQueue, e === null && (e = Qc(), Z.updateQueue = e), l = e.lastEffect, l === null ? e.lastEffect = t.next = t : (a = l.next, l.next = t, t.next = a, e.lastEffect = t), t;
  }
  function ug() {
    return kt().memoizedState;
  }
  function Jo(t, e, l, a) {
    var n = fe();
    Z.flags |= t, n.memoizedState = hu(
      1 | e,
      { destroy: void 0 },
      l,
      a === void 0 ? null : a
    );
  }
  function Zc(t, e, l, a) {
    var n = kt();
    a = a === void 0 ? null : a;
    var u = n.memoizedState.inst;
    st !== null && a !== null && Jr(a, st.memoizedState.deps) ? n.memoizedState = hu(e, u, l, a) : (Z.flags |= t, n.memoizedState = hu(
      1 | e,
      u,
      l,
      a
    ));
  }
  function Kh(t, e) {
    Jo(8390656, 8, t, e);
  }
  function ld(t, e) {
    Zc(2048, 8, t, e);
  }
  function SS(t) {
    Z.flags |= 4;
    var e = Z.updateQueue;
    if (e === null)
      e = Qc(), Z.updateQueue = e, e.events = [t];
    else {
      var l = e.events;
      l === null ? e.events = [t] : l.push(t);
    }
  }
  function ig(t) {
    var e = kt().memoizedState;
    return SS({ ref: e, nextImpl: t }), function() {
      if ((at & 2) !== 0) throw Error(N(440));
      return e.impl.apply(void 0, arguments);
    };
  }
  function og(t, e) {
    return Zc(4, 2, t, e);
  }
  function cg(t, e) {
    return Zc(4, 4, t, e);
  }
  function sg(t, e) {
    if (typeof e == "function") {
      t = t();
      var l = e(t);
      return function() {
        typeof l == "function" ? l() : e(null);
      };
    }
    if (e != null)
      return t = t(), e.current = t, function() {
        e.current = null;
      };
  }
  function fg(t, e, l) {
    l = l != null ? l.concat([t]) : null, Zc(4, 4, sg.bind(null, e, t), l);
  }
  function ad() {
  }
  function rg(t, e) {
    var l = kt();
    e = e === void 0 ? null : e;
    var a = l.memoizedState;
    return e !== null && Jr(e, a[1]) ? a[0] : (l.memoizedState = [t, e], t);
  }
  function dg(t, e) {
    var l = kt();
    e = e === void 0 ? null : e;
    var a = l.memoizedState;
    if (e !== null && Jr(e, a[1]))
      return a[0];
    if (a = t(), mn) {
      ra(!0);
      try {
        t();
      } finally {
        ra(!1);
      }
    }
    return l.memoizedState = [a, e], a;
  }
  function nd(t, e, l) {
    return l === void 0 || (Yl & 1073741824) !== 0 && (P & 261930) === 0 ? t.memoizedState = e : (t.memoizedState = l, t = n0(), Z.lanes |= t, Ma |= t, l);
  }
  function mg(t, e, l, a) {
    return Ae(l, e) ? l : Aa.current !== null ? (t = nd(t, l, a), Ae(t, e) || (Ht = !0), t) : (Yl & 106) === 0 || (Yl & 1073741824) !== 0 && (P & 261930) === 0 ? (Ht = !0, t.memoizedState = l) : (t = n0(), Z.lanes |= t, Ma |= t, e);
  }
  function hg(t, e, l, a, n) {
    var u = nt.p;
    nt.p = u !== 0 && 8 > u ? u : 8;
    var i = G.T, o = {};
    o.types = i !== null ? i.types : null, G.T = o, id(t, !1, e, l);
    try {
      var c = n(), s = G.S;
      if (s !== null && s(o, c), c !== null && typeof c == "object" && typeof c.then == "function") {
        var f = pS(
          c,
          a
        );
        vi(
          t,
          e,
          f,
          Ce(t)
        );
      } else
        vi(
          t,
          e,
          a,
          Ce(t)
        );
    } catch (p) {
      vi(
        t,
        e,
        { then: function() {
        }, status: "rejected", reason: p },
        Ce()
      );
    } finally {
      nt.p = u, i !== null && o.types !== null && (i.types = o.types), G.T = i;
    }
  }
  function NS() {
  }
  function Zf(t, e, l, a) {
    if (t.tag !== 5) throw Error(N(476));
    var n = pg(t).queue;
    hg(
      t,
      n,
      e,
      ln,
      l === null ? NS : function() {
        return vg(t), l(a);
      }
    );
  }
  function pg(t) {
    var e = t.memoizedState;
    if (e !== null) return e;
    e = {
      memoizedState: ln,
      baseState: ln,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: jl,
        lastRenderedState: ln
      },
      next: null
    };
    var l = {};
    return e.next = {
      memoizedState: l,
      baseState: l,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: jl,
        lastRenderedState: l
      },
      next: null
    }, t.memoizedState = e, t = t.alternate, t !== null && (t.memoizedState = e), e;
  }
  function vg(t) {
    var e = pg(t);
    e.next === null && (e = t.alternate.memoizedState), vi(
      t,
      e.next.queue,
      {},
      Ce()
    );
  }
  function ud() {
    return Jt(Nu);
  }
  function gg() {
    return kt().memoizedState;
  }
  function yg() {
    return kt().memoizedState;
  }
  function wS(t) {
    for (var e = t.return; e !== null; ) {
      switch (e.tag) {
        case 24:
        case 3:
          var l = Ce();
          t = ba(l);
          var a = Sa(e, t, l);
          a !== null && (ge(a, e, l), mi(a, e, l)), e = { cache: Xr() }, t.payload = e;
          return;
      }
      e = e.return;
    }
  }
  function TS(t, e, l) {
    var a = Ce();
    l = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, Kc(t) ? Sg(e, l) : (l = Yr(t, e, l, a), l !== null && (ge(l, t, a), Ng(l, e, a)));
  }
  function bg(t, e, l) {
    var a = Ce();
    vi(t, e, l, a);
  }
  function vi(t, e, l, a) {
    var n = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (Kc(t)) Sg(e, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = e.lastRenderedReducer, u !== null))
        try {
          var i = e.lastRenderedState, o = u(i, l);
          if (n.hasEagerState = !0, n.eagerState = o, Ae(o, i))
            return jc(t, e, n, 0), ft === null && Yc(), !1;
        } catch {
        }
      if (l = Yr(t, e, n, a), l !== null)
        return ge(l, t, a), Ng(l, e, a), !0;
    }
    return !1;
  }
  function id(t, e, l, a) {
    if (a = {
      lane: 2,
      revertLane: gd(),
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, Kc(t)) {
      if (e) throw Error(N(479));
    } else
      e = Yr(
        t,
        l,
        a,
        2
      ), e !== null && ge(e, t, 2);
  }
  function Kc(t) {
    var e = t.alternate;
    return t === Z || e !== null && e === Z;
  }
  function Sg(t, e) {
    iu = bc = !0;
    var l = t.pending;
    l === null ? e.next = e : (e.next = l.next, l.next = e), t.pending = e;
  }
  function Ng(t, e, l) {
    if ((l & 4194048) !== 0) {
      var a = e.lanes;
      a &= t.pendingLanes, l |= a, e.lanes = l, uv(t, l);
    }
  }
  var Nc = {
    readContext: Jt,
    use: Vc,
    useCallback: At,
    useContext: At,
    useEffect: At,
    useImperativeHandle: At,
    useLayoutEffect: At,
    useInsertionEffect: At,
    useMemo: At,
    useReducer: At,
    useRef: At,
    useState: At,
    useDebugValue: At,
    useDeferredValue: At,
    useTransition: At,
    useSyncExternalStore: At,
    useId: At,
    useHostTransitionStatus: At,
    useFormState: At,
    useActionState: At,
    useOptimistic: At,
    useMemoCache: At,
    useCacheRefresh: At,
    useEffectEvent: At
  }, wg = {
    readContext: Jt,
    use: Vc,
    useCallback: function(t, e) {
      return fe().memoizedState = [
        t,
        e === void 0 ? null : e
      ], t;
    },
    useContext: Jt,
    useEffect: Kh,
    useImperativeHandle: function(t, e, l) {
      l = l != null ? l.concat([t]) : null, Jo(
        4194308,
        4,
        sg.bind(null, e, t),
        l
      );
    },
    useLayoutEffect: function(t, e) {
      return Jo(4194308, 4, t, e);
    },
    useInsertionEffect: function(t, e) {
      Jo(4, 2, t, e);
    },
    useMemo: function(t, e) {
      var l = fe();
      e = e === void 0 ? null : e;
      var a = t();
      if (mn) {
        ra(!0);
        try {
          t();
        } finally {
          ra(!1);
        }
      }
      return l.memoizedState = [a, e], a;
    },
    useReducer: function(t, e, l) {
      var a = fe();
      if (l !== void 0) {
        var n = l(e);
        if (mn) {
          ra(!0);
          try {
            l(e);
          } finally {
            ra(!1);
          }
        }
      } else n = e;
      return a.memoizedState = a.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, a.queue = t, t = t.dispatch = TS.bind(
        null,
        Z,
        t
      ), [a.memoizedState, t];
    },
    useRef: function(t) {
      var e = fe();
      return t = { current: t }, e.memoizedState = t;
    },
    useState: function(t) {
      t = Qf(t);
      var e = t.queue, l = bg.bind(null, Z, e);
      return e.dispatch = l, [t.memoizedState, l];
    },
    useDebugValue: ad,
    useDeferredValue: function(t, e) {
      var l = fe();
      return nd(l, t, e);
    },
    useTransition: function() {
      var t = Qf(!1);
      return t = hg.bind(
        null,
        Z,
        t.queue,
        !0,
        !1
      ), fe().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, e, l) {
      var a = Z, n = fe();
      if ($) {
        if (l === void 0)
          throw Error(N(407));
        l = l();
      } else {
        if (l = e(), ft === null)
          throw Error(N(349));
        (P & 127) !== 0 || Jv(a, e, l);
      }
      n.memoizedState = l;
      var u = { value: l, getSnapshot: e };
      return n.queue = u, Kh(Fv.bind(null, a, u, t), [
        t
      ]), a.flags |= 2048, hu(
        9,
        { destroy: void 0 },
        Wv.bind(
          null,
          a,
          u,
          l,
          e
        ),
        null
      ), l;
    },
    useId: function() {
      var t = fe(), e = ft.identifierPrefix;
      if ($) {
        var l = vl, a = pl;
        l = (a & ~(1 << 32 - _e(a) - 1)).toString(32) + l, e = "_" + e + "R_" + l, l = Sc++, 0 < l && (e += "H" + l.toString(32)), e += "_";
      } else
        l = vS++, e = "_" + e + "r_" + l.toString(32) + "_";
      return t.memoizedState = e;
    },
    useHostTransitionStatus: ud,
    useFormState: Qh,
    useActionState: Qh,
    useOptimistic: function(t) {
      var e = fe();
      e.memoizedState = e.baseState = t;
      var l = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: null,
        lastRenderedState: null
      };
      return e.queue = l, e = id.bind(
        null,
        Z,
        !0,
        l
      ), l.dispatch = e, [t, e];
    },
    useMemoCache: td,
    useCacheRefresh: function() {
      return fe().memoizedState = wS.bind(
        null,
        Z
      );
    },
    useEffectEvent: function(t) {
      var e = fe(), l = { impl: t };
      return e.memoizedState = l, function() {
        if ((at & 2) !== 0)
          throw Error(N(440));
        return l.impl.apply(void 0, arguments);
      };
    }
  }, Tg = {
    readContext: Jt,
    use: Vc,
    useCallback: rg,
    useContext: Jt,
    useEffect: ld,
    useImperativeHandle: fg,
    useInsertionEffect: og,
    useLayoutEffect: cg,
    useMemo: dg,
    useReducer: $o,
    useRef: ug,
    useState: function() {
      return $o(jl);
    },
    useDebugValue: ad,
    useDeferredValue: function(t, e) {
      var l = kt();
      return mg(
        l,
        st.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = $o(jl)[0], e = kt().memoizedState;
      return [
        typeof t == "boolean" ? t : Vi(t),
        e
      ];
    },
    useSyncExternalStore: $v,
    useId: gg,
    useHostTransitionStatus: ud,
    useFormState: Vh,
    useActionState: Vh,
    useOptimistic: function(t, e) {
      var l = kt();
      return tg(l, st, t, e);
    },
    useMemoCache: td,
    useCacheRefresh: yg,
    useEffectEvent: ig
  }, ES = {
    readContext: Jt,
    use: Vc,
    useCallback: rg,
    useContext: Jt,
    useEffect: ld,
    useImperativeHandle: fg,
    useInsertionEffect: og,
    useLayoutEffect: cg,
    useMemo: dg,
    useReducer: ef,
    useRef: ug,
    useState: function() {
      return ef(jl);
    },
    useDebugValue: ad,
    useDeferredValue: function(t, e) {
      var l = kt();
      return st === null ? nd(l, t, e) : mg(
        l,
        st.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = ef(jl)[0], e = kt().memoizedState;
      return [
        typeof t == "boolean" ? t : Vi(t),
        e
      ];
    },
    useSyncExternalStore: $v,
    useId: gg,
    useHostTransitionStatus: ud,
    useFormState: Zh,
    useActionState: Zh,
    useOptimistic: function(t, e) {
      var l = kt();
      return st !== null ? tg(l, st, t, e) : (l.baseState = t, [t, l.queue.dispatch]);
    },
    useMemoCache: td,
    useCacheRefresh: yg,
    useEffectEvent: ig
  };
  function lf(t, e, l, a) {
    e = t.memoizedState, l = l(a, e), l = l == null ? e : rt({}, e, l), t.memoizedState = l, t.lanes === 0 && (t.updateQueue.baseState = l);
  }
  var Kf = {
    enqueueSetState: function(t, e, l) {
      t = t._reactInternals;
      var a = Ce(), n = ba(a);
      n.payload = e, l != null && (n.callback = l), e = Sa(t, n, a), e !== null && (ge(e, t, a), mi(e, t, a));
    },
    enqueueReplaceState: function(t, e, l) {
      t = t._reactInternals;
      var a = Ce(), n = ba(a);
      n.tag = 1, n.payload = e, l != null && (n.callback = l), e = Sa(t, n, a), e !== null && (ge(e, t, a), mi(e, t, a));
    },
    enqueueForceUpdate: function(t, e) {
      t = t._reactInternals;
      var l = Ce(), a = ba(l);
      a.tag = 2, e != null && (a.callback = e), e = Sa(t, a, l), e !== null && (ge(e, t, l), mi(e, t, l));
    }
  };
  function $h(t, e, l, a, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(a, u, i) : e.prototype && e.prototype.isPureReactComponent ? !zi(l, a) || !zi(n, u) : !0;
  }
  function Jh(t, e, l, a) {
    t = e.state, typeof e.componentWillReceiveProps == "function" && e.componentWillReceiveProps(l, a), typeof e.UNSAFE_componentWillReceiveProps == "function" && e.UNSAFE_componentWillReceiveProps(l, a), e.state !== t && Kf.enqueueReplaceState(e, e.state, null);
  }
  function hn(t, e) {
    var l = e;
    if ("ref" in e) {
      l = {};
      for (var a in e)
        a !== "ref" && (l[a] = e[a]);
    }
    if (t = t.defaultProps) {
      l === e && (l = rt({}, l));
      for (var n in t)
        l[n] === void 0 && (l[n] = t[n]);
    }
    return l;
  }
  function Eg(t) {
    rc(t);
  }
  function zg(t) {
    console.error(t);
  }
  function Og(t) {
    rc(t);
  }
  function wc(t, e) {
    try {
      var l = t.onUncaughtError;
      l(e.value, { componentStack: e.stack });
    } catch (a) {
      setTimeout(function() {
        throw a;
      });
    }
  }
  function Wh(t, e, l) {
    try {
      var a = t.onCaughtError;
      a(l.value, {
        componentStack: l.stack,
        errorBoundary: e.tag === 1 ? e.stateNode : null
      });
    } catch (n) {
      setTimeout(function() {
        throw n;
      });
    }
  }
  function $f(t, e, l) {
    return l = ba(l), l.tag = 3, l.payload = { element: null }, l.callback = function() {
      wc(t, e);
    }, l;
  }
  function _g(t) {
    return t = ba(t), t.tag = 3, t;
  }
  function Cg(t, e, l, a) {
    var n = l.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = a.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        Wh(e, l, a);
      };
    }
    var i = l.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      Wh(e, l, a), typeof n != "function" && (Ta === null ? Ta = /* @__PURE__ */ new Set([this]) : Ta.add(this));
      var o = a.stack;
      this.componentDidCatch(a.value, {
        componentStack: o !== null ? o : ""
      });
    });
  }
  function zS(t, e, l, a, n) {
    if (l.flags |= 32768, a !== null && typeof a == "object" && typeof a.then == "function") {
      if (e = l.alternate, e !== null && sn(
        e,
        l,
        n,
        !0
      ), l = Pt.current, l !== null) {
        switch (l.tag) {
          case 31:
          case 13:
          case 19:
            return ae === null ? Dc() : l.alternate === null && Dt === 0 && (Dt = 3), l.flags &= -257, l.flags |= 65536, l.lanes = n, a === vc ? l.flags |= 16384 : (e = l.updateQueue, e === null ? l.updateQueue = /* @__PURE__ */ new Set([a]) : e.add(a), ff(t, a, n)), !1;
          case 22:
            return l.flags |= 65536, a === vc ? l.flags |= 16384 : (e = l.updateQueue, e === null ? (e = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([a])
            }, l.updateQueue = e) : (l = e.retryQueue, l === null ? e.retryQueue = /* @__PURE__ */ new Set([a]) : l.add(a)), ff(t, a, n)), !1;
        }
        throw Error(N(435, l.tag));
      }
      return ff(t, a, n), Dc(), !1;
    }
    if ($)
      return e = Pt.current, e !== null ? ((e.flags & 65536) === 0 && (e.flags |= 256), e.flags |= 65536, e.lanes = n, a !== Hf && (t = Error(N(422), { cause: a }), _i(qe(t, l)))) : (a !== Hf && (e = Error(N(423), {
        cause: a
      }), _i(
        qe(e, l)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, a = qe(a, l), n = $f(
        t.stateNode,
        a,
        n
      ), tf(t, n), Dt !== 4 && (Dt = 2)), !1;
    var u = Error(N(520), { cause: a });
    if (u = qe(u, l), Si === null ? Si = [u] : Si.push(u), Dt !== 4 && (Dt = 2), e === null) return !0;
    a = qe(a, l), l = e;
    do {
      switch (l.tag) {
        case 3:
          return l.flags |= 65536, t = n & -n, l.lanes |= t, t = $f(l.stateNode, a, t), tf(l, t), !1;
        case 1:
          if (e = l.type, u = l.stateNode, (l.flags & 128) === 0 && (typeof e.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (Ta === null || !Ta.has(u))))
            return l.flags |= 65536, n &= -n, l.lanes |= n, n = _g(n), Cg(
              n,
              t,
              l,
              a
            ), tf(l, n), !1;
          break;
        case 22:
          if (l.memoizedState !== null)
            return l.flags |= 65536, !1;
      }
      l = l.return;
    } while (l !== null);
    return !1;
  }
  var od = Error(N(461)), Ht = !1;
  function xt(t, e, l, a) {
    e.child = t === null ? Gv(e, null, l, a) : dn(
      e,
      t.child,
      l,
      a
    );
  }
  function Fh(t, e, l, a, n) {
    l = l.render;
    var u = e.ref;
    if ("ref" in a) {
      var i = {};
      for (var o in a)
        o !== "ref" && (i[o] = a[o]);
    } else i = a;
    return fn(e), a = Wr(
      t,
      e,
      l,
      i,
      u,
      n
    ), o = Fr(), t !== null && !Ht ? (Ir(t, e, n), Gl(t, e, n)) : ($ && o && Gc(e), e.flags |= 1, xt(t, e, a, n), e.child);
  }
  function Ih(t, e, l, a, n) {
    if (t === null) {
      var u = l.type;
      return typeof u == "function" && !jr(u) && u.defaultProps === void 0 && l.compare === null ? (e.tag = 15, e.type = u, Ag(
        t,
        e,
        u,
        a,
        n
      )) : (t = Vo(
        l.type,
        null,
        a,
        e,
        e.mode,
        n
      ), t.ref = e.ref, t.return = e, e.child = t);
    }
    if (u = t.child, !sd(t, n)) {
      var i = u.memoizedProps;
      if (l = l.compare, l = l !== null ? l : zi, l(i, a) && t.ref === e.ref)
        return Gl(t, e, n);
    }
    return e.flags |= 1, t = Hl(u, a), t.ref = e.ref, t.return = e, e.child = t;
  }
  function Ag(t, e, l, a, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (zi(u, a) && t.ref === e.ref)
        if (Ht = !1, e.pendingProps = a = u, sd(t, n))
          (t.flags & 131072) !== 0 && (Ht = !0);
        else
          return e.lanes = t.lanes, Gl(t, e, n);
    }
    return Jf(
      t,
      e,
      l,
      a,
      n
    );
  }
  function Dg(t, e, l, a) {
    var n = a.children, u = t !== null ? t.memoizedState : null;
    if (t === null && e.stateNode === null && (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), a.mode === "hidden") {
      if ((e.flags & 128) !== 0) {
        if (u = u !== null ? u.baseLanes | l : l, t !== null) {
          for (a = e.child = t.child, n = 0; a !== null; )
            n = n | a.lanes | a.childLanes, a = a.sibling;
          a = n & ~u;
        } else a = 0, e.child = null;
        return Ph(
          t,
          e,
          u,
          l,
          a
        );
      }
      if ((l & 536870912) !== 0)
        e.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && Ko(
          e,
          u !== null ? u.cachePool : null
        ), u !== null ? jh(e, u) : Gf(), Vv(e);
      else
        return a = e.lanes = 536870912, Ph(
          t,
          e,
          u !== null ? u.baseLanes | l : l,
          l,
          a
        );
    } else
      u !== null ? (Ko(e, u.cachePool), jh(e, u), wa(), e.memoizedState = null) : (t !== null && Ko(e, null), Gf(), wa());
    return xt(t, e, n, l), e.child;
  }
  function gi(t, e) {
    return t !== null && t.tag === 22 || e.stateNode !== null || (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), e.sibling;
  }
  function Ph(t, e, l, a, n) {
    var u = Qr();
    return u = u === null ? null : { parent: Ut._currentValue, pool: u }, e.memoizedState = {
      baseLanes: l,
      cachePool: u
    }, t !== null && Ko(e, null), Gf(), Vv(e), t !== null && sn(t, e, a, !0), e.childLanes = n, null;
  }
  function Wo(t, e) {
    return e = $c(
      { mode: e.mode, children: e.children },
      t.mode
    ), e.ref = t.ref, t.child = e, e.return = t, e;
  }
  function tp(t, e, l) {
    return dn(e, t.child, null, l), t = Wo(e, e.pendingProps), t.flags |= 2, we(e), e.memoizedState = null, t;
  }
  function OS(t, e, l) {
    var a = e.pendingProps, n = (e.flags & 128) !== 0;
    if (e.flags &= -129, t === null) {
      if ($) {
        if (a.mode === "hidden")
          return t = Wo(e, a), e.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, gi(null, t);
        if (Xf(e), (t = yt) ? (t = D0(
          t,
          Le
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: _a !== null ? { id: pl, overflow: vl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, l = Uv(t), l.return = e, e.child = l, Vt = e, yt = null)) : t = null, t === null) throw Ca(e);
        return e.lanes = 536870912, null;
      }
      return Wo(e, a);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (Xf(e), n)
        if (e.flags & 256)
          e.flags &= -257, e = tp(
            t,
            e,
            l
          );
        else if (e.memoizedState !== null)
          e.child = t.child, e.flags |= 128, e = null;
        else throw Error(N(558));
      else if (Ht || sn(t, e, l, !1), n = (l & t.childLanes) !== 0, Ht || n) {
        if (Aa.current === null) {
          if (a = ft, a !== null && (i = iv(a, l), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, bn(t, i), ge(a, t, i), od;
          Dc();
        }
        e = tp(
          t,
          e,
          l
        );
      } else
        t = u.treeContext, yt = Ye(i.nextSibling), Vt = e, $ = !0, ya = null, Le = !1, t !== null && xv(e, t), e = Wo(e, a), e.flags |= 134221824;
      return e;
    }
    return t = Hl(t.child, {
      mode: a.mode,
      children: a.children
    }), t.ref = e.ref, e.child = t, t.return = e, t;
  }
  function Yn(t, e) {
    var l = e.ref;
    if (l === null)
      t !== null && t.ref !== null && (e.flags |= 4194816);
    else {
      if (typeof l != "function" && typeof l != "object")
        throw Error(N(284));
      (t === null || t.ref !== l) && (e.flags |= 4194816);
    }
  }
  function Jf(t, e, l, a, n) {
    return fn(e), l = Wr(
      t,
      e,
      l,
      a,
      void 0,
      n
    ), a = Fr(), t !== null && !Ht ? (Ir(t, e, n), Gl(t, e, n)) : ($ && a && Gc(e), e.flags |= 1, xt(t, e, l, n), e.child);
  }
  function ep(t, e, l, a, n, u) {
    return fn(e), e.updateQueue = null, l = Kv(
      e,
      a,
      l,
      n
    ), Zv(t), a = Fr(), t !== null && !Ht ? (Ir(t, e, u), Gl(t, e, u)) : ($ && a && Gc(e), e.flags |= 1, xt(t, e, l, u), e.child);
  }
  function lp(t, e, l, a, n) {
    if (fn(e), e.stateNode === null) {
      var u = Fn, i = l.contextType;
      typeof i == "object" && i !== null && (u = Jt(i)), u = new l(a, u), e.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = Kf, e.stateNode = u, u._reactInternals = e, u = e.stateNode, u.props = a, u.state = e.memoizedState, u.refs = {}, Zr(e), i = l.contextType, u.context = typeof i == "object" && i !== null ? Jt(i) : Fn, u.state = e.memoizedState, i = l.getDerivedStateFromProps, typeof i == "function" && (lf(
        e,
        l,
        i,
        a
      ), u.state = e.memoizedState), typeof l.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && Kf.enqueueReplaceState(u, u.state, null), pi(e, a, u, n), hi(), u.state = e.memoizedState), typeof u.componentDidMount == "function" && (e.flags |= 4194308), a = !0;
    } else if (t === null) {
      u = e.stateNode;
      var o = e.memoizedProps, c = hn(l, o);
      u.props = c;
      var s = u.context, f = l.contextType;
      i = Fn, typeof f == "object" && f !== null && (i = Jt(f));
      var p = l.getDerivedStateFromProps;
      f = typeof p == "function" || typeof u.getSnapshotBeforeUpdate == "function", o = e.pendingProps !== o, f || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (o || s !== i) && Jh(
        e,
        u,
        a,
        i
      ), sa = !1;
      var d = e.memoizedState;
      u.state = d, pi(e, a, u, n), hi(), s = e.memoizedState, o || d !== s || sa ? (typeof p == "function" && (lf(
        e,
        l,
        p,
        a
      ), s = e.memoizedState), (c = sa || $h(
        e,
        l,
        c,
        a,
        d,
        s,
        i
      )) ? (f || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (e.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), e.memoizedProps = a, e.memoizedState = s), u.props = a, u.state = s, u.context = i, a = c) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), a = !1);
    } else {
      u = e.stateNode, Yf(t, e), i = e.memoizedProps, f = hn(l, i), u.props = f, p = e.pendingProps, d = u.context, s = l.contextType, c = Fn, typeof s == "object" && s !== null && (c = Jt(s)), o = l.getDerivedStateFromProps, (s = typeof o == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== p || d !== c) && Jh(
        e,
        u,
        a,
        c
      ), sa = !1, d = e.memoizedState, u.state = d, pi(e, a, u, n), hi();
      var h = e.memoizedState;
      i !== p || d !== h || sa || t !== null && t.dependencies !== null && pc(t.dependencies) ? (typeof o == "function" && (lf(
        e,
        l,
        o,
        a
      ), h = e.memoizedState), (f = sa || $h(
        e,
        l,
        f,
        a,
        d,
        h,
        c
      ) || t !== null && t.dependencies !== null && pc(t.dependencies)) ? (s || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(a, h, c), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        a,
        h,
        c
      )), typeof u.componentDidUpdate == "function" && (e.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (e.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), e.memoizedProps = a, e.memoizedState = h), u.props = a, u.state = h, u.context = c, a = f) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), a = !1);
    }
    return u = a, Yn(t, e), a = (e.flags & 128) !== 0, u || a ? (u = e.stateNode, l = a && typeof l.getDerivedStateFromError != "function" ? null : u.render(), e.flags |= 1, t !== null && a ? (e.child = dn(
      e,
      t.child,
      null,
      n
    ), e.child = dn(
      e,
      null,
      l,
      n
    )) : xt(t, e, l, n), e.memoizedState = u.state, t = e.child) : t = Gl(
      t,
      e,
      n
    ), t;
  }
  function ap(t, e, l, a) {
    return cn(), e.flags |= 256, xt(t, e, l, a), e.child;
  }
  var Wf = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function Ff(t) {
    return { baseLanes: t, cachePool: Lv() };
  }
  function If(t, e, l) {
    return t = t !== null ? t.childLanes & ~l : 0, e && (t |= Ee), t;
  }
  function Mg(t, e, l) {
    var a = e.pendingProps, n = !1, u = (e.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (Ft.current & 2) !== 0), i && (n = !0, e.flags &= -129), i = (e.flags & 32) !== 0, e.flags &= -33, t === null) {
      if ($) {
        if (n ? Na(e) : wa(), (t = yt) ? (t = D0(
          t,
          Le
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: _a !== null ? { id: pl, overflow: vl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, l = Uv(t), l.return = e, e.child = l, Vt = e, yt = null)) : t = null, t === null) throw Ca(e);
        return Nd(t) ? e.lanes = 32 : e.lanes = 536870912, null;
      }
      return u = a.children, a = a.fallback, n ? (wa(), n = e.mode, u = $c(
        { mode: "hidden", children: u },
        n
      ), a = an(
        a,
        n,
        l,
        null
      ), u.return = e, a.return = e, u.sibling = a, e.child = u, a = e.child, a.memoizedState = Ff(l), a.childLanes = If(
        t,
        i,
        l
      ), e.memoizedState = Wf, gi(null, a)) : (Na(e), cd(e, u));
    }
    var o = t.memoizedState;
    if (o !== null) {
      var c = o.dehydrated;
      if (c !== null)
        return _S(
          t,
          e,
          u,
          i,
          a,
          c,
          o,
          l
        );
    }
    return n ? (wa(), n = a.fallback, u = e.mode, o = t.child, c = o.sibling, a = Hl(o, {
      mode: "hidden",
      children: a.children
    }), a.subtreeFlags = o.subtreeFlags & 1206910976, c !== null ? n = Hl(c, n) : (n = an(
      n,
      u,
      l,
      null
    ), n.flags |= 2), n.return = e, a.return = e, a.sibling = n, e.child = a, gi(null, a), a = e.child, n = t.child.memoizedState, n === null ? n = Ff(l) : (u = n.cachePool, u !== null ? (o = Ut._currentValue, u = u.parent !== o ? { parent: o, pool: o } : u) : u = Lv(), n = {
      baseLanes: n.baseLanes | l,
      cachePool: u
    }), a.memoizedState = n, a.childLanes = If(
      t,
      i,
      l
    ), e.memoizedState = Wf, gi(t.child, a)) : (Na(e), l = t.child, t = l.sibling, l = Hl(l, {
      mode: "visible",
      children: a.children
    }), l.return = e, l.sibling = null, t !== null && (i = e.deletions, i === null ? (e.deletions = [t], e.flags |= 16) : i.push(t)), e.child = l, e.memoizedState = null, l);
  }
  function cd(t, e) {
    return e = $c(
      { mode: "visible", children: e },
      t.mode
    ), e.return = t, t.child = e;
  }
  function $c(t, e) {
    return t = ve(22, t, null, e), t.lanes = 0, t;
  }
  function Mo(t, e, l) {
    return dn(e, t.child, null, l), t = cd(
      e,
      e.pendingProps.children
    ), t.flags |= 2, e.memoizedState = null, t;
  }
  function _S(t, e, l, a, n, u, i, o) {
    if (l)
      return e.flags & 256 ? (Na(e), e.flags &= -257, Mo(
        t,
        e,
        o
      )) : e.memoizedState !== null ? (wa(), e.child = t.child, e.flags |= 128, null) : (wa(), u = n.fallback, i = e.mode, n = $c(
        { mode: "visible", children: n.children },
        i
      ), u = an(
        u,
        i,
        o,
        null
      ), u.flags |= 2, n.return = e, u.return = e, n.sibling = u, e.child = n, dn(e, t.child, null, o), n = e.child, n.memoizedState = Ff(o), n.childLanes = If(
        t,
        a,
        o
      ), e.memoizedState = Wf, gi(null, n));
    if (Na(e), Nd(u)) {
      if (a = u.nextSibling && u.nextSibling.dataset, a) var c = a.dgst;
      return a = c, a !== "" && (n = Error(N(419)), n.stack = "", n.digest = a, _i({ value: n, source: null, stack: null })), Mo(
        t,
        e,
        o
      );
    }
    if (Ht || sn(t, e, o, !1), a = (o & t.childLanes) !== 0, Ht || a) {
      if (Aa.current !== null)
        return Mo(
          t,
          e,
          o
        );
      if (a = ft, a !== null && (n = iv(
        a,
        o
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, bn(t, n), ge(a, t, n), od;
      return Tr(u) || Dc(), Mo(
        t,
        e,
        o
      );
    }
    return Tr(u) ? (e.flags |= 192, e.child = t.child, null) : (t = i.treeContext, yt = Ye(u.nextSibling), Vt = e, $ = !0, ya = null, Le = !1, t !== null && xv(e, t), e = cd(
      e,
      n.children
    ), e.flags |= 134221824, e);
  }
  function np(t, e, l) {
    t.lanes |= e;
    var a = t.alternate;
    a !== null && (a.lanes |= e), Zo(t.return, e, l);
  }
  function up(t) {
    for (var e = null; t !== null; ) {
      var l = t.alternate;
      l !== null && yc(l) === null && (e = t), t = t.sibling;
    }
    return e;
  }
  function ko(t, e, l, a, n, u) {
    var i = t.memoizedState;
    i === null ? t.memoizedState = {
      isBackwards: e,
      rendering: null,
      renderingStartTime: 0,
      last: a,
      tail: l,
      tailMode: n,
      treeForkCount: u
    } : (i.isBackwards = e, i.rendering = null, i.renderingStartTime = 0, i.last = a, i.tail = l, i.tailMode = n, i.treeForkCount = u);
  }
  function af(t) {
    var e = t.child;
    for (t.child = null; e !== null; ) {
      var l = e.sibling;
      e.sibling = t.child, t.child = e, e = l;
    }
  }
  function Pf(t, e, l) {
    var a = e.pendingProps, n = a.revealOrder, u = a.tail;
    a = a.children;
    var i = Ft.current;
    if (e.flags & 128)
      return Ai(e, i), null;
    var o = (i & 2) !== 0;
    if (o ? (i = i & 1 | 2, e.flags |= 128) : i &= 1, Ai(e, i), n === "backwards" && t !== null ? (af(t), xt(t, e, a, l), af(t)) : xt(t, e, a, l), a = $ ? Oi : 0, !o && t !== null && (t.flags & 128) !== 0)
      t: for (t = e.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && np(t, l, e);
        else if (t.tag === 19)
          np(t, l, e);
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
        l = up(e.child), l === null ? (n = e.child, e.child = null) : (n = l.sibling, l.sibling = null, af(e)), ko(
          e,
          !0,
          n,
          null,
          u,
          a
        );
        break;
      case "unstable_legacy-backwards":
        for (l = null, n = e.child, e.child = null; n !== null; ) {
          if (t = n.alternate, t !== null && yc(t) === null) {
            e.child = n;
            break;
          }
          t = n.sibling, n.sibling = l, l = n, n = t;
        }
        ko(
          e,
          !0,
          l,
          null,
          u,
          a
        );
        break;
      case "together":
        ko(
          e,
          !1,
          null,
          null,
          void 0,
          a
        );
        break;
      case "independent":
        e.memoizedState = null;
        break;
      default:
        l = up(e.child), l === null ? (n = e.child, e.child = null) : (n = l.sibling, l.sibling = null), ko(
          e,
          !1,
          n,
          l,
          u,
          a
        );
    }
    return e.child;
  }
  function ip(t, e, l) {
    var a = e.pendingProps;
    return ma(e, e.type, a.value), xt(t, e, a.children, l), e.child;
  }
  function Gl(t, e, l) {
    if (t !== null && (e.dependencies = t.dependencies), Ma |= e.lanes, (l & e.childLanes) === 0)
      if (t !== null) {
        if (sn(
          t,
          e,
          l,
          !1
        ), (l & e.childLanes) === 0)
          return null;
      } else return null;
    if (t !== null && e.child !== t.child)
      throw Error(N(153));
    if (e.child !== null) {
      for (t = e.child, l = Hl(t, t.pendingProps), e.child = l, l.return = e; t.sibling !== null; )
        t = t.sibling, l = l.sibling = Hl(t, t.pendingProps), l.return = e;
      l.sibling = null;
    }
    return e.child;
  }
  function sd(t, e) {
    return (t.lanes & e) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && pc(t)));
  }
  function CS(t, e, l) {
    switch (e.tag) {
      case 3:
        oc(e, e.stateNode.containerInfo), ma(e, Ut, t.memoizedState.cache), cn();
        break;
      case 27:
      case 5:
        Of(e);
        break;
      case 4:
        oc(e, e.stateNode.containerInfo);
        break;
      case 10:
        ma(
          e,
          e.type,
          e.memoizedProps.value
        );
        break;
      case 31:
        if (e.memoizedState !== null)
          return e.flags |= 128, Xf(e), null;
        break;
      case 13:
        var a = e.memoizedState;
        if (a !== null) {
          if (a.dehydrated !== null)
            return Na(e), e.flags |= 128, null;
          a = sn(
            t,
            e,
            l,
            !1
          );
          var n = e.child.childLanes;
          return a || (l & n) !== 0 ? Mg(t, e, l) : (Na(e), t = Gl(
            t,
            e,
            l
          ), t !== null ? t.sibling : null);
        }
        Na(e);
        break;
      case 19:
        if (e.flags & 128)
          return Pf(
            t,
            e,
            l
          );
        if (n = (t.flags & 128) !== 0, a = (l & e.childLanes) !== 0, a || (sn(
          t,
          e,
          l,
          !1
        ), a = (l & e.childLanes) !== 0), n) {
          if (a)
            return Pf(
              t,
              e,
              l
            );
          e.flags |= 128;
        }
        if (n = e.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), Ai(e, Ft.current), a) break;
        return null;
      case 22:
        return e.lanes = 0, Dg(
          t,
          e,
          l,
          e.pendingProps
        );
      case 24:
        ma(e, Ut, t.memoizedState.cache);
    }
    return Gl(t, e, l);
  }
  function kg(t, e, l) {
    if (t !== null)
      if (t.memoizedProps !== e.pendingProps)
        Ht = !0;
      else {
        if (!sd(t, l) && (e.flags & 128) === 0)
          return Ht = !1, CS(
            t,
            e,
            l
          );
        Ht = (t.flags & 131072) !== 0;
      }
    else
      Ht = !1, $ && (e.flags & 1048576) !== 0 && Hv(e, Oi, e.index);
    switch (e.lanes = 0, e.tag) {
      case 16:
        t: {
          var a = e.pendingProps;
          if (t = Ia(e.elementType), e.type = t, typeof t == "function")
            jr(t) ? (a = hn(t, a), e.tag = 1, e = lp(
              null,
              e,
              t,
              a,
              l
            )) : (e.tag = 0, e = Jf(
              null,
              e,
              t,
              a,
              l
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === Cr) {
                e.tag = 11, e = Fh(
                  null,
                  e,
                  t,
                  a,
                  l
                );
                break t;
              } else if (n === Ar) {
                e.tag = 14, e = Ih(
                  null,
                  e,
                  t,
                  a,
                  l
                );
                break t;
              } else if (n === ml) {
                e.tag = 10, e.type = t, e = ip(
                  null,
                  e,
                  l
                );
                break t;
              }
            }
            throw e = Ef(t) || t, Error(N(306, e, ""));
          }
        }
        return e;
      case 0:
        return Jf(
          t,
          e,
          e.type,
          e.pendingProps,
          l
        );
      case 1:
        return a = e.type, n = hn(
          a,
          e.pendingProps
        ), lp(
          t,
          e,
          a,
          n,
          l
        );
      case 3:
        t: {
          if (oc(
            e,
            e.stateNode.containerInfo
          ), t === null) throw Error(N(387));
          a = e.pendingProps;
          var u = e.memoizedState;
          n = u.element, Yf(t, e), pi(e, a, null, l);
          var i = e.memoizedState;
          if (a = i.cache, ma(e, Ut, a), a !== u.cache && qf(
            e,
            [Ut],
            l,
            !0
          ), hi(), a = i.element, u.isDehydrated)
            if (u = {
              element: a,
              isDehydrated: !1,
              cache: i.cache
            }, e.updateQueue.baseState = u, e.memoizedState = u, e.flags & 256) {
              e = ap(
                t,
                e,
                a,
                l
              );
              break t;
            } else if (a !== n) {
              n = qe(
                Error(N(424)),
                e
              ), _i(n), e = ap(
                t,
                e,
                a,
                l
              );
              break t;
            } else
              for (t = e.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, yt = Ye(t.firstChild), Vt = e, $ = !0, ya = null, Le = !0, l = Gv(
                e,
                null,
                a,
                l
              ), e.child = l; l; )
                l.flags = l.flags & -3 | 134221824, l = l.sibling;
          else {
            if (cn(), a === n) {
              e = Gl(
                t,
                e,
                l
              );
              break t;
            }
            xt(t, e, a, l);
          }
          e = e.child;
        }
        return e;
      case 26:
        return Yn(t, e), t === null ? (l = Bp(
          e.type,
          null,
          e.pendingProps,
          null
        )) ? e.memoizedState = l : $ || (e.stateNode = N0(
          e.type,
          e.pendingProps,
          ga.current,
          e
        )) : e.memoizedState = Bp(
          e.type,
          t.memoizedProps,
          e.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return Of(e), t === null && $ && (a = e.stateNode = M0(
          e.type,
          e.pendingProps,
          ga.current
        ), Vt = e, Le = !0, n = yt, Ba(e.type) ? (Er = n, yt = Ye(a.firstChild)) : yt = n), xt(
          t,
          e,
          e.pendingProps.children,
          l
        ), Yn(t, e), t === null && (e.flags |= 4194304), e.child;
      case 5:
        return t === null && $ && ((n = a = yt) && (a = SN(
          a,
          e.type,
          e.pendingProps,
          Le
        ), a !== null ? (e.stateNode = a, Vt = e, yt = Ye(a.firstChild), Le = !1, n = !0) : n = !1), n || Ca(e)), Of(e), n = e.type, u = e.pendingProps, i = t !== null ? t.memoizedProps : null, a = u.children, Sr(n, u) ? a = null : i !== null && Sr(n, i) && (e.flags |= 32), e.memoizedState !== null && (n = Wr(
          t,
          e,
          gS,
          null,
          null,
          l
        ), Nu._currentValue = n), Yn(t, e), xt(t, e, a, l), e.child;
      case 6:
        return t === null && $ && ((t = l = yt) && (l = NN(
          l,
          e.pendingProps,
          Le
        ), l !== null ? (e.stateNode = l, Vt = e, yt = null, t = !0) : t = !1), t || Ca(e)), null;
      case 13:
        return Mg(t, e, l);
      case 4:
        return oc(
          e,
          e.stateNode.containerInfo
        ), a = e.pendingProps, t === null ? e.child = dn(
          e,
          null,
          a,
          l
        ) : xt(t, e, a, l), e.child;
      case 11:
        return Fh(
          t,
          e,
          e.type,
          e.pendingProps,
          l
        );
      case 7:
        return a = e.pendingProps, Yn(t, e), xt(t, e, a, l), e.child;
      case 8:
        return xt(
          t,
          e,
          e.pendingProps.children,
          l
        ), e.child;
      case 12:
        return xt(
          t,
          e,
          e.pendingProps.children,
          l
        ), e.child;
      case 10:
        return ip(t, e, l);
      case 9:
        return n = e.type._context, a = e.pendingProps.children, fn(e), n = Jt(n), a = a(n), e.flags |= 1, xt(t, e, a, l), e.child;
      case 14:
        return Ih(
          t,
          e,
          e.type,
          e.pendingProps,
          l
        );
      case 15:
        return Ag(
          t,
          e,
          e.type,
          e.pendingProps,
          l
        );
      case 19:
        return Pf(t, e, l);
      case 31:
        return OS(t, e, l);
      case 22:
        return Dg(
          t,
          e,
          l,
          e.pendingProps
        );
      case 24:
        return fn(e), a = Jt(Ut), t === null ? (n = Qr(), n === null && (n = ft, u = Xr(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= l), n = u), e.memoizedState = { parent: a, cache: n }, Zr(e), ma(e, Ut, n)) : ((t.lanes & l) !== 0 && (Yf(t, e), pi(e, null, null, l), hi()), n = t.memoizedState, u = e.memoizedState, n.parent !== a ? (n = { parent: a, cache: a }, e.memoizedState = n, e.lanes === 0 && (e.memoizedState = e.updateQueue.baseState = n), ma(e, Ut, a)) : (a = u.cache, ma(e, Ut, a), a !== n.cache && qf(
          e,
          [Ut],
          l,
          !0
        ))), xt(
          t,
          e,
          e.pendingProps.children,
          l
        ), e.child;
      case 30:
        return e.stateNode === null && (e.stateNode = {
          autoName: null,
          paired: null,
          clones: null,
          ref: null
        }), a = e.pendingProps, a.name != null && a.name !== "auto" ? e.flags |= t === null ? 18882560 : 18874368 : $ && Gc(e), t !== null && t.memoizedProps.name !== a.name ? e.flags |= 4194816 : Yn(t, e), xt(t, e, a.children, l), e.child;
      case 29:
        throw e.pendingProps;
    }
    throw Error(N(156, e.tag));
  }
  function Bl(t) {
    t.flags |= 4;
  }
  function nf(t, e, l, a, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = l === null ? Hp(e, a) : Hp(e, a) && (a.src !== l.src || a.srcSet !== l.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (o0()) t.flags |= 8192;
        else
          throw un = vc, Vr;
    } else t.flags &= -16777217;
  }
  function op(t, e) {
    if (e.type !== "stylesheet" || (e.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !U0(e))
      if (o0()) t.flags |= 8192;
      else
        throw un = vc, Vr;
  }
  function Bo(t, e) {
    e !== null && (t.flags |= 4), t.flags & 16384 && (e = t.tag !== 22 ? av() : 536870912, t.lanes |= e, pu |= e);
  }
  function ti(t, e) {
    if (!$)
      switch (t.tailMode) {
        case "visible":
          break;
        case "collapsed":
          for (var l = t.tail, a = null; l !== null; )
            l.alternate !== null && (a = l), l = l.sibling;
          a === null ? e || t.tail === null ? t.tail = null : t.tail.sibling = null : a.sibling = null;
          break;
        default:
          for (e = t.tail, l = null; e !== null; )
            e.alternate !== null && (l = e), e = e.sibling;
          l === null ? t.tail = null : l.sibling = null;
      }
  }
  function gt(t) {
    var e = t.alternate !== null && t.alternate.child === t.child, l = 0, a = 0;
    if (e)
      for (var n = t.child; n !== null; )
        l |= n.lanes | n.childLanes, a |= n.subtreeFlags & 1206910976, a |= n.flags & 1206910976, n.return = t, n = n.sibling;
    else
      for (n = t.child; n !== null; )
        l |= n.lanes | n.childLanes, a |= n.subtreeFlags, a |= n.flags, n.return = t, n = n.sibling;
    return t.subtreeFlags |= a, t.childLanes = l, e;
  }
  function AS(t, e, l) {
    var a = e.pendingProps;
    switch (Gr(e), e.tag) {
      case 16:
      case 15:
      case 0:
      case 11:
      case 7:
      case 8:
      case 12:
      case 9:
      case 14:
        return gt(e), null;
      case 1:
        return gt(e), null;
      case 3:
        return l = e.stateNode, a = null, t !== null && (a = t.memoizedState.cache), e.memoizedState.cache !== a && (e.flags |= 2048), xl(Ut), ru(), l.pendingContext && (l.context = l.pendingContext, l.pendingContext = null), (t === null || t.child === null) && (qn(e) ? Bl(e) : t === null || t.memoizedState.isDehydrated && (e.flags & 256) === 0 || (e.flags |= 1024, Ps())), gt(e), null;
      case 26:
        var n = e.type, u = e.memoizedState;
        return t === null ? (Bl(e), u !== null ? (gt(e), op(e, u)) : (gt(e), nf(
          e,
          n,
          null,
          a,
          l
        ))) : u ? u !== t.memoizedState ? (Bl(e), gt(e), op(e, u)) : (gt(e), e.flags &= -16777217) : (t = t.memoizedProps, t !== a && Bl(e), gt(e), nf(
          e,
          n,
          t,
          a,
          l
        )), null;
      case 27:
        if (cc(e), l = ga.current, n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== a && Bl(e);
        else {
          if (!a) {
            if (e.stateNode === null)
              throw Error(N(166));
            return gt(e), e.subtreeFlags &= -33554433, null;
          }
          t = gl.current, qn(e) ? Rh(e, t) : (t = M0(n, a, l), e.stateNode = t, Bl(e));
        }
        return gt(e), e.subtreeFlags &= -33554433, null;
      case 5:
        if (cc(e), n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== a && Bl(e);
        else {
          if (!a) {
            if (e.stateNode === null)
              throw Error(N(166));
            return gt(e), e.subtreeFlags &= -33554433, null;
          }
          if (u = gl.current, qn(e))
            Rh(e, u);
          else {
            var i = Bi(
              ga.current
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
            u[$t] = e, u[be] = a;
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
            t: switch (It(u, n, a), n) {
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
            a && Bl(e);
          }
        }
        return gt(e), e.subtreeFlags &= -33554433, nf(
          e,
          e.type,
          t === null ? null : t.memoizedProps,
          e.pendingProps,
          l
        ), null;
      case 6:
        if (t && e.stateNode != null)
          t.memoizedProps !== a && Bl(e);
        else {
          if (typeof a != "string" && e.stateNode === null)
            throw Error(N(166));
          if (t = ga.current, qn(e)) {
            if (t = e.stateNode, l = e.memoizedProps, a = null, n = Vt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  a = n.memoizedProps;
              }
            t[$t] = e, t = !!(t.nodeValue === l || a !== null && a.suppressHydrationWarning === !0 || b0(t.nodeValue, l)), t || Ca(e, !0);
          } else
            t = Bi(t).createTextNode(
              a
            ), t[$t] = e, e.stateNode = t;
        }
        return gt(e), null;
      case 31:
        if (l = e.memoizedState, t === null || t.memoizedState !== null) {
          if (a = qn(e), l !== null) {
            if (t === null) {
              if (!a) throw Error(N(318));
              if (t = e.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(557));
              t[$t] = e;
            } else
              cn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            gt(e), t = !1;
          } else
            l = Ps(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = l), t = !0;
          if (!t)
            return e.flags & 256 ? (we(e), e) : (we(e), null);
          if ((e.flags & 128) !== 0)
            throw Error(N(558));
        }
        return gt(e), null;
      case 13:
        if (a = e.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = qn(e), a !== null && a.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(N(318));
              if (n = e.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(N(317));
              n[$t] = e;
            } else
              cn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            gt(e), n = !1;
          } else
            n = Ps(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return e.flags & 256 ? (we(e), e) : (we(e), null);
        }
        return we(e), (e.flags & 128) !== 0 ? (e.lanes = l, e) : (l = a !== null, t = t !== null && t.memoizedState !== null, l && (a = e.child, n = null, a.alternate !== null && a.alternate.memoizedState !== null && a.alternate.memoizedState.cachePool !== null && (n = a.alternate.memoizedState.cachePool.pool), u = null, a.memoizedState !== null && a.memoizedState.cachePool !== null && (u = a.memoizedState.cachePool.pool), u !== n && (a.flags |= 2048)), l !== t && l && (e.child.flags |= 8192), Bo(e, e.updateQueue), gt(e), null);
      case 4:
        return ru(), t === null && yd(e.stateNode.containerInfo), e.flags |= 67108864, gt(e), null;
      case 10:
        return xl(e.type), gt(e), null;
      case 19:
        if ($r(e), a = e.memoizedState, a === null) return gt(e), null;
        if (n = (e.flags & 128) !== 0, u = a.rendering, u === null)
          if (n) ti(a, !1);
          else {
            if (Dt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = e.child; t !== null; ) {
                if (u = yc(t), u !== null) {
                  for (e.flags |= 128, ti(a, !1), t = u.updateQueue, e.updateQueue = t, Bo(e, t), e.subtreeFlags = 0, t = l, l = e.child; l !== null; )
                    Rv(l, t), l = l.sibling;
                  return Ai(
                    e,
                    Ft.current & 1 | 2
                  ), $ && Rl(e, a.treeForkCount), e.child;
                }
                t = t.sibling;
              }
            a.tail !== null && ze() > Cc && (e.flags |= 128, n = !0, ti(a, !1), e.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = yc(u), t !== null) {
              if (e.flags |= 128, n = !0, t = t.updateQueue, e.updateQueue = t, Bo(e, t), ti(a, !0), a.tail === null && a.tailMode !== "collapsed" && a.tailMode !== "visible" && !u.alternate && !$)
                return gt(e), null;
            } else
              2 * ze() - a.renderingStartTime > Cc && l !== 536870912 && (e.flags |= 128, n = !0, ti(a, !1), e.lanes = 4194304);
          a.isBackwards ? (u.sibling = e.child, e.child = u) : (t = a.last, t !== null ? t.sibling = u : e.child = u, a.last = u);
        }
        if (a.tail !== null) {
          t = a.tail;
          t: {
            for (l = t; l !== null; ) {
              if (l.alternate !== null) {
                l = !1;
                break t;
              }
              l = l.sibling;
            }
            l = !0;
          }
          return a.rendering = t, a.tail = t.sibling, a.renderingStartTime = ze(), t.sibling = null, u = Ft.current, u = n ? u & 1 | 2 : u & 1, a.tailMode === "visible" || a.tailMode === "collapsed" || !l || $ ? Ai(e, u) : (l = u, bt(Pt, e), bt(Ft, l), ae === null && (ae = e)), $ && Rl(e, a.treeForkCount), t;
        }
        return gt(e), null;
      case 22:
      case 23:
        return we(e), Kr(), a = e.memoizedState !== null, t !== null ? t.memoizedState !== null !== a && (e.flags |= 8192) : a && (e.flags |= 8192), a ? (l & 536870912) !== 0 && (e.flags & 128) === 0 && (gt(e), e.subtreeFlags & 6 && (e.flags |= 8192)) : gt(e), l = e.updateQueue, l !== null && Bo(e, l.retryQueue), l = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (l = t.memoizedState.cachePool.pool), a = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (a = e.memoizedState.cachePool.pool), a !== l && (e.flags |= 2048), t !== null && Wt(nn), null;
      case 24:
        return l = null, t !== null && (l = t.memoizedState.cache), e.memoizedState.cache !== l && (e.flags |= 2048), xl(Ut), gt(e), null;
      case 25:
        return null;
      case 30:
        return e.flags |= 33554432, gt(e), null;
    }
    throw Error(N(156, e.tag));
  }
  function DS(t, e) {
    switch (Gr(e), e.tag) {
      case 1:
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 3:
        return xl(Ut), ru(), t = e.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (e.flags = t & -65537 | 128, e) : null;
      case 26:
      case 27:
      case 5:
        return cc(e), null;
      case 31:
        if (e.memoizedState !== null) {
          if (we(e), e.alternate === null)
            throw Error(N(340));
          cn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 13:
        if (we(e), t = e.memoizedState, t !== null && t.dehydrated !== null) {
          if (e.alternate === null)
            throw Error(N(340));
          cn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 19:
        return $r(e), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, t = e.memoizedState, t !== null && (t.rendering = null, t.tail = null), e.flags |= 4, e) : null;
      case 4:
        return ru(), null;
      case 10:
        return xl(e.type), null;
      case 22:
      case 23:
        return we(e), Kr(), t !== null && Wt(nn), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 24:
        return xl(Ut), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function Bg(t, e) {
    switch (Gr(e), e.tag) {
      case 3:
        xl(Ut), ru();
        break;
      case 26:
      case 27:
      case 5:
        cc(e);
        break;
      case 4:
        ru();
        break;
      case 31:
        e.memoizedState !== null && we(e);
        break;
      case 13:
        we(e);
        break;
      case 19:
        $r(e);
        break;
      case 10:
        xl(e.type);
        break;
      case 22:
      case 23:
        we(e), Kr(), t !== null && Wt(nn);
        break;
      case 24:
        xl(Ut);
    }
  }
  function Zi(t, e) {
    try {
      var l = e.updateQueue, a = l !== null ? l.lastEffect : null;
      if (a !== null) {
        var n = a.next;
        l = n;
        do {
          if ((l.tag & t) === t) {
            a = void 0;
            var u = l.create, i = l.inst;
            a = u(), i.destroy = a;
          }
          l = l.next;
        } while (l !== n);
      }
    } catch (o) {
      ct(e, e.return, o);
    }
  }
  function Da(t, e, l) {
    try {
      var a = e.updateQueue, n = a !== null ? a.lastEffect : null;
      if (n !== null) {
        var u = n.next;
        a = u;
        do {
          if ((a.tag & t) === t) {
            var i = a.inst, o = i.destroy;
            if (o !== void 0) {
              i.destroy = void 0, n = e;
              var c = l, s = o;
              try {
                s();
              } catch (f) {
                ct(
                  n,
                  c,
                  f
                );
              }
            }
          }
          a = a.next;
        } while (a !== u);
      }
    } catch (f) {
      ct(e, e.return, f);
    }
  }
  function Rg(t) {
    var e = t.updateQueue;
    if (e !== null) {
      var l = t.stateNode;
      try {
        Qv(e, l);
      } catch (a) {
        ct(t, t.return, a);
      }
    }
  }
  function Ug(t, e, l) {
    l.props = hn(
      t.type,
      t.memoizedProps
    ), l.state = t.memoizedState;
    try {
      l.componentWillUnmount();
    } catch (a) {
      ct(t, e, a);
    }
  }
  function rl(t, e) {
    try {
      var l = t.ref;
      if (l !== null) {
        switch (t.tag) {
          case 26:
          case 27:
          case 5:
            var a = t.stateNode;
            break;
          case 30:
            var n = t.stateNode, u = Ll(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = z0(u)), a = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new De(t);
              ye(
                t.child,
                !1,
                yN,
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
        typeof l == "function" ? t.refCleanup = l(a) : l.current = a;
      }
    } catch (o) {
      ct(t, e, o);
    }
  }
  function Kt(t, e) {
    var l = t.ref, a = t.refCleanup;
    if (l !== null)
      if (typeof a == "function")
        try {
          a();
        } catch (n) {
          ct(t, e, n);
        } finally {
          t.refCleanup = null, t = t.alternate, t != null && (t.refCleanup = null);
        }
      else if (typeof l == "function")
        try {
          l(null);
        } catch (n) {
          ct(t, e, n);
        }
      else l.current = null;
  }
  function Tc(t, e) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && e !== null)
      for (var l = 0; l < e.length; l++)
        A0(
          t.stateNode,
          e[l]
        );
  }
  function cp(t) {
    for (var e = t.return; e !== null && (rd(e) && A0(t.stateNode, e.stateNode), !fd(e)); )
      e = e.return;
  }
  function yi(t) {
    for (var e = t.return; e !== null && (rd(e) && bN(t.stateNode, e.stateNode), !fd(e)); )
      e = e.return;
  }
  function fd(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function rd(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function tr(t) {
    var e = t.type, l = t.memoizedProps, a = t.stateNode;
    try {
      t: switch (e) {
        case "button":
        case "input":
        case "select":
        case "textarea":
          l.autoFocus && a.focus();
          break t;
        case "img":
          l.src ? a.src = l.src : l.srcSet && (a.srcset = l.srcSet);
      }
    } catch (n) {
      ct(t, t.return, n);
    }
  }
  function uf(t, e, l) {
    try {
      var a = t.stateNode;
      tN(a, t.type, l, e), a[be] = e;
    } catch (n) {
      ct(t, t.return, n);
    }
  }
  function Hg(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && Ba(t.type) || t.tag === 4;
  }
  function of(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || Hg(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && Ba(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function er(t, e, l, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? (l.nodeType === 9 ? l.body : l.nodeName === "HTML" ? l.ownerDocument.body : l).insertBefore(n, e) : (e = l.nodeType === 9 ? l.body : l.nodeName === "HTML" ? l.ownerDocument.body : l, e.appendChild(n), l = l._reactRootContainer, l != null || e.onclick !== null || (e.onclick = hl)), Tc(t, a), lt = !0;
    else if (n !== 4 && (n === 27 && (Tc(t, a), a = null, Ba(t.type) && (l = t.stateNode, e = null)), t = t.child, t !== null))
      for (er(
        t,
        e,
        l,
        a
      ), t = t.sibling; t !== null; )
        er(
          t,
          e,
          l,
          a
        ), t = t.sibling;
  }
  function Ec(t, e, l, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? l.insertBefore(n, e) : l.appendChild(n), Tc(t, a), lt = !0;
    else if (n !== 4 && (n === 27 && (Tc(t, a), a = null, Ba(t.type) && (l = t.stateNode)), t = t.child, t !== null))
      for (Ec(
        t,
        e,
        l,
        a
      ), t = t.sibling; t !== null; )
        Ec(
          t,
          e,
          l,
          a
        ), t = t.sibling;
  }
  function xg(t) {
    var e = t.stateNode, l = t.memoizedProps;
    try {
      for (var a = t.type, n = e.attributes; n.length; )
        e.removeAttributeNode(n[0]);
      It(e, a, l), e[$t] = t, e[be] = l;
    } catch (u) {
      ct(t, t.return, u);
    }
  }
  var zc = !1, Te = null;
  function sp(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (zc = !0);
  }
  var dl = null;
  function fp() {
    var t = dl;
    return dl = null, t;
  }
  var pe = 0;
  function _u(t, e, l, a, n) {
    return pe = 0, qg(
      t.child,
      e,
      l,
      a,
      n
    );
  }
  function qg(t, e, l, a, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (a !== null) {
          var o = Nr(i);
          a.push(o), o.view && (u = !0);
        } else
          u || Nr(i).view && (u = !0);
        zc = !0, w0(
          i,
          pe === 0 ? e : e + "_" + pe,
          l
        ), pe++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || qg(
        t.child,
        e,
        l,
        a,
        n
      ) && (u = !0));
      t = t.sibling;
    }
    return u;
  }
  function bl(t, e) {
    for (; t !== null; )
      t.tag === 5 ? T0(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && e || bl(
        t.child,
        e
      )), t = t.sibling;
  }
  function Fo(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (Fo(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var e = t.memoizedProps;
          if (e.name == null || e.name === "auto")
            throw Error(N(544));
          var l = e.name;
          e = Vl(e.default, e.share), e !== "none" && (_u(
            t,
            l,
            e,
            null,
            !1
          ) || bl(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function lr(t, e) {
    if (t.tag === 30) {
      var l = t.stateNode, a = t.memoizedProps, n = Ll(a, l), u = Vl(
        a.default,
        l.paired ? a.share : a.enter
      );
      u !== "none" ? _u(t, n, u, null, !1) ? (Fo(t), l.paired || e || vu(t, a.onEnter)) : bl(t.child, !1) : Fo(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        lr(t, e), t = t.sibling;
    else Fo(t);
  }
  function ar(t) {
    if (Te !== null && Te.size !== 0) {
      var e = Te;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var l = t.memoizedProps, a = l.name;
              if (a != null && a !== "auto") {
                var n = e.get(a);
                if (n !== void 0) {
                  var u = Vl(
                    l.default,
                    l.share
                  );
                  if (u !== "none" && (_u(
                    t,
                    a,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, vu(t, l.onShare)) : bl(t.child, !1)), e.delete(a), e.size === 0) break;
                }
              }
            }
            ar(t);
          }
          t = t.sibling;
        }
    }
  }
  function nr(t) {
    if (t.tag === 30) {
      var e = t.memoizedProps, l = Ll(e, t.stateNode), a = Te !== null ? Te.get(l) : void 0, n = Vl(
        e.default,
        a !== void 0 ? e.share : e.exit
      );
      n !== "none" && (_u(t, l, n, null, !1) ? a !== void 0 ? (n = t.stateNode, a.paired = n, n.paired = a, Te.delete(l), vu(t, e.onShare)) : vu(t, e.onExit) : bl(t.child, !1)), Te !== null && ar(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        nr(t), t = t.sibling;
    else
      Te !== null && ar(t);
  }
  function Lg(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, l = Ll(e, t.stateNode);
        e = Vl(e.default, e.update), t.flags &= -5, e !== "none" && _u(
          t,
          l,
          e,
          t.memoizedState = [],
          !1
        );
      } else
        (t.subtreeFlags & 33554432) !== 0 && Lg(t);
      t = t.sibling;
    }
  }
  function ur(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var e = t.stateNode;
            e.paired !== null && (e.paired = null, bl(t.child, !1));
          }
          ur(t);
        }
        t = t.sibling;
      }
  }
  function Io(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, bl(t.child, !1), ur(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Io(t), t = t.sibling;
    else ur(t);
  }
  function Yg(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? bl(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && Yg(t), t = t.sibling;
  }
  function dd(t, e, l, a, n, u, i) {
    for (var o = !1; e !== null; ) {
      if (e.tag === 5) {
        var c = e.stateNode;
        if (u !== null && pe < u.length) {
          var s = u[pe], f = Nr(c);
          (s.view || f.view) && (o = !0);
          var p;
          if (p = (t.flags & 4) === 0)
            if (f.clip) p = !0;
            else {
              p = s.rect;
              var d = f.rect;
              p = p.y !== d.y || p.x !== d.x || p.height !== d.height || p.width !== d.width;
            }
          p && (t.flags |= 4), f.abs ? f = !s.abs : (s = s.rect, f = f.rect, f = s.height !== f.height || s.width !== f.width), f && (t.flags |= 32);
        } else t.flags |= 32;
        (t.flags & 4) !== 0 && w0(
          c,
          pe === 0 ? l : l + "_" + pe,
          n
        ), o && (t.flags & 4) !== 0 || (dl === null && (dl = []), dl.push(
          c,
          pe === 0 ? a : a + "_" + pe,
          e.memoizedProps
        )), pe++;
      } else (e.tag !== 22 || e.memoizedState === null) && (e.tag === 30 && i ? t.flags |= e.flags & 32 : dd(
        t,
        e.child,
        l,
        a,
        n,
        u,
        i
      ) && (o = !0));
      e = e.sibling;
    }
    return o;
  }
  function jg(t, e) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var l = t.memoizedProps, a = t.stateNode, n = Ll(l, a), u = Vl(l.default, l.update);
        if (e) {
          a = a.clones;
          var i = a === null ? null : a.map(iN);
        } else
          i = t.memoizedState, t.memoizedState = null;
        a = t;
        var o = t.child;
        pe = 0, n = dd(
          a,
          o,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (e || vu(t, l.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && jg(t, e);
      t = t.sibling;
    }
  }
  var Gt = !1, ut = !1, cl = !1, cf = !1, rp = typeof WeakSet == "function" ? WeakSet : Set, Xt = null, sl = !1, ci = !1, Oc = !1, ir = !1;
  function MS(t, e, l) {
    if (t = t.containerInfo, yr = wu, t = Ov(t), qr(t)) {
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
            var o = 0, c = -1, s = -1, f = 0, p = 0, d = t, h = null;
            e: for (; ; ) {
              for (var b; d !== a || u !== 0 && d.nodeType !== 3 || (c = o + u), d !== i || n !== 0 && d.nodeType !== 3 || (s = o + n), d.nodeType === 3 && (o += d.nodeValue.length), (b = d.firstChild) !== null; )
                h = d, d = b;
              for (; ; ) {
                if (d === t) break e;
                if (h === a && ++f === u && (c = o), h === i && ++p === n && (s = o), (b = d.nextSibling) !== null) break;
                d = h, h = d.parentNode;
              }
              d = b;
            }
            a = c === -1 || s === -1 ? null : { start: c, end: s };
          } else a = null;
        }
      a = a || { start: 0, end: 0 };
    } else a = null;
    for (br = { focusedElem: t, selectionRange: a }, wu = !1, l = (l & 335544064) === l, Xt = e, e = l ? 9270 : 1024; Xt !== null; ) {
      if (t = Xt, l && (a = t.deletions, a !== null))
        for (u = 0; u < a.length; u++)
          l && nr(a[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        l && sp(t), Ro(l);
      else {
        if (t.tag === 22) {
          if (a = t.alternate, t.memoizedState !== null) {
            a !== null && a.memoizedState === null && l && nr(a), Ro(l);
            continue;
          } else if (a !== null && a.memoizedState !== null) {
            l && sp(t), Ro(l);
            continue;
          }
        }
        a = t.child, (t.subtreeFlags & e) !== 0 && a !== null ? (a.return = t, Xt = a) : (l && Lg(t), Ro(l));
      }
    }
    Te = null;
  }
  function Ro(t) {
    for (; Xt !== null; ) {
      var e = Xt, l = t, a = e.alternate, n = e.flags;
      switch (e.tag) {
        case 0:
        case 11:
        case 15:
          break;
        case 1:
          if ((n & 1024) !== 0 && a !== null) {
            l = void 0, n = a.memoizedProps, a = a.memoizedState;
            var u = e.stateNode;
            try {
              var i = hn(
                e.type,
                n
              );
              l = u.getSnapshotBeforeUpdate(
                i,
                a
              ), u.__reactInternalSnapshotBeforeUpdate = l;
            } catch (o) {
              ct(e, e.return, o);
            }
          }
          break;
        case 3:
          if ((n & 1024) !== 0) {
            if (a = e.stateNode.containerInfo, l = a.nodeType, l === 9)
              wr(a);
            else if (l === 1)
              switch (a.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  wr(a);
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
          l && a !== null && (l = Ll(
            a.memoizedProps,
            a.stateNode
          ), n = e.memoizedProps, n = Vl(n.default, n.update), n !== "none" && _u(
            a,
            l,
            n,
            a.memoizedState = [],
            !0
          ));
          break;
        default:
          if ((n & 1024) !== 0) throw Error(N(163));
      }
      if (a = e.sibling, a !== null) {
        a.return = e.return, Xt = a;
        break;
      }
      Xt = e.return;
    }
  }
  function Gg(t, e, l) {
    var a = l.flags;
    switch (l.tag) {
      case 0:
      case 11:
      case 15:
        fl(t, l), a & 4 && Zi(5, l);
        break;
      case 1:
        if (fl(t, l), a & 4)
          if (t = l.stateNode, e === null)
            try {
              t.componentDidMount();
            } catch (i) {
              ct(l, l.return, i);
            }
          else {
            var n = hn(
              l.type,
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
              ct(
                l,
                l.return,
                i
              );
            }
          }
        a & 64 && Rg(l), a & 512 && rl(l, l.return);
        break;
      case 3:
        if (fl(t, l), a & 64 && (t = l.updateQueue, t !== null)) {
          if (e = null, l.child !== null)
            switch (l.child.tag) {
              case 27:
              case 5:
                e = l.child.stateNode;
                break;
              case 1:
                e = l.child.stateNode;
            }
          try {
            Qv(t, e);
          } catch (i) {
            ct(l, l.return, i);
          }
        }
        break;
      case 27:
        e === null && a & 4 && xg(l);
      case 26:
      case 5:
        fl(t, l), e === null && a & 4 && tr(l), a & 512 && rl(l, l.return);
        break;
      case 12:
        fl(t, l);
        break;
      case 31:
        fl(t, l), a & 4 && Zg(t, l);
        break;
      case 13:
        fl(t, l), a & 4 && Kg(t, l), a & 64 && (t = l.memoizedState, t !== null && (t = t.dehydrated, t !== null && (l = XS.bind(
          null,
          l
        ), wN(t, l))));
        break;
      case 22:
        if (a = l.memoizedState !== null || Gt, !a) {
          var u = e !== null && e.memoizedState !== null || ut;
          e = Gt, n = ut, Gt = a, (ut = u) && !n ? (a = 2, (l.subtreeFlags & 8772) !== 0 && (a |= 1), Je(
            t,
            l,
            a
          )) : fl(t, l), Gt = e, ut = n;
        }
        break;
      case 30:
        fl(t, l), a & 512 && rl(l, l.return);
        break;
      case 7:
        a & 512 && rl(l, l.return);
      default:
        fl(t, l);
    }
  }
  function or(t, e) {
    for (t = t.child; t !== null; )
      Xg(t, e), t = t.sibling;
  }
  function Xg(t, e) {
    switch (t.tag) {
      case 5:
      case 26:
        try {
          var l = t.stateNode;
          if (e) {
            var a = l.style;
            typeof a.setProperty == "function" ? a.setProperty("display", "none", "important") : a.display = "none";
          } else {
            var n = t.stateNode, u = t.memoizedProps.style, i = u != null && u.hasOwnProperty("display") ? u.display : null;
            n.style.display = i == null || typeof i == "boolean" ? "" : ("" + i).trim();
          }
        } catch (c) {
          ct(t, t.return, c);
        }
        cr(t, e);
        break;
      case 6:
        try {
          t.stateNode.nodeValue = e ? "" : t.memoizedProps, lt = !0;
        } catch (c) {
          ct(t, t.return, c);
        }
        break;
      case 18:
        try {
          var o = t.stateNode;
          e ? _p(o, !0) : _p(t.stateNode, !1);
        } catch (c) {
          ct(t, t.return, c);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && or(t, e);
        break;
      default:
        or(t, e);
    }
  }
  function cr(t, e) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var l = t, a = e;
          switch (l.tag) {
            case 4:
              Xg(l, a);
              break t;
            case 22:
              l.memoizedState === null && cr(l, a);
              break t;
            default:
              cr(l, a);
          }
        }
        t = t.sibling;
      }
  }
  function Qg(t) {
    var e = t.alternate;
    e !== null && (t.alternate = null, Qg(e)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (e = t.stateNode, e !== null && Hc(e)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var zt = null, me = !1;
  function $e(t, e, l) {
    for (l = l.child; l !== null; )
      Vg(t, e, l), l = l.sibling;
  }
  function Vg(t, e, l) {
    if (Oe && typeof Oe.onCommitFiberUnmount == "function")
      try {
        Oe.onCommitFiberUnmount(Li, l);
      } catch {
      }
    switch (l.tag) {
      case 26:
        ut || Kt(l, e), $e(
          t,
          e,
          l
        ), l.memoizedState ? l.memoizedState.count-- : l.stateNode && !ut && (l = l.stateNode, l.parentNode.removeChild(l));
        break;
      case 27:
        ut || Kt(l, e), yi(l);
        var a = zt, n = me;
        Ba(l.type) && (zt = l.stateNode, me = !1), $e(
          t,
          e,
          l
        ), k0(
          l.stateNode,
          l.type,
          l.memoizedProps
        ), zt = a, me = n;
        break;
      case 5:
        ut || Kt(l, e), yi(l);
      case 6:
        if (l.tag === 6 && yi(l), a = zt, n = me, zt = null, $e(
          t,
          e,
          l
        ), zt = a, me = n, zt !== null)
          if (me)
            try {
              (zt.nodeType === 9 ? zt.body : zt.nodeName === "HTML" ? zt.ownerDocument.body : zt).removeChild(l.stateNode), lt = !0;
            } catch (u) {
              ct(
                l,
                e,
                u
              );
            }
          else
            try {
              zt.removeChild(l.stateNode), lt = !0;
            } catch (u) {
              ct(
                l,
                e,
                u
              );
            }
        break;
      case 18:
        zt !== null && (me ? (t = zt, Op(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          l.stateNode
        ), Tu(t)) : Op(zt, l.stateNode));
        break;
      case 4:
        a = zt, n = me, zt = l.stateNode.containerInfo, me = !0, $e(
          t,
          e,
          l
        ), zt = a, me = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        Da(2, l, e), ut || Da(4, l, e), $e(
          t,
          e,
          l
        );
        break;
      case 1:
        ut || (Kt(l, e), a = l.stateNode, typeof a.componentWillUnmount == "function" && Ug(
          l,
          e,
          a
        )), $e(
          t,
          e,
          l
        );
        break;
      case 21:
        $e(
          t,
          e,
          l
        );
        break;
      case 22:
        ut = (a = ut) || l.memoizedState !== null, $e(
          t,
          e,
          l
        ), ut = a;
        break;
      case 30:
        Kt(l, e), $e(
          t,
          e,
          l
        );
        break;
      case 7:
        ut || Kt(l, e), $e(
          t,
          e,
          l
        );
        break;
      default:
        $e(
          t,
          e,
          l
        );
    }
  }
  function Zg(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        Tu(t);
      } catch (l) {
        ct(e, e.return, l);
      }
    }
  }
  function Kg(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        Tu(t);
      } catch (l) {
        ct(e, e.return, l);
      }
  }
  function kS(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var e = t.stateNode;
        return e === null && (e = t.stateNode = new rp()), e;
      case 22:
        return t = t.stateNode, e = t._retryCache, e === null && (e = t._retryCache = new rp()), e;
      default:
        throw Error(N(435, t.tag));
    }
  }
  function Uo(t, e) {
    var l = kS(t);
    e.forEach(function(a) {
      if (!l.has(a)) {
        l.add(a);
        var n = QS.bind(null, t, a);
        a.then(n, n);
      }
    });
  }
  function ce(t, e, l) {
    var a = e.deletions;
    if (a !== null)
      for (var n = 0; n < a.length; n++) {
        var u = a[n], i = t, o = e, c = o;
        t: for (; c !== null; ) {
          switch (c.tag) {
            case 27:
              if (Ba(c.type)) {
                zt = c.stateNode, me = !1;
                break t;
              }
              break;
            case 5:
              zt = c.stateNode, me = !1;
              break t;
            case 3:
            case 4:
              zt = c.stateNode.containerInfo, me = !0;
              break t;
          }
          c = c.return;
        }
        if (zt === null) throw Error(N(160));
        Vg(i, o, u), zt = null, me = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (e.subtreeFlags & 13886)
      for (e = e.child; e !== null; )
        $g(e, t, l), e = e.sibling;
  }
  var We = null;
  function $g(t, e, l) {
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
        ce(e, t, l), se(t), n & 4 && (Da(3, t, t.return), Zi(3, t), Da(5, t, t.return));
        break;
      case 1:
        ce(e, t, l), se(t), n & 512 && (ut || a === null || Kt(a, a.return)), n & 64 && Gt && (t = t.updateQueue, t !== null && (e = t.callbacks, e !== null && (l = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = l === null ? e : l.concat(e))));
        break;
      case 26:
        if (u = We, ce(e, t, l), se(t), n & 512 && (ut || a === null || Kt(a, a.return)), n & 4)
          if (n = a !== null ? a.memoizedState : null, l = t.memoizedState, a === null)
            if (l === null)
              if (t.stateNode === null)
                if (Gt)
                  t.stateNode = N0(
                    t.type,
                    t.memoizedProps,
                    e.containerInfo,
                    t
                  );
                else {
                  t: {
                    e = t.type, l = t.memoizedProps, n = u.ownerDocument || u;
                    e: switch (e) {
                      case "title":
                        a = n.getElementsByTagName("title")[0], (!a || a[Gi] || a[$t] || a.namespaceURI === "http://www.w3.org/2000/svg" || a.hasAttribute("itemprop")) && (a = n.createElement(e), n.head.insertBefore(
                          a,
                          n.querySelector("head > title")
                        )), It(a, e, l), a[$t] = t, Qt(a), e = a;
                        break t;
                      case "link":
                        if (u = Up(
                          "link",
                          "href",
                          n
                        ).get(e + (l.href || ""))) {
                          for (i = 0; i < u.length; i++)
                            if (a = u[i], a.getAttribute("href") === (l.href == null || l.href === "" ? null : l.href) && a.getAttribute("rel") === (l.rel == null ? null : l.rel) && a.getAttribute("title") === (l.title == null ? null : l.title) && a.getAttribute("crossorigin") === (l.crossOrigin == null ? null : l.crossOrigin)) {
                              u.splice(i, 1);
                              break e;
                            }
                        }
                        a = n.createElement(e), It(a, e, l), n.head.appendChild(a);
                        break;
                      case "meta":
                        if (u = Up(
                          "meta",
                          "content",
                          n
                        ).get(e + (l.content || ""))) {
                          for (i = 0; i < u.length; i++)
                            if (a = u[i], a.getAttribute("content") === (l.content == null ? null : "" + l.content) && a.getAttribute("name") === (l.name == null ? null : l.name) && a.getAttribute("property") === (l.property == null ? null : l.property) && a.getAttribute("http-equiv") === (l.httpEquiv == null ? null : l.httpEquiv) && a.getAttribute("charset") === (l.charSet == null ? null : l.charSet)) {
                              u.splice(i, 1);
                              break e;
                            }
                        }
                        a = n.createElement(e), It(a, e, l), n.head.appendChild(a);
                        break;
                      default:
                        throw Error(N(468, e));
                    }
                    a[$t] = t, Qt(a), e = a;
                  }
                  t.stateNode = e;
                }
              else
                Gt || zr(u, t.type, t.stateNode);
            else
              t.stateNode = Rp(
                u,
                l,
                t.memoizedProps
              );
          else
            n !== l ? (n === null ? (e = a.stateNode, e === null || ut || e.parentNode.removeChild(e)) : n.count--, l === null ? Gt || zr(u, t.type, t.stateNode) : Rp(u, l, t.memoizedProps)) : l === null && t.stateNode !== null && uf(
              t,
              t.memoizedProps,
              a.memoizedProps
            );
        break;
      case 27:
        ce(e, t, l), se(t), n & 512 && (ut || a === null || Kt(a, a.return)), a !== null && n & 4 && uf(
          t,
          t.memoizedProps,
          a.memoizedProps
        );
        break;
      case 5:
        if (u = cl, cl = !1, ce(e, t, l), cl = u, se(t), n & 512 && (ut || a === null || Kt(a, a.return)), t.flags & 32) {
          e = t.stateNode;
          try {
            mu(e, ""), lt = !0;
          } catch (f) {
            ct(t, t.return, f);
          }
        }
        n & 4 && t.stateNode != null && (e = t.memoizedProps, uf(
          t,
          e,
          a !== null ? a.memoizedProps : e
        )), n & 1024 && (cf = !0);
        break;
      case 6:
        if (ce(e, t, l), se(t), n & 4) {
          if (t.stateNode === null)
            throw Error(N(162));
          e = t.memoizedProps, l = t.stateNode;
          try {
            l.nodeValue = e, lt = !0;
          } catch (f) {
            ct(t, t.return, f);
          }
        }
        break;
      case 3:
        if (lt = !1, lc = null, u = We, We = Ri(e.containerInfo), ce(e, t, l), We = u, se(t), n & 4 && a !== null && a.memoizedState.isDehydrated)
          try {
            Tu(e.containerInfo);
          } catch (f) {
            ct(t, t.return, f);
          }
        cf && (cf = !1, Jg(t)), lt = !1;
        break;
      case 4:
        n = cl, cl = Gt, a = gh(), u = We, We = Ri(
          t.stateNode.containerInfo
        ), ce(e, t, l), se(t), We = u, lt && ci && (Oc = !0), lt = a, cl = n;
        break;
      case 12:
        ce(e, t, l), se(t);
        break;
      case 31:
        ce(e, t, l), se(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Uo(t, e)));
        break;
      case 13:
        ce(e, t, l), se(t), t.child.flags & 8192 && t.memoizedState !== null != (a !== null && a.memoizedState !== null) && (Jc = ze()), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Uo(t, e)));
        break;
      case 22:
        u = t.memoizedState !== null, i = a !== null && a.memoizedState !== null;
        var o = Gt, c = ut, s = cl;
        Gt = o || u, cl = s || u, ut = c || i, ce(e, t, l), ut = c, cl = s, Gt = o, se(t), n & 8192 && (e = t.stateNode, e._visibility = u ? e._visibility & -2 : e._visibility | 1, !u || a === null || i || Gt || ut || (e = i || ut, l = Gt, a = ut, Gt = u || Gt, ut = e, oa(t, 2), Gt = l, ut = a), !u && cl || or(t, u)), n & 4 && (e = t.updateQueue, e !== null && (l = e.retryQueue, l !== null && (e.retryQueue = null, Uo(t, l))));
        break;
      case 19:
        ce(e, t, l), se(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Uo(t, e)));
        break;
      case 30:
        n & 512 && (ut || a === null || Kt(a, a.return)), n = gh(), u = ci, i = (l & 335544064) === l, o = t.memoizedProps, ci = i && Vl(
          o.default,
          o.update
        ) !== "none", ce(e, t, l), se(t), i && a !== null && lt && (t.flags |= 4), ci = u, lt = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (ut || a === null || Kt(a, a.return)), a && a.stateNode !== null && (a.stateNode._fragmentFiber = t);
      default:
        ce(e, t, l), se(t);
    }
  }
  function se(t) {
    var e = t.flags;
    if (e & 2) {
      try {
        for (var l, a = t.return; a !== null; ) {
          if (Hg(a)) {
            l = a;
            break;
          }
          a = a.return;
        }
        a = null;
        for (var n = t.return; n !== null; ) {
          if (rd(n)) {
            var u = n.stateNode;
            a === null ? a = [u] : a.push(u);
          }
          if (fd(n)) break;
          n = n.return;
        }
        var i = a;
        if (l == null) throw Error(N(160));
        switch (l.tag) {
          case 27:
            var o = l.stateNode, c = of(t);
            Ec(
              t,
              c,
              o,
              i
            );
            break;
          case 5:
            var s = l.stateNode;
            l.flags & 32 && (mu(s, ""), l.flags &= -33);
            var f = of(t);
            Ec(
              t,
              f,
              s,
              i
            );
            break;
          case 3:
          case 4:
            var p = l.stateNode.containerInfo, d = of(t);
            er(
              t,
              d,
              p,
              i
            );
            break;
          default:
            throw Error(N(161));
        }
      } catch (h) {
        ct(t, t.return, h);
      }
      t.flags &= -3;
    }
    e & 4096 && (t.flags &= -4097);
  }
  function Jg(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var e = t;
        Jg(e), e.tag === 5 && e.flags & 1024 && (e = e.stateNode, wu = !0, e.reset(), wu = !1), t = t.sibling;
      }
  }
  function Ln(t, e) {
    if (e.subtreeFlags & 9270)
      for (e = e.child; e !== null; )
        Wg(e, t), e = e.sibling;
    else jg(e, !1);
  }
  function Wg(t, e) {
    var l = t.alternate;
    if (l === null) lr(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (ir = sl = !1, fp(), Ln(e, t), !sl && !Oc) {
            if (t = dl, t !== null)
              for (var a = 0; a < t.length; a += 3) {
                l = t[a];
                var n = t[a + 1];
                T0(l, t[a + 2]), l = l.ownerDocument.documentElement, l !== null && l.animate(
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
            )), ir = !0;
          }
          dl = null;
          break;
        case 5:
          Ln(e, t);
          break;
        case 4:
          a = sl, sl = !1, Ln(e, t), sl && (Oc = !0), sl = a;
          break;
        case 22:
          t.memoizedState === null && (l.memoizedState !== null ? lr(t, !1) : Ln(e, t));
          break;
        case 30:
          a = sl, n = fp(), sl = !1, Ln(e, t), sl && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          e = Ll(u, i), i = Ll(l.memoizedProps, i);
          var o = Vl(u.default, u.update);
          o === "none" ? e = !1 : (u = l.memoizedState, l.memoizedState = null, l = t.child, pe = 0, e = dd(
            t,
            l,
            e,
            i,
            o,
            u,
            !0
          ), pe !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && e ? (vu(
            t,
            t.memoizedProps.onUpdate
          ), dl = n) : n !== null && (n.push.apply(n, dl), dl = n), sl = (t.flags & 32) !== 0 ? !0 : a;
          break;
        default:
          Ln(e, t);
      }
  }
  function fl(t, e) {
    if (e.subtreeFlags & 8772)
      for (e = e.child; e !== null; )
        Gg(t, e.alternate, e), e = e.sibling;
  }
  function oa(t, e) {
    for (t = t.child; t !== null; ) {
      var l = t, a = e;
      switch (l.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          Da(4, l, l.return), oa(
            l,
            a
          );
          break;
        case 1:
          Kt(l, l.return);
          var n = l.stateNode;
          typeof n.componentWillUnmount == "function" && Ug(
            l,
            l.return,
            n
          ), oa(
            l,
            a
          );
          break;
        case 27:
          (a & 2) !== 0 && k0(
            l.stateNode,
            l.type,
            l.memoizedProps
          );
        case 5:
          Kt(l, l.return), l.tag !== 5 && l.tag !== 27 || yi(l), oa(
            l,
            a
          );
          break;
        case 6:
          yi(l);
          break;
        case 26:
          Kt(l, l.return), n = l.stateNode, l.memoizedState !== null || n === null || ut || n.parentNode.removeChild(n), oa(
            l,
            a
          );
          break;
        case 22:
          l.memoizedState === null && oa(
            l,
            a
          );
          break;
        case 30:
          Kt(l, l.return), oa(
            l,
            a
          );
          break;
        case 7:
          Kt(l, l.return);
        default:
          oa(
            l,
            a
          );
      }
      t = t.sibling;
    }
  }
  function Je(t, e, l) {
    for (l = (e.subtreeFlags & 8772) !== 0 ? l : l & -2, e = e.child; e !== null; ) {
      var a = e.alternate, n = t, u = e, i = u.flags, o = (l & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          Je(
            n,
            u,
            l
          ), Zi(4, u);
          break;
        case 1:
          if (Je(
            n,
            u,
            l
          ), a = u, n = a.stateNode, typeof n.componentDidMount == "function")
            try {
              n.componentDidMount();
            } catch (f) {
              ct(a, a.return, f);
            }
          if (a = u, n = a.updateQueue, n !== null) {
            var c = a.stateNode;
            try {
              var s = n.shared.hiddenCallbacks;
              if (s !== null)
                for (n.shared.hiddenCallbacks = null, n = 0; n < s.length; n++)
                  Xv(s[n], c);
            } catch (f) {
              ct(a, a.return, f);
            }
          }
          o && i & 64 && Rg(u), rl(u, u.return);
          break;
        case 27:
          (l & 2) !== 0 && xg(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || cp(u), Je(
            n,
            u,
            l
          ), o && a === null && i & 4 && tr(u), rl(u, u.return);
          break;
        case 6:
          cp(u);
          break;
        case 26:
          c = u.stateNode, u.memoizedState !== null || c === null || Gt || zr(
            Ri(c.ownerDocument),
            u.type,
            c
          ), Je(
            n,
            u,
            l
          ), o && a === null && i & 4 && tr(u), rl(u, u.return);
          break;
        case 12:
          Je(
            n,
            u,
            l
          );
          break;
        case 31:
          Je(
            n,
            u,
            l
          ), o && i & 4 && Zg(n, u);
          break;
        case 13:
          Je(
            n,
            u,
            l
          ), o && i & 4 && Kg(n, u);
          break;
        case 22:
          u.memoizedState === null && Je(
            n,
            u,
            l
          ), rl(u, u.return);
          break;
        case 30:
          Je(
            n,
            u,
            l
          ), rl(u, u.return);
          break;
        case 7:
          rl(u, u.return);
        default:
          Je(
            n,
            u,
            l
          );
      }
      e = e.sibling;
    }
  }
  function md(t, e) {
    var l = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (l = t.memoizedState.cachePool.pool), t = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (t = e.memoizedState.cachePool.pool), t !== l && (t != null && t.refCount++, l != null && Qi(l));
  }
  function hd(t, e) {
    t = null, e.alternate !== null && (t = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== t && (e.refCount++, t != null && Qi(t));
  }
  function Be(t, e, l, a) {
    var n = (l & 335544064) === l;
    if (e.subtreeFlags & (n ? 10262 : 10256))
      for (e = e.child; e !== null; )
        Fg(
          t,
          e,
          l,
          a
        ), e = e.sibling;
    else n && Yg(e);
  }
  function Fg(t, e, l, a) {
    var n = (l & 335544064) === l;
    n && e.alternate === null && e.return !== null && e.return.alternate !== null && Io(e);
    var u = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        Be(
          t,
          e,
          l,
          a
        ), u & 2048 && Zi(9, e);
        break;
      case 1:
        Be(
          t,
          e,
          l,
          a
        );
        break;
      case 3:
        Be(
          t,
          e,
          l,
          a
        ), n && ir && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, e.alternate !== null && (u = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== u && (e.refCount++, u != null && Qi(u)));
        break;
      case 12:
        if (u & 2048) {
          Be(
            t,
            e,
            l,
            a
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
            ct(e, e.return, s);
          }
        } else
          Be(
            t,
            e,
            l,
            a
          );
        break;
      case 31:
        Be(
          t,
          e,
          l,
          a
        );
        break;
      case 13:
        Be(
          t,
          e,
          l,
          a
        );
        break;
      case 23:
        break;
      case 22:
        i = e.stateNode, o = e.alternate, e.memoizedState !== null ? (n && o !== null && o.memoizedState === null && Io(o), i._visibility & 2 ? Be(
          t,
          e,
          l,
          a
        ) : bi(
          t,
          e
        )) : (n && o !== null && o.memoizedState !== null && Io(e), i._visibility & 2 ? Be(
          t,
          e,
          l,
          a
        ) : (i._visibility |= 2, jn(
          t,
          e,
          l,
          a,
          (e.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && md(o, e);
        break;
      case 24:
        Be(
          t,
          e,
          l,
          a
        ), u & 2048 && hd(e.alternate, e);
        break;
      case 30:
        n && (u = e.alternate, u !== null && (bl(u.child, !0), bl(e.child, !0))), Be(
          t,
          e,
          l,
          a
        );
        break;
      default:
        Be(
          t,
          e,
          l,
          a
        );
    }
  }
  function jn(t, e, l, a, n) {
    for (n = n && ((e.subtreeFlags & 10256) !== 0 || !1), e = e.child; e !== null; ) {
      var u = t, i = e, o = l, c = a, s = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          jn(
            u,
            i,
            o,
            c,
            n
          ), Zi(8, i);
          break;
        case 23:
          break;
        case 22:
          var f = i.stateNode;
          i.memoizedState !== null ? f._visibility & 2 ? jn(
            u,
            i,
            o,
            c,
            n
          ) : bi(
            u,
            i
          ) : (f._visibility |= 2, jn(
            u,
            i,
            o,
            c,
            n
          )), n && s & 2048 && md(
            i.alternate,
            i
          );
          break;
        case 24:
          jn(
            u,
            i,
            o,
            c,
            n
          ), n && s & 2048 && hd(i.alternate, i);
          break;
        default:
          jn(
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
  function bi(t, e) {
    if (e.subtreeFlags & 10256)
      for (e = e.child; e !== null; ) {
        var l = t, a = e, n = a.flags;
        switch (a.tag) {
          case 22:
            bi(l, a), n & 2048 && md(
              a.alternate,
              a
            );
            break;
          case 24:
            bi(l, a), n & 2048 && hd(a.alternate, a);
            break;
          default:
            bi(l, a);
        }
        e = e.sibling;
      }
  }
  var Pa = 8192;
  function Wa(t, e, l) {
    if (t.subtreeFlags & Pa)
      for (t = t.child; t !== null; )
        Ig(
          t,
          e,
          l
        ), t = t.sibling;
  }
  function Ig(t, e, l) {
    switch (t.tag) {
      case 26:
        Wa(
          t,
          e,
          l
        ), t.flags & Pa && (t.memoizedState !== null ? HN(
          l,
          We,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (e & 335544128) === e && xp(l, t)));
        break;
      case 5:
        Wa(
          t,
          e,
          l
        ), t.flags & Pa && (t = t.stateNode, (e & 335544128) === e && xp(l, t));
        break;
      case 3:
      case 4:
        var a = We;
        We = Ri(t.stateNode.containerInfo), Wa(
          t,
          e,
          l
        ), We = a;
        break;
      case 22:
        t.memoizedState === null && (a = t.alternate, a !== null && a.memoizedState !== null ? (a = Pa, Pa = 16777216, Wa(
          t,
          e,
          l
        ), Pa = a) : Wa(
          t,
          e,
          l
        ));
        break;
      case 30:
        if ((t.flags & Pa) !== 0 && (a = t.memoizedProps.name, a != null && a !== "auto")) {
          var n = t.stateNode;
          n.paired = null, Te === null && (Te = /* @__PURE__ */ new Map()), Te.set(a, n);
        }
        Wa(
          t,
          e,
          l
        );
        break;
      default:
        Wa(
          t,
          e,
          l
        );
    }
  }
  function Pg(t) {
    var e = t.alternate;
    if (e !== null && (t = e.child, t !== null)) {
      e.child = null;
      do
        e = t.sibling, t.sibling = null, t = e;
      while (t !== null);
    }
  }
  function ei(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var l = 0; l < e.length; l++) {
          var a = e[l];
          Xt = a, e0(
            a,
            t
          );
        }
      Pg(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        t0(t), t = t.sibling;
  }
  function t0(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        ei(t), t.flags & 2048 && Da(9, t, t.return);
        break;
      case 3:
        ei(t);
        break;
      case 12:
        ei(t);
        break;
      case 22:
        var e = t.stateNode;
        t.memoizedState !== null && e._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (e._visibility &= -3, Po(t)) : ei(t);
        break;
      default:
        ei(t);
    }
  }
  function Po(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var l = 0; l < e.length; l++) {
          var a = e[l];
          Xt = a, e0(
            a,
            t
          );
        }
      Pg(t);
    }
    for (t = t.child; t !== null; ) {
      switch (e = t, e.tag) {
        case 0:
        case 11:
        case 15:
          Da(8, e, e.return), Po(e);
          break;
        case 22:
          l = e.stateNode, l._visibility & 2 && (l._visibility &= -3, Po(e));
          break;
        default:
          Po(e);
      }
      t = t.sibling;
    }
  }
  function e0(t, e) {
    for (; Xt !== null; ) {
      var l = Xt;
      switch (l.tag) {
        case 0:
        case 11:
        case 15:
          Da(8, l, e);
          break;
        case 23:
        case 22:
          if (l.memoizedState !== null && l.memoizedState.cachePool !== null) {
            var a = l.memoizedState.cachePool.pool;
            a != null && a.refCount++;
          }
          break;
        case 24:
          Qi(l.memoizedState.cache);
      }
      if (a = l.child, a !== null) a.return = l, Xt = a;
      else
        t: for (l = t; Xt !== null; ) {
          a = Xt;
          var n = a.sibling, u = a.return;
          if (Qg(a), a === l) {
            Xt = null;
            break t;
          }
          if (n !== null) {
            n.return = u, Xt = n;
            break t;
          }
          Xt = u;
        }
    }
  }
  var BS = {
    getCacheForType: function(t) {
      var e = Jt(Ut), l = e.data.get(t);
      return l === void 0 && (l = t(), e.data.set(t, l)), l;
    },
    cacheSignal: function() {
      return Jt(Ut).controller.signal;
    }
  }, RS = typeof WeakMap == "function" ? WeakMap : Map, at = 0, ft = null, I = null, P = 0, it = 0, Se = null, ha = !1, Cu = !1, pd = !1, Xl = 0, Dt = 0, Ma = 0, on = 0, _c = 0, Ee = 0, pu = 0, Si = null, he = null, sr = !1, Jc = 0, l0 = 0, Cc = 1 / 0, Ac = null, Ta = null, _t = 0, Ie = null, pn = null, yl = 0, fr = 0, rr = null, a0 = null, cu = null, su = null, fu = null, Ni = 0, tc = null;
  function Ce() {
    return (at & 2) !== 0 && P !== 0 ? P & -P : G.T !== null ? gd() : ov();
  }
  function n0() {
    if (Ee === 0)
      if ((P & 536870912) === 0 || $) {
        var t = wo;
        wo <<= 1, (wo & 3932160) === 0 && (wo = 262144), Ee = t;
      } else Ee = 536870912;
    return t = Pt.current, t !== null && (t.flags |= 32), Ee;
  }
  function vu(t, e) {
    if (e != null) {
      var l = t.stateNode, a = l.ref;
      a === null && (a = l.ref = z0(
        Ll(t.memoizedProps, l)
      )), su === null && (su = []), su.push(e.bind(null, a));
    }
  }
  function ge(t, e, l) {
    (t === ft && (it === 2 || it === 9) || t.cancelPendingCommit !== null) && (gu(t, 0), pa(
      t,
      P,
      Ee,
      !1
    )), ji(t, l), ((at & 2) === 0 || t !== ft) && (t === ft && ((at & 2) === 0 && (on |= l), Dt === 4 && pa(
      t,
      P,
      Ee,
      !1
    )), Nl(t));
  }
  function u0(t, e, l) {
    if ((at & 6) !== 0) throw Error(N(327));
    var a = !l && (e & 127) === 0 && (e & t.expiredLanes) === 0 || Yi(t, e), n = a ? xS(t, e) : sf(t, e, !0), u = a;
    do {
      if (n === 0) {
        Cu && !a && pa(t, e, 0, !1);
        break;
      } else {
        if (l = t.current.alternate, u && !US(l)) {
          n = sf(t, e, !1), u = !1;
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
              n = Si;
              var c = o.current.memoizedState.isDehydrated;
              if (c && (gu(o, i).flags |= 256), i = sf(
                o,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (pd && !c) {
                  o.errorRecoveryDisabledLanes |= u, on |= u, n = 4;
                  break t;
                }
                u = he, he = n, u !== null && (he === null ? he = u : he.push.apply(
                  he,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          gu(t, 0), pa(t, e, 0, !0);
          break;
        }
        t: {
          switch (a = t, u = n, u) {
            case 0:
            case 1:
              throw Error(N(345));
            case 4:
              if ((e & 4194048) !== e && (e & 62914560) !== e)
                break;
            case 6:
              pa(
                a,
                e,
                Ee,
                !ha
              );
              break t;
            case 2:
              he = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(N(329));
          }
          if ((e & 62914560) === e && (n = Jc + 300 - ze(), 10 < n)) {
            if (pa(
              a,
              e,
              Ee,
              !ha
            ), Uc(a, 0, !0) !== 0) break t;
            yl = e, a.timeoutHandle = bd(
              dp.bind(
                null,
                a,
                l,
                he,
                Ac,
                sr,
                e,
                Ee,
                on,
                pu,
                ha,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          dp(
            a,
            l,
            he,
            Ac,
            sr,
            e,
            Ee,
            on,
            pu,
            ha,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    Nl(t);
  }
  function dp(t, e, l, a, n, u, i, o, c, s, f, p, d, h) {
    t.timeoutHandle = -1;
    var b = e.subtreeFlags, O = (u & 335544064) === u;
    if (p = null, (O || b & 8192 || (b & 16785408) === 16785408) && (p = {
      stylesheets: null,
      count: 0,
      imgCount: 0,
      imgBytes: 0,
      suspenseyImages: [],
      waitingForImages: !0,
      waitingForViewTransition: !1,
      unsuspend: hl
    }, Te = null, Ig(
      e,
      u,
      p
    ), O && (b = p, O = t.containerInfo, O = (O.nodeType === 9 ? O : O.ownerDocument).__reactViewTransition, O != null && (b.count++, b.waitingForViewTransition = !0, b = Ui.bind(b), O.finished.then(b, b))), b = (u & 62914560) === u ? Jc - ze() : (u & 4194048) === u ? l0 - ze() : 0, b = xN(
      p,
      b
    ), b !== null)) {
      yl = u, t.cancelPendingCommit = b(
        hp.bind(
          null,
          t,
          e,
          u,
          l,
          a,
          n,
          i,
          o,
          c,
          s,
          f,
          p,
          null,
          d,
          h
        )
      ), pa(t, u, i, !s);
      return;
    }
    hp(
      t,
      e,
      u,
      l,
      a,
      n,
      i,
      o,
      c,
      s,
      f,
      p
    );
  }
  function US(t) {
    for (var e = t; ; ) {
      var l = e.tag;
      if ((l === 0 || l === 11 || l === 15) && e.flags & 16384 && (l = e.updateQueue, l !== null && (l = l.stores, l !== null)))
        for (var a = 0; a < l.length; a++) {
          var n = l[a], u = n.getSnapshot;
          n = n.value;
          try {
            if (!Ae(u(), n)) return !1;
          } catch {
            return !1;
          }
        }
      if (l = e.child, e.subtreeFlags & 16384 && l !== null)
        l.return = e, e = l;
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
  function pa(t, e, l, a) {
    e = lv(t, e), e &= ~_c, e &= ~on, t.suspendedLanes |= e, t.pingedLanes &= ~e, a && (t.warmLanes |= e), a = t.expirationTimes;
    for (var n = e; 0 < n; ) {
      var u = 31 - _e(n), i = 1 << u;
      a[u] = -1, n &= ~i;
    }
    l !== 0 && nv(t, l, e);
  }
  function Wc() {
    return (at & 6) === 0 ? (Ki(0, !1), !1) : !0;
  }
  function vd() {
    if (I !== null) {
      if (it === 0)
        var t = I.return;
      else
        t = I, Ul = Sn = null, Pr(t), uu = null, Ci = 0, t = I;
      for (; t !== null; )
        Bg(t.alternate, t), t = t.return;
      I = null;
    }
  }
  function gu(t, e) {
    var l = t.timeoutHandle;
    return l !== -1 && (t.timeoutHandle = -1, aN(l)), l = t.cancelPendingCommit, l !== null && (t.cancelPendingCommit = null, l()), yl = 0, vd(), ft = t, I = l = Hl(t.current, null), P = e, it = 0, Se = null, ha = !1, Cu = Yi(t, e), pd = !1, pu = Ee = _c = on = Ma = Dt = 0, he = Si = null, sr = !1, Xl = lv(t, e), Yc(), l;
  }
  function i0(t, e) {
    Z = null, G.H = Nc, e === Ou || e === Xc ? (e = Lh(), it = 3) : e === Vr ? (e = Lh(), it = 4) : it = e === od ? 8 : e !== null && typeof e == "object" && typeof e.then == "function" ? 6 : 1, Se = e, I === null && (Dt = 1, wc(
      t,
      qe(e, t.current)
    ));
  }
  function o0() {
    var t = Pt.current;
    return t === null ? !0 : (P & 4194048) === P ? ae === null : (P & 62914560) === P || (P & 536870912) !== 0 ? t === ae : !1;
  }
  function c0() {
    var t = G.H;
    return G.H = Nc, t === null ? Nc : t;
  }
  function s0() {
    var t = G.A;
    return G.A = BS, t;
  }
  function Dc() {
    Dt = 4, ha || (P & 4194048) !== P && Pt.current !== null || (Cu = !0), (Ma & 134217727) === 0 && (on & 134217727) === 0 || ft === null || pa(
      ft,
      P,
      Ee,
      !1
    );
  }
  function sf(t, e, l) {
    var a = at;
    at |= 2;
    var n = c0(), u = s0();
    (ft !== t || P !== e) && (Ac = null, gu(t, e)), e = !1;
    var i = Dt;
    t: do
      try {
        if (it !== 0 && I !== null) {
          var o = I, c = Se;
          switch (it) {
            case 8:
              vd(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              Pt.current === null && (e = !0);
              var s = it;
              if (it = 0, Se = null, tu(t, o, c, s), l && Cu) {
                i = 0;
                break t;
              }
              break;
            default:
              s = it, it = 0, Se = null, tu(t, o, c, s);
          }
        }
        HS(), i = Dt;
        break;
      } catch (f) {
        i0(t, f);
      }
    while (!0);
    return e && t.shellSuspendCounter++, Ul = Sn = null, at = a, G.H = n, G.A = u, I === null && (ft = null, P = 0, Yc()), i;
  }
  function HS() {
    for (; I !== null; ) f0(I);
  }
  function xS(t, e) {
    var l = at;
    at |= 2;
    var a = c0(), n = s0();
    ft !== t || P !== e ? (Ac = null, Cc = ze() + 500, gu(t, e)) : Cu = Yi(
      t,
      e
    );
    t: do
      try {
        if (it !== 0 && I !== null) {
          e = I;
          var u = Se;
          e: switch (it) {
            case 1:
              it = 0, Se = null, tu(t, e, u, 1);
              break;
            case 2:
            case 9:
              if (qh(u)) {
                it = 0, Se = null, mp(e);
                break;
              }
              e = function() {
                it !== 2 && it !== 9 || ft !== t || (it = 7), Nl(t);
              }, u.then(e, e);
              break t;
            case 3:
              it = 7;
              break t;
            case 4:
              it = 5;
              break t;
            case 7:
              qh(u) ? (it = 0, Se = null, mp(e)) : (it = 0, Se = null, tu(t, e, u, 7));
              break;
            case 5:
              var i = null;
              switch (I.tag) {
                case 26:
                  i = I.memoizedState;
                case 5:
                case 27:
                  var o = I;
                  if (i ? U0(i) : o.stateNode.complete) {
                    it = 0, Se = null;
                    var c = o.sibling;
                    if (c !== null) I = c;
                    else {
                      var s = o.return;
                      s !== null ? (I = s, Fc(s)) : I = null;
                    }
                    break e;
                  }
              }
              it = 0, Se = null, tu(t, e, u, 5);
              break;
            case 6:
              it = 0, Se = null, tu(t, e, u, 6);
              break;
            case 8:
              vd(), Dt = 6;
              break t;
            default:
              throw Error(N(462));
          }
        }
        qS();
        break;
      } catch (f) {
        i0(t, f);
      }
    while (!0);
    return Ul = Sn = null, G.H = a, G.A = n, at = l, I !== null ? 0 : (ft = null, P = 0, Yc(), Dt);
  }
  function qS() {
    for (; I !== null && !eb(); )
      f0(I);
  }
  function f0(t) {
    var e = kg(t.alternate, t, Xl);
    t.memoizedProps = t.pendingProps, e === null ? Fc(t) : I = e;
  }
  function mp(t) {
    var e = t, l = e.alternate;
    switch (e.tag) {
      case 15:
      case 0:
        e = ep(
          l,
          e,
          e.pendingProps,
          e.type,
          void 0,
          P
        );
        break;
      case 11:
        e = ep(
          l,
          e,
          e.pendingProps,
          e.type.render,
          e.ref,
          P
        );
        break;
      case 5:
        Pr(e);
        var a = e;
        a === Vt && ($ ? (hc(a), a.tag === 5 && a.stateNode != null && (yt = a.stateNode)) : (hc(a), $ = !0));
      default:
        Bg(l, e), e = I = Rv(e, Xl), e = kg(l, e, Xl);
    }
    t.memoizedProps = t.pendingProps, e === null ? Fc(t) : I = e;
  }
  function tu(t, e, l, a) {
    Ul = Sn = null, Pr(e), uu = null, Ci = 0;
    var n = e.return;
    try {
      if (zS(
        t,
        n,
        e,
        l,
        P
      )) {
        Dt = 1, wc(
          t,
          qe(l, t.current)
        ), I = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw I = n, u;
      Dt = 1, wc(
        t,
        qe(l, t.current)
      ), I = null;
      return;
    }
    e.flags & 32768 ? ($ || a === 1 ? t = !0 : Cu || (P & 536870912) !== 0 ? t = !1 : (ha = t = !0, (a === 2 || a === 9 || a === 3 || a === 6) && (a = Pt.current, a !== null && a.tag === 13 && (a.flags |= 16384))), r0(e, t)) : Fc(e);
  }
  function Fc(t) {
    var e = t;
    do {
      if ((e.flags & 32768) !== 0) {
        r0(
          e,
          ha
        );
        return;
      }
      t = e.return;
      var l = AS(
        e.alternate,
        e,
        Xl
      );
      if (l !== null) {
        I = l;
        return;
      }
      if (e = e.sibling, e !== null) {
        I = e;
        return;
      }
      I = e = t;
    } while (e !== null);
    Dt === 0 && (Dt = 5);
  }
  function r0(t, e) {
    do {
      var l = DS(t.alternate, t);
      if (l !== null) {
        l.flags &= 32767, I = l;
        return;
      }
      if (l = t.return, l !== null && (l.flags |= 32768, l.subtreeFlags = 0, l.deletions = null), !e && (t = t.sibling, t !== null)) {
        I = t;
        return;
      }
      I = t = l;
    } while (t !== null);
    Dt = 6, I = null;
  }
  function hp(t, e, l, a, n, u, i, o, c, s, f, p) {
    t.cancelPendingCommit = null;
    do
      Ic();
    while (_t !== 0);
    if ((at & 6) !== 0) throw Error(N(327));
    if (e !== null) {
      if (e === t.current) throw Error(N(177));
      t === ft && (I = ft = null, P = 0), pn = e, Ie = t, yl = l, rr = n, a0 = a, LS(
        t,
        e,
        l,
        i,
        o,
        c,
        p
      );
    }
  }
  function LS(t, e, l, a, n, u, i) {
    var o = e.lanes | e.childLanes;
    if (fr = o, o |= Lr, rb(
      t,
      l,
      o,
      a,
      n,
      u
    ), su = null, (l & 335544064) === l ? (fu = mS(t), a = 10262) : (fu = null, a = 10256), (e.subtreeFlags & a) !== 0 || (e.flags & a) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, VS(sc, function() {
      return pr(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), zc = !1, a = (e.flags & 13878) !== 0, (e.subtreeFlags & 13878) !== 0 || a) {
      a = G.T, G.T = null, n = nt.p, nt.p = 2, u = at, at |= 4;
      try {
        MS(t, e, l);
      } finally {
        at = u, nt.p = n, G.T = a;
      }
    }
    _t = 1, zc ? cu = sN(
      i,
      t.containerInfo,
      fu,
      dr,
      mr,
      jS,
      hr,
      pr,
      YS,
      null,
      null
    ) : (dr(), mr(), hr());
  }
  function YS(t) {
    if (_t !== 0) {
      var e = Ie.onRecoverableError;
      e(t, { componentStack: null });
    }
  }
  function jS() {
    _t === 3 && (_t = 0, Wg(pn, Ie), _t = 4);
  }
  function dr() {
    if (_t === 1) {
      _t = 0;
      var t = Ie, e = pn, l = yl, a = (e.flags & 13878) !== 0;
      if ((e.subtreeFlags & 13878) !== 0 || a) {
        a = G.T, G.T = null;
        var n = nt.p;
        nt.p = 2;
        var u = at;
        at |= 4;
        try {
          ci = Oc = !1, $g(e, t, l), l = br;
          var i = Ov(t.containerInfo), o = l.focusedElem, c = l.selectionRange;
          if (i !== o && o && o.ownerDocument && zv(
            o.ownerDocument.documentElement,
            o
          )) {
            if (c !== null && qr(o)) {
              var s = c.start, f = c.end;
              if (f === void 0 && (f = s), "selectionStart" in o)
                o.selectionStart = s, o.selectionEnd = Math.min(
                  f,
                  o.value.length
                );
              else {
                var p = o.ownerDocument || document, d = p && p.defaultView || window;
                if (d.getSelection) {
                  var h = d.getSelection(), b = o.textContent.length, O = Math.min(c.start, b), k = c.end === void 0 ? O : Math.min(c.end, b);
                  !h.extend && O > k && (i = k, k = O, O = i);
                  var m = Dh(
                    o,
                    O
                  ), r = Dh(
                    o,
                    k
                  );
                  if (m && r && (h.rangeCount !== 1 || h.anchorNode !== m.node || h.anchorOffset !== m.offset || h.focusNode !== r.node || h.focusOffset !== r.offset)) {
                    var v = p.createRange();
                    v.setStart(m.node, m.offset), h.removeAllRanges(), O > k ? (h.addRange(v), h.extend(r.node, r.offset)) : (v.setEnd(r.node, r.offset), h.addRange(v));
                  }
                }
              }
            }
            for (p = [], h = o; h = h.parentNode; )
              h.nodeType === 1 && p.push({
                element: h,
                left: h.scrollLeft,
                top: h.scrollTop
              });
            for (typeof o.focus == "function" && o.focus(), o = 0; o < p.length; o++) {
              var y = p[o];
              y.element.scrollLeft = y.left, y.element.scrollTop = y.top;
            }
          }
          wu = !!yr, br = yr = null;
        } finally {
          at = u, nt.p = n, G.T = a;
        }
      }
      t.current = e, _t = 2;
    }
  }
  function mr() {
    if (_t === 2) {
      _t = 0;
      var t = Ie, e = pn, l = (e.flags & 8772) !== 0;
      if ((e.subtreeFlags & 8772) !== 0 || l) {
        l = G.T, G.T = null;
        var a = nt.p;
        nt.p = 2;
        var n = at;
        at |= 4;
        try {
          Gg(t, e.alternate, e);
        } finally {
          at = n, nt.p = a, G.T = l;
        }
      }
      _t = 3;
    }
  }
  function hr() {
    if (_t === 4 || _t === 3) {
      _t = 0;
      var t = cu;
      cu = null, lb();
      var e = Ie, l = pn, a = yl, n = a0, u = (a & 335544064) === a ? 10262 : 10256;
      if ((l.subtreeFlags & u) !== 0 || (l.flags & u) !== 0 ? _t = 5 : (_t = 0, pn = Ie = null, d0(e, e.pendingLanes)), u = e.pendingLanes, u === 0 && (Ta = null), kr(a), l = l.stateNode, Oe && typeof Oe.onCommitFiberRoot == "function")
        try {
          Oe.onCommitFiberRoot(
            Li,
            l,
            void 0,
            (l.current.flags & 128) === 128
          );
        } catch {
        }
      if (n !== null) {
        l = G.T, u = nt.p, nt.p = 2, G.T = null;
        try {
          for (var i = e.onRecoverableError, o = 0; o < n.length; o++) {
            var c = n[o];
            i(c.value, {
              componentStack: c.stack
            });
          }
        } finally {
          G.T = l, nt.p = u;
        }
      }
      if (n = su, i = fu, fu = null, n !== null && (su = null, i === null && (i = []), t !== null))
        for (c = 0; c < n.length; c++)
          l = (0, n[c])(
            i
          ), l !== void 0 && t.finished.finally(l);
      (yl & 3) !== 0 && Ic(), Nl(e), u = e.pendingLanes, (a & 261930) !== 0 && (u & 42) !== 0 ? e === tc ? Ni++ : (Ni = 0, tc = e) : (Ni = 0, tc = null), Ki(0, !1);
    }
  }
  function d0(t, e) {
    (t.pooledCacheLanes &= e) === 0 && (e = t.pooledCache, e != null && (t.pooledCache = null, Qi(e)));
  }
  function Ic() {
    return cu !== null && (cu.skipTransition(), cu = null), dr(), mr(), hr(), pr();
  }
  function pr() {
    if (_t !== 5) return !1;
    var t = Ie, e = fr;
    fr = 0;
    var l = kr(yl), a = G.T, n = nt.p;
    try {
      nt.p = 32 > l ? 32 : l, G.T = null, l = rr, rr = null;
      var u = Ie, i = yl;
      if (_t = 0, pn = Ie = null, yl = 0, (at & 6) !== 0) throw Error(N(331));
      var o = at;
      if (at |= 4, t0(u.current), Fg(
        u,
        u.current,
        i,
        l
      ), at = o, Ki(0, !1), Oe && typeof Oe.onPostCommitFiberRoot == "function")
        try {
          Oe.onPostCommitFiberRoot(Li, u);
        } catch {
        }
      return !0;
    } finally {
      nt.p = n, G.T = a, d0(t, e);
    }
  }
  function pp(t, e, l) {
    e = qe(l, e), e = $f(t.stateNode, e, 2), t = Sa(t, e, 2), t !== null && (ji(t, 2), Nl(t));
  }
  function ct(t, e, l) {
    if (t.tag === 3)
      pp(t, t, l);
    else
      for (; e !== null; ) {
        if (e.tag === 3) {
          pp(
            e,
            t,
            l
          );
          break;
        } else if (e.tag === 1) {
          var a = e.stateNode;
          if (typeof e.type.getDerivedStateFromError == "function" || typeof a.componentDidCatch == "function" && (Ta === null || !Ta.has(a))) {
            t = qe(l, t), l = _g(2), a = Sa(e, l, 2), a !== null && (Cg(
              l,
              a,
              e,
              t
            ), ji(a, 2), Nl(a));
            break;
          }
        }
        e = e.return;
      }
  }
  function ff(t, e, l) {
    var a = t.pingCache;
    if (a === null) {
      a = t.pingCache = new RS();
      var n = /* @__PURE__ */ new Set();
      a.set(e, n);
    } else
      n = a.get(e), n === void 0 && (n = /* @__PURE__ */ new Set(), a.set(e, n));
    n.has(l) || (pd = !0, n.add(l), t = GS.bind(null, t, e, l), e.then(t, t));
  }
  function GS(t, e, l) {
    var a = t.pingCache;
    a !== null && a.delete(e), t.pingedLanes |= t.suspendedLanes & l, t.warmLanes &= ~l, ft === t && (P & l) === l && ((Dt === 4 || Dt === 3 && (P & 62914560) === P && 300 > ze() - Jc) && (at & 2) === 0 ? gu(t, 0) : _c |= l, pu === P && (pu = 0)), Nl(t);
  }
  function m0(t, e) {
    e === 0 && (e = av()), t = bn(t, e), t !== null && (ji(t, e), Nl(t));
  }
  function XS(t) {
    var e = t.memoizedState, l = 0;
    e !== null && (l = e.retryLane), m0(t, l);
  }
  function QS(t, e) {
    var l = 0;
    switch (t.tag) {
      case 31:
      case 13:
        var a = t.stateNode, n = t.memoizedState;
        n !== null && (l = n.retryLane);
        break;
      case 19:
        a = t.stateNode;
        break;
      case 22:
        a = t.stateNode._retryCache;
        break;
      default:
        throw Error(N(314));
    }
    a !== null && a.delete(e), m0(t, l);
  }
  function VS(t, e) {
    return Dr(t, e);
  }
  var yu = null, Gn = null, vr = !1, Mc = !1, rf = !1, va = 0;
  function Nl(t) {
    t !== Gn && t.next === null && (Gn === null ? yu = Gn = t : Gn = Gn.next = t), Mc = !0, vr || (vr = !0, KS());
  }
  function Ki(t, e) {
    if (!rf && Mc) {
      rf = !0;
      do
        for (var l = !1, a = yu; a !== null; ) {
          if (!e)
            if (t !== 0) {
              var n = a.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = a.suspendedLanes, o = a.pingedLanes;
                u = (1 << 31 - _e(42 | t) + 1) - 1, u &= n & ~(i & ~o), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (l = !0, vp(a, u));
            } else
              u = P, u = Uc(
                a,
                a === ft ? u : 0,
                a.cancelPendingCommit !== null || a.timeoutHandle !== -1
              ), (u & 3) === 0 || Yi(a, u) || (l = !0, vp(a, u));
          a = a.next;
        }
      while (l);
      rf = !1;
    }
  }
  function ZS() {
    h0();
  }
  function h0() {
    Mc = vr = !1;
    var t = 0;
    va !== 0 && lN() && (t = va);
    for (var e = ze(), l = null, a = yu; a !== null; ) {
      var n = a.next, u = p0(a, e);
      u === 0 ? (a.next = null, l === null ? yu = n : l.next = n, n === null && (Gn = l)) : (l = a, (t !== 0 || (u & 3) !== 0) && (Mc = !0)), a = n;
    }
    _t !== 0 && _t !== 5 || Ki(t, !1), va !== 0 && (va = 0);
  }
  function p0(t, e) {
    for (var l = t.suspendedLanes, a = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - _e(u), o = 1 << i, c = n[i];
      c === -1 ? ((o & l) === 0 || (o & a) !== 0) && (n[i] = fb(o, e)) : c <= e && (t.expiredLanes |= o), u &= ~o;
    }
    if (e = ft, l = P, l = Uc(
      t,
      t === e ? l : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a = t.callbackNode, l === 0 || t === e && (it === 2 || it === 9) || t.cancelPendingCommit !== null)
      return a !== null && a !== null && Gs(a), t.callbackNode = null, t.callbackPriority = 0;
    if ((l & 3) === 0 || Yi(t, l)) {
      if (e = l & -l, e === t.callbackPriority) return e;
      switch (a !== null && Gs(a), kr(l)) {
        case 2:
        case 8:
          l = tv;
          break;
        case 32:
          l = sc;
          break;
        case 268435456:
          l = ev;
          break;
        default:
          l = sc;
      }
      return a = v0.bind(null, t), l = Dr(l, a), t.callbackPriority = e, t.callbackNode = l, e;
    }
    return a !== null && a !== null && Gs(a), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function v0(t, e) {
    if (_t !== 0 && _t !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var l = t.callbackNode;
    if (Ic() && t.callbackNode !== l)
      return null;
    var a = P;
    return a = Uc(
      t,
      t === ft ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a === 0 ? null : (u0(t, a, e), p0(t, ze()), t.callbackNode != null && t.callbackNode === l ? v0.bind(null, t) : null);
  }
  function vp(t, e) {
    if (Ic()) return null;
    u0(t, e, !0);
  }
  function KS() {
    nN(function() {
      (at & 6) !== 0 ? Dr(
        Pp,
        ZS
      ) : h0();
    });
  }
  function gd() {
    if (va === 0) {
      var t = rn;
      t === 0 && (t = No, No <<= 1, (No & 261888) === 0 && (No = 256)), va = t;
    }
    return va;
  }
  function gp(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : Go(t);
  }
  function $S(t, e, l, a, n) {
    if (e === "submit" && l && l.stateNode === n) {
      var u = gp(
        (n[be] || null).action
      ), i = a.submitter;
      i && (e = (e = i[be] || null) ? gp(e.formAction) : i.getAttribute("formAction"), e !== null && (u = e, i = null));
      var o = new xc(
        "action",
        "action",
        null,
        a,
        n
      );
      t.push({
        event: o,
        listeners: [
          {
            instance: null,
            listener: function() {
              if (a.defaultPrevented) {
                if (va !== 0) {
                  var c = new FormData(n, i);
                  Zf(
                    l,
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
                typeof u == "function" && (o.preventDefault(), c = new FormData(n, i), Zf(
                  l,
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
  for (Ho = 0; Ho < Uf.length; Ho++)
    xo = Uf[Ho], yp = xo.toLowerCase(), bp = xo[0].toUpperCase() + xo.slice(1), Pe(
      yp,
      "on" + bp
    );
  var xo, yp, bp, Ho;
  Pe(Cv, "onAnimationEnd");
  Pe(Av, "onAnimationIteration");
  Pe(Dv, "onAnimationStart");
  Pe("dblclick", "onDoubleClick");
  Pe("focusin", "onFocus");
  Pe("focusout", "onBlur");
  Pe(uS, "onTransitionRun");
  Pe(iS, "onTransitionStart");
  Pe(oS, "onTransitionCancel");
  Pe(Mv, "onTransitionEnd");
  du("onMouseEnter", ["mouseout", "mouseover"]);
  du("onMouseLeave", ["mouseout", "mouseover"]);
  du("onPointerEnter", ["pointerout", "pointerover"]);
  du("onPointerLeave", ["pointerout", "pointerover"]);
  gn(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  gn(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  gn("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  gn(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  gn(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  gn(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var Mi = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), JS = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(Mi)
  );
  function g0(t, e) {
    e = (e & 4) !== 0;
    for (var l = 0; l < t.length; l++) {
      var a = t[l], n = a.event;
      a = a.listeners;
      t: {
        var u = void 0;
        if (e)
          for (var i = a.length - 1; 0 <= i; i--) {
            var o = a[i], c = o.instance, s = o.currentTarget;
            if (o = o.listener, c !== u && n.isPropagationStopped())
              break t;
            u = o, n.currentTarget = s;
            try {
              u(n);
            } catch (f) {
              rc(f);
            }
            n.currentTarget = null, u = c;
          }
        else
          for (i = 0; i < a.length; i++) {
            if (o = a[i], c = o.instance, s = o.currentTarget, o = o.listener, c !== u && n.isPropagationStopped())
              break t;
            u = o, n.currentTarget = s;
            try {
              u(n);
            } catch (f) {
              rc(f);
            }
            n.currentTarget = null, u = c;
          }
      }
    }
  }
  function F(t, e) {
    var l = e[mh];
    l === void 0 && (l = e[mh] = /* @__PURE__ */ new Set());
    var a = t + "__bubble";
    l.has(a) || (y0(e, t, 2, !1), l.add(a));
  }
  function df(t, e, l) {
    var a = 0;
    e && (a |= 4), y0(
      l,
      t,
      a,
      e
    );
  }
  var qo = "_reactListening" + Math.random().toString(36).slice(2);
  function yd(t) {
    if (!t[qo]) {
      t[qo] = !0, sv.forEach(function(l) {
        l !== "selectionchange" && (JS.has(l) || df(l, !1, t), df(l, !0, t));
      });
      var e = t.nodeType === 9 ? t : t.ownerDocument;
      e === null || e[qo] || (e[qo] = !0, df("selectionchange", !1, e));
    }
  }
  function y0(t, e, l, a) {
    switch (G0(e)) {
      case 2:
        var n = jN;
        break;
      case 8:
        n = GN;
        break;
      default:
        n = zd;
    }
    l = n.bind(
      null,
      e,
      l,
      t
    ), n = void 0, !Mf || e !== "touchstart" && e !== "touchmove" && e !== "wheel" || (n = !0), a ? n !== void 0 ? t.addEventListener(e, l, {
      capture: !0,
      passive: n
    }) : t.addEventListener(e, l, !0) : n !== void 0 ? t.addEventListener(e, l, {
      passive: n
    }) : t.addEventListener(e, l, !1);
  }
  function mf(t, e, l, a, n) {
    var u = a;
    if ((e & 1) === 0 && (e & 2) === 0 && a !== null)
      t: for (; ; ) {
        if (a === null) return;
        var i = a.tag;
        if (i === 3 || i === 4) {
          var o = a.stateNode.containerInfo;
          if (o === n) break;
          if (i === 4)
            for (i = a.return; i !== null; ) {
              var c = i.tag;
              if ((c === 3 || c === 4) && i.stateNode.containerInfo === n)
                return;
              i = i.return;
            }
          for (; o !== null; ) {
            if (i = tn(o), i === null) return;
            if (c = i.tag, c === 5 || c === 6 || c === 26 || c === 27) {
              a = u = i;
              continue t;
            }
            o = o.parentNode;
          }
        }
        a = a.return;
      }
    gv(function() {
      var s = u, f = Rr(l), p = [];
      t: {
        var d = kv.get(t);
        if (d !== void 0) {
          var h = xc, b = t;
          switch (t) {
            case "keypress":
              if (Qo(l) === 0) break t;
            case "keydown":
            case "keyup":
              h = Ub;
              break;
            case "focusin":
              b = "focus", h = $s;
              break;
            case "focusout":
              b = "blur", h = $s;
              break;
            case "beforeblur":
            case "afterblur":
              h = $s;
              break;
            case "click":
              if (l.button === 2) break t;
            case "auxclick":
            case "dblclick":
            case "mousedown":
            case "mousemove":
            case "mouseup":
            case "mouseout":
            case "mouseover":
            case "contextmenu":
              h = Nh;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              h = Tb;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              h = Yb;
              break;
            case Cv:
            case Av:
            case Dv:
              h = Ob;
              break;
            case Mv:
              h = Gb;
              break;
            case "scroll":
            case "scrollend":
              h = Nb;
              break;
            case "wheel":
              h = Qb;
              break;
            case "copy":
            case "cut":
            case "paste":
              h = Cb;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              h = Th;
              break;
            case "submit":
              h = qb;
              break;
            case "toggle":
            case "beforetoggle":
              h = Zb;
          }
          var O = (e & 4) !== 0, k = !O && (t === "scroll" || t === "scrollend"), m = O ? d !== null ? d + "Capture" : null : d;
          O = [];
          for (var r = s, v; r !== null; ) {
            var y = r;
            if (v = y.stateNode, y = y.tag, y !== 5 && y !== 26 && y !== 27 || v === null || m === null || (y = Ti(r, m), y != null && O.push(
              ki(r, y, v)
            )), k) break;
            r = r.return;
          }
          0 < O.length && (d = new h(
            d,
            b,
            null,
            l,
            f
          ), p.push({ event: d, listeners: O }));
        }
      }
      if ((e & 7) === 0) {
        t: {
          if (h = t === "mouseover" || t === "pointerover", d = t === "mouseout" || t === "pointerout", h && l !== Df && (b = l.relatedTarget || l.fromElement) && (tn(b) || b[Eu]))
            break t;
          (d || h) && (b = f.window === f ? f : (h = f.ownerDocument) ? h.defaultView || h.parentWindow : window, d ? (h = l.relatedTarget || l.toElement, d = s, h = h ? tn(h) : null, h !== null && (k = qi(h), O = h.tag, h !== k || O !== 5 && O !== 27 && O !== 6) && (h = null)) : (d = null, h = s), d !== h && (O = Nh, y = "onMouseLeave", m = "onMouseEnter", r = "mouse", (t === "pointerout" || t === "pointerover") && (O = Th, y = "onPointerLeave", m = "onPointerEnter", r = "pointer"), k = d == null ? b : ii(d), v = h == null ? b : ii(h), b = new O(
            y,
            r + "leave",
            d,
            l,
            f
          ), b.target = k, b.relatedTarget = v, y = null, tn(f) === s && (O = new O(
            m,
            r + "enter",
            h,
            l,
            f
          ), O.target = v, O.relatedTarget = k, y = O), k = y, O = d && h ? yf(
            d,
            h,
            WS
          ) : null, d !== null && Sp(
            p,
            b,
            d,
            O,
            !1
          ), h !== null && k !== null && Sp(
            p,
            k,
            h,
            O,
            !0
          )));
        }
        t: {
          if (d = s ? ii(s) : window, h = d.nodeName && d.nodeName.toLowerCase(), h === "select" || h === "input" && d.type === "file")
            var z = _h;
          else if (Oh(d))
            if (Tv)
              z = lS;
            else {
              z = tS;
              var U = Pb;
            }
          else
            h = d.nodeName, !h || h.toLowerCase() !== "input" || d.type !== "checkbox" && d.type !== "radio" ? s && Br(s.elementType) && (z = _h) : z = eS;
          if (z && (z = z(t, s))) {
            wv(
              p,
              z,
              l,
              f
            );
            break t;
          }
          U && U(t, d, s);
        }
        switch (U = s ? ii(s) : window, t) {
          case "focusin":
            (Oh(U) || U.contentEditable === "true") && ($n = U, Bf = s, ri = null);
            break;
          case "focusout":
            ri = Bf = $n = null;
            break;
          case "mousedown":
            Rf = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            Rf = !1, Mh(p, l, f);
            break;
          case "selectionchange":
            if (nS) break;
          case "keydown":
          case "keyup":
            Mh(p, l, f);
        }
        var A;
        if (xr)
          t: {
            switch (t) {
              case "compositionstart":
                var T = "onCompositionStart";
                break t;
              case "compositionend":
                T = "onCompositionEnd";
                break t;
              case "compositionupdate":
                T = "onCompositionUpdate";
                break t;
            }
            T = void 0;
          }
        else
          Kn ? Sv(t, l) && (T = "onCompositionEnd") : t === "keydown" && l.keyCode === 229 && (T = "onCompositionStart");
        T && (bv && l.locale !== "ko" && (Kn || T !== "onCompositionStart" ? T === "onCompositionEnd" && Kn && (A = yv()) : (da = f, Ur = "value" in da ? da.value : da.textContent, Kn = !0)), U = kc(s, T), 0 < U.length && (T = new wh(
          T,
          t,
          null,
          l,
          f
        ), p.push({ event: T, listeners: U }), A ? T.data = A : (A = Nv(l), A !== null && (T.data = A)))), (A = $b ? Jb(t, l) : Wb(t, l)) && (T = kc(s, "onBeforeInput"), 0 < T.length && (U = new wh(
          "onBeforeInput",
          "beforeinput",
          null,
          l,
          f
        ), p.push({
          event: U,
          listeners: T
        }), U.data = A)), $S(
          p,
          t,
          s,
          l,
          f
        );
      }
      g0(p, e);
    });
  }
  function ki(t, e, l) {
    return {
      instance: t,
      listener: e,
      currentTarget: l
    };
  }
  function kc(t, e) {
    for (var l = e + "Capture", a = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = Ti(t, l), n != null && a.unshift(
        ki(t, n, u)
      ), n = Ti(t, e), n != null && a.push(
        ki(t, n, u)
      )), t.tag === 3) return a;
      t = t.return;
    }
    return [];
  }
  function WS(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function Sp(t, e, l, a, n) {
    for (var u = e._reactName, i = []; l !== null && l !== a; ) {
      var o = l, c = o.alternate, s = o.stateNode;
      if (o = o.tag, c !== null && c === a) break;
      o !== 5 && o !== 26 && o !== 27 || s === null || (c = s, n ? (s = Ti(l, u), s != null && i.unshift(
        ki(l, s, c)
      )) : n || (s = Ti(l, u), s != null && i.push(
        ki(l, s, c)
      ))), l = l.return;
    }
    i.length !== 0 && t.push({ event: e, listeners: i });
  }
  var FS = /\r\n?/g, IS = /\u0000|\uFFFD/g;
  function Np(t) {
    return (typeof t == "string" ? t : "" + t).replace(FS, `
`).replace(IS, "");
  }
  function b0(t, e) {
    return e = Np(e), Np(t) === e;
  }
  function ot(t, e, l, a, n, u) {
    switch (l) {
      case "children":
        if (typeof a == "string")
          e === "body" || e === "textarea" && a === "" || mu(t, a);
        else if (typeof a == "number" || typeof a == "bigint")
          e !== "body" && mu(t, "" + a);
        else return;
        break;
      case "className":
        Eo(t, "class", a);
        break;
      case "tabIndex":
        Eo(t, "tabindex", a);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        Eo(t, l, a);
        break;
      case "style":
        vv(t, a, u);
        return;
      case "data":
        if (e !== "object") {
          Eo(t, "data", a);
          break;
        }
      case "src":
      case "href":
        if (a === "" && (e !== "a" || l !== "href")) {
          t.removeAttribute(l);
          break;
        }
        if (a == null || typeof a == "function" || typeof a == "symbol" || typeof a == "boolean") {
          t.removeAttribute(l);
          break;
        }
        a = Go(a), t.setAttribute(l, a);
        break;
      case "action":
      case "formAction":
        if (typeof a == "function") {
          t.setAttribute(
            l,
            "javascript:throw new Error('A React form was unexpectedly submitted. If you called form.submit() manually, consider using form.requestSubmit() instead. If you\\'re trying to use event.stopPropagation() in a submit event handler, consider also calling event.preventDefault().')"
          );
          break;
        } else
          typeof u == "function" && (l === "formAction" ? (e !== "input" && ot(t, e, "name", n.name, n, null), ot(
            t,
            e,
            "formEncType",
            n.formEncType,
            n,
            null
          ), ot(
            t,
            e,
            "formMethod",
            n.formMethod,
            n,
            null
          ), ot(
            t,
            e,
            "formTarget",
            n.formTarget,
            n,
            null
          )) : (ot(t, e, "encType", n.encType, n, null), ot(t, e, "method", n.method, n, null), ot(t, e, "target", n.target, n, null)));
        if (a == null || typeof a == "symbol" || typeof a == "boolean") {
          t.removeAttribute(l);
          break;
        }
        a = Go(a), t.setAttribute(l, a);
        break;
      case "onClick":
        a != null && (t.onclick = hl);
        return;
      case "onScroll":
        a != null && F("scroll", t);
        return;
      case "onScrollEnd":
        a != null && F("scrollend", t);
        return;
      case "dangerouslySetInnerHTML":
        if (a != null) {
          if (typeof a != "object" || !("__html" in a))
            throw Error(N(61));
          if (l = a.__html, l != null) {
            if (n.children != null) throw Error(N(60));
            u?.__html !== l && (() => {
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
        l = Go(a), t.setAttributeNS(
          "http://www.w3.org/1999/xlink",
          "xlink:href",
          l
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
        a != null && typeof a != "function" && typeof a != "symbol" ? t.setAttribute(l, a) : t.removeAttribute(l);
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
        a && typeof a != "function" && typeof a != "symbol" ? t.setAttribute(l, "") : t.removeAttribute(l);
        break;
      case "capture":
      case "download":
        a === !0 ? t.setAttribute(l, "") : a !== !1 && a != null && typeof a != "function" && typeof a != "symbol" ? t.setAttribute(l, a) : t.removeAttribute(l);
        break;
      case "cols":
      case "rows":
      case "size":
      case "span":
        a != null && typeof a != "function" && typeof a != "symbol" && !isNaN(a) && 1 <= a ? t.setAttribute(l, a) : t.removeAttribute(l);
        break;
      case "rowSpan":
      case "start":
        a == null || typeof a == "function" || typeof a == "symbol" || isNaN(a) ? t.removeAttribute(l) : t.setAttribute(l, a);
        break;
      case "popover":
        F("beforetoggle", t), F("toggle", t), jo(t, "popover", a);
        break;
      case "xlinkActuate":
        kl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          a
        );
        break;
      case "xlinkArcrole":
        kl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          a
        );
        break;
      case "xlinkRole":
        kl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          a
        );
        break;
      case "xlinkShow":
        kl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          a
        );
        break;
      case "xlinkTitle":
        kl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          a
        );
        break;
      case "xlinkType":
        kl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          a
        );
        break;
      case "xmlBase":
        kl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          a
        );
        break;
      case "xmlLang":
        kl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          a
        );
        break;
      case "xmlSpace":
        kl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          a
        );
        break;
      case "is":
        jo(t, "is", a);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < l.length) || l[0] !== "o" && l[0] !== "O" || l[1] !== "n" && l[1] !== "N")
          l = bb.get(l) || l, jo(t, l, a);
        else return;
    }
    lt = !0;
  }
  function gr(t, e, l, a, n, u) {
    switch (l) {
      case "style":
        vv(t, a, u);
        return;
      case "dangerouslySetInnerHTML":
        if (a != null) {
          if (typeof a != "object" || !("__html" in a))
            throw Error(N(61));
          if (l = a.__html, l != null) {
            if (n.children != null) throw Error(N(60));
            u?.__html !== l && (() => {
              throw Error("This page makes no HTML from text.");
            })();
          }
        }
        break;
      case "children":
        if (typeof a == "string") mu(t, a);
        else if (typeof a == "number" || typeof a == "bigint")
          mu(t, "" + a);
        else return;
        break;
      case "onScroll":
        a != null && F("scroll", t);
        return;
      case "onScrollEnd":
        a != null && F("scrollend", t);
        return;
      case "onClick":
        a != null && (t.onclick = hl);
        return;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "ref":
        return;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!fv.hasOwnProperty(l))
          t: {
            if (l[0] === "o" && l[1] === "n" && (n = l.endsWith("Capture"), u = l.slice(2, n ? l.length - 7 : void 0), e = t[be] || null, e = e != null ? e[l] : null, typeof e == "function" && t.removeEventListener(u, e, n), typeof a == "function")) {
              typeof e != "function" && e !== null && (l in t ? t[l] = null : t.hasAttribute(l) && t.removeAttribute(l)), t.addEventListener(u, a, n);
              break t;
            }
            lt = !0, l in t ? t[l] = a : a === !0 ? t.setAttribute(l, "") : jo(t, l, a);
          }
        return;
    }
    lt = !0;
  }
  function It(t, e, l) {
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
        F("error", t), F("load", t);
        var a = !1, n = !1, u;
        for (u in l)
          if (l.hasOwnProperty(u)) {
            var i = l[u];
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
                  throw Error(N(137, e));
                default:
                  ot(t, e, u, i, l, null);
              }
          }
        n && ot(t, e, "srcSet", l.srcSet, l, null), a && ot(t, e, "src", l.src, l, null);
        return;
      case "input":
        F("invalid", t);
        var o = u = i = n = null, c = null, s = null;
        for (a in l)
          if (l.hasOwnProperty(a)) {
            var f = l[a];
            if (f != null)
              switch (a) {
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
                    throw Error(N(137, e));
                  break;
                default:
                  ot(t, e, a, f, l, null);
              }
          }
        mv(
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
        F("invalid", t), a = i = u = null;
        for (n in l)
          if (l.hasOwnProperty(n) && (o = l[n], o != null))
            switch (n) {
              case "value":
                u = o;
                break;
              case "defaultValue":
                i = o;
                break;
              case "multiple":
                a = o;
              default:
                ot(t, e, n, o, l, null);
            }
        e = u, l = i, t.multiple = !!a, e != null ? lu(t, !!a, e, !1) : l != null && lu(t, !!a, l, !0);
        return;
      case "textarea":
        F("invalid", t), u = n = a = null;
        for (i in l)
          if (l.hasOwnProperty(i) && (o = l[i], o != null))
            switch (i) {
              case "value":
                a = o;
                break;
              case "defaultValue":
                n = o;
                break;
              case "children":
                u = o;
                break;
              case "dangerouslySetInnerHTML":
                if (o != null) throw Error(N(91));
                break;
              default:
                ot(t, e, i, o, l, null);
            }
        pv(t, a, n, u);
        return;
      case "option":
        for (c in l)
          l.hasOwnProperty(c) && (a = l[c], a != null) && (c === "selected" ? t.selected = a && typeof a != "function" && typeof a != "symbol" : ot(t, e, c, a, l, null));
        return;
      case "dialog":
        F("beforetoggle", t), F("toggle", t), F("cancel", t), F("close", t);
        break;
      case "iframe":
      case "object":
        F("load", t);
        break;
      case "video":
      case "audio":
        for (a = 0; a < Mi.length; a++)
          F(Mi[a], t);
        break;
      case "image":
        F("error", t), F("load", t);
        break;
      case "details":
        F("toggle", t);
        break;
      case "embed":
      case "source":
      case "link":
        F("error", t), F("load", t);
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
        for (s in l)
          if (l.hasOwnProperty(s) && (a = l[s], a != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                throw Error(N(137, e));
              default:
                ot(t, e, s, a, l, null);
            }
        return;
      default:
        if (Br(e)) {
          for (f in l)
            l.hasOwnProperty(f) && (a = l[f], a !== void 0 && gr(
              t,
              e,
              f,
              a,
              l,
              void 0
            ));
          return;
        }
    }
    for (o in l)
      l.hasOwnProperty(o) && (a = l[o], a != null && ot(t, e, o, a, l, null));
  }
  var PS = {};
  function tN(t, e, l, a) {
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
        for (h in l) {
          var p = l[h];
          if (l.hasOwnProperty(h) && p != null)
            switch (h) {
              case "checked":
                break;
              case "value":
                break;
              case "defaultValue":
                c = p;
              default:
                a.hasOwnProperty(h) || ot(t, e, h, null, a, p);
            }
        }
        for (var d in a) {
          var h = a[d];
          if (p = l[d], a.hasOwnProperty(d) && (h != null || p != null))
            switch (d) {
              case "type":
                h !== p && (lt = !0), u = h;
                break;
              case "name":
                h !== p && (lt = !0), n = h;
                break;
              case "checked":
                h !== p && (lt = !0), s = h;
                break;
              case "defaultChecked":
                h !== p && (lt = !0), f = h;
                break;
              case "value":
                h !== p && (lt = !0), i = h;
                break;
              case "defaultValue":
                h !== p && (lt = !0), o = h;
                break;
              case "children":
              case "dangerouslySetInnerHTML":
                if (h != null)
                  throw Error(N(137, e));
                break;
              default:
                h !== p && ot(
                  t,
                  e,
                  d,
                  h,
                  a,
                  p
                );
            }
        }
        Af(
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
        h = i = o = d = null;
        for (u in l)
          if (c = l[u], l.hasOwnProperty(u) && c != null)
            switch (u) {
              case "value":
                break;
              case "multiple":
                h = c;
              default:
                a.hasOwnProperty(u) || ot(
                  t,
                  e,
                  u,
                  null,
                  a,
                  c
                );
            }
        for (n in a)
          if (u = a[n], c = l[n], a.hasOwnProperty(n) && (u != null || c != null))
            switch (n) {
              case "value":
                u !== c && (lt = !0), d = u;
                break;
              case "defaultValue":
                u !== c && (lt = !0), o = u;
                break;
              case "multiple":
                u !== c && (lt = !0), i = u;
              default:
                u !== c && ot(
                  t,
                  e,
                  n,
                  u,
                  a,
                  c
                );
            }
        e = o, l = i, a = h, d != null ? lu(t, !!l, d, !1) : !!a != !!l && (e != null ? lu(t, !!l, e, !0) : lu(t, !!l, l ? [] : "", !1));
        return;
      case "textarea":
        h = d = null;
        for (o in l)
          if (n = l[o], l.hasOwnProperty(o) && n != null && !a.hasOwnProperty(o))
            switch (o) {
              case "value":
                break;
              case "children":
                break;
              default:
                ot(t, e, o, null, a, n);
            }
        for (i in a)
          if (n = a[i], u = l[i], a.hasOwnProperty(i) && (n != null || u != null))
            switch (i) {
              case "value":
                n !== u && (lt = !0), d = n;
                break;
              case "defaultValue":
                n !== u && (lt = !0), h = n;
                break;
              case "children":
                break;
              case "dangerouslySetInnerHTML":
                if (n != null) throw Error(N(91));
                break;
              default:
                n !== u && ot(t, e, i, n, a, u);
            }
        hv(t, d, h);
        return;
      case "option":
        for (var b in l)
          d = l[b], l.hasOwnProperty(b) && d != null && !a.hasOwnProperty(b) && (b === "selected" ? t.selected = !1 : ot(
            t,
            e,
            b,
            null,
            a,
            d
          ));
        for (c in a)
          d = a[c], h = l[c], a.hasOwnProperty(c) && d !== h && (d != null || h != null) && (c === "selected" ? (d !== h && (lt = !0), t.selected = d && typeof d != "function" && typeof d != "symbol") : ot(
            t,
            e,
            c,
            d,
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
        for (var O in l)
          d = l[O], l.hasOwnProperty(O) && d != null && !a.hasOwnProperty(O) && ot(t, e, O, null, a, d);
        for (s in a)
          if (d = a[s], h = l[s], a.hasOwnProperty(s) && d !== h && (d != null || h != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                if (d != null)
                  throw Error(N(137, e));
                break;
              default:
                ot(
                  t,
                  e,
                  s,
                  d,
                  a,
                  h
                );
            }
        return;
      default:
        if (Br(e)) {
          for (var k in l)
            d = l[k], l.hasOwnProperty(k) && d !== void 0 && !a.hasOwnProperty(k) && gr(
              t,
              e,
              k,
              void 0,
              a,
              d
            );
          for (f in a)
            d = a[f], h = l[f], !a.hasOwnProperty(f) || d === h || d === void 0 && h === void 0 || gr(
              t,
              e,
              f,
              d,
              a,
              h
            );
          return;
        }
    }
    for (var m in l)
      d = l[m], l.hasOwnProperty(m) && d != null && !a.hasOwnProperty(m) && ot(t, e, m, null, a, d);
    for (p in a)
      d = a[p], h = l[p], !a.hasOwnProperty(p) || d === h || d == null && h == null || ot(t, e, p, d, a, h);
  }
  function wp(t) {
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
  function eN() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, e = 0, l = performance.getEntriesByType("resource"), a = 0; a < l.length; a++) {
        var n = l[a], u = n.transferSize, i = n.initiatorType, o = n.duration;
        if (u && o && wp(i)) {
          for (i = 0, o = n.responseEnd, a += 1; a < l.length; a++) {
            var c = l[a], s = c.startTime;
            if (s > o) break;
            var f = c.transferSize, p = c.initiatorType;
            f && wp(p) && (c = c.responseEnd, i += f * (c < o ? 1 : (o - s) / (c - s)));
          }
          if (--a, e += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return e / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var yr = null, br = null;
  function Bi(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function Tp(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function S0(t, e) {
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
  function N0(t, e, l, a) {
    return l = Bi(
      l
    ).createElement(t), l[$t] = a, l[be] = e, It(l, t, e), Qt(l), l;
  }
  function Sr(t, e) {
    return t === "textarea" || t === "noscript" || typeof e.children == "string" || typeof e.children == "number" || typeof e.children == "bigint" || typeof e.dangerouslySetInnerHTML == "object" && e.dangerouslySetInnerHTML !== null && e.dangerouslySetInnerHTML.__html != null;
  }
  var hf = null;
  function lN() {
    var t = window.event;
    return t && t.type === "popstate" ? t === hf ? !1 : (hf = t, !0) : (hf = null, !1);
  }
  var bd = typeof setTimeout == "function" ? setTimeout : void 0, aN = typeof clearTimeout == "function" ? clearTimeout : void 0, Ep = typeof Promise == "function" ? Promise : void 0, zp = typeof requestAnimationFrame == "function" ? requestAnimationFrame : bd, nN = typeof queueMicrotask == "function" ? queueMicrotask : typeof Ep < "u" ? function(t) {
    return Ep.resolve(null).then(t).catch(uN);
  } : bd;
  function uN(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function Ba(t) {
    return t === "head";
  }
  function Op(t, e) {
    var l = e, a = 0;
    do {
      var n = l.nextSibling;
      if (t.removeChild(l), n && n.nodeType === 8)
        if (l = n.data, l === "/$" || l === "/&") {
          if (a === 0) {
            t.removeChild(n), Tu(e);
            return;
          }
          a--;
        } else if (l === "$" || l === "$?" || l === "$~" || l === "$!" || l === "&")
          a++;
        else if (l === "html")
          vf(
            t.ownerDocument.documentElement
          );
        else if (l === "head") {
          l = t.ownerDocument.head, vf(l);
          for (var u = l.firstChild; u; ) {
            var i = u.nextSibling, o = u.nodeName;
            u[Gi] || o === "SCRIPT" || o === "STYLE" || o === "LINK" && u.rel.toLowerCase() === "stylesheet" || l.removeChild(u), u = i;
          }
        } else
          l === "body" && vf(t.ownerDocument.body);
      l = n;
    } while (l);
    Tu(e);
  }
  function _p(t, e) {
    var l = t;
    t = 0;
    do {
      var a = l.nextSibling;
      if (l.nodeType === 1 ? e ? (l._stashedDisplay = l.style.display, l.style.display = "none") : (l.style.display = l._stashedDisplay || "", l.getAttribute("style") === "" && l.removeAttribute("style")) : l.nodeType === 3 && (e ? (l._stashedText = l.nodeValue, l.nodeValue = "") : l.nodeValue = l._stashedText || ""), a && a.nodeType === 8)
        if (l = a.data, l === "/$") {
          if (t === 0) break;
          t--;
        } else
          l !== "$" && l !== "$?" && l !== "$~" && l !== "$!" || t++;
      l = a;
    } while (l);
  }
  function w0(t, e, l) {
    if (e = CSS.escape(e) !== e ? "r-" + btoa(e).replace(/=/g, "") : e, t.style.viewTransitionName = e, l != null && (t.style.viewTransitionClass = l), l = getComputedStyle(t), l.display === "inline") {
      if (e = t.getClientRects(), e.length === 1) var a = 1;
      else
        for (var n = a = 0; n < e.length; n++) {
          var u = e[n];
          0 < u.width && 0 < u.height && a++;
        }
      a === 1 && (t = t.style, t.display = e.length === 1 ? "inline-block" : "block", t.marginTop = "-" + l.paddingTop, t.marginBottom = "-" + l.paddingBottom);
    }
  }
  function T0(t, e) {
    t = t.style, e = e.style;
    var l = e != null ? e.hasOwnProperty("viewTransitionName") ? e.viewTransitionName : e.hasOwnProperty("view-transition-name") ? e["view-transition-name"] : null : null;
    t.viewTransitionName = l == null || typeof l == "boolean" ? "" : ("" + l).trim(), l = e != null ? e.hasOwnProperty("viewTransitionClass") ? e.viewTransitionClass : e.hasOwnProperty("view-transition-class") ? e["view-transition-class"] : null : null, t.viewTransitionClass = l == null || typeof l == "boolean" ? "" : ("" + l).trim(), t.display === "inline-block" && (e == null ? t.display = t.margin = "" : (l = e.display, t.display = l == null || typeof l == "boolean" ? "" : l, l = e.margin, l != null ? t.margin = l : (l = e.hasOwnProperty("marginTop") ? e.marginTop : e["margin-top"], t.marginTop = l == null || typeof l == "boolean" ? "" : l, e = e.hasOwnProperty("marginBottom") ? e.marginBottom : e["margin-bottom"], t.marginBottom = e == null || typeof e == "boolean" ? "" : e)));
  }
  function E0(t, e, l) {
    return l = l.ownerDocument.defaultView, {
      rect: t,
      abs: e.position === "absolute" || e.position === "fixed",
      clip: e.clipPath !== "none" || e.overflow !== "visible" || e.filter !== "none" || e.mask !== "none" || e.mask !== "none" || e.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= l.innerHeight && t.left <= l.innerWidth
    };
  }
  function Nr(t) {
    var e = t.getBoundingClientRect(), l = getComputedStyle(t);
    return E0(e, l, t);
  }
  function iN(t) {
    var e = t.getBoundingClientRect();
    e = new DOMRect(
      e.x + 2e4,
      e.y + 2e4,
      e.width,
      e.height
    );
    var l = getComputedStyle(t);
    return E0(e, l, t);
  }
  function oN(t) {
    return t.documentElement.clientHeight;
  }
  function cN(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function sN(t, e, l, a, n, u, i, o, c) {
    var s = e.nodeType === 9 ? e : e.ownerDocument;
    try {
      var f = s.startViewTransition({
        update: function() {
          var d = s.defaultView, h = d.navigation && d.navigation.transition, b = s.fonts.status;
          a();
          var O = [];
          if (b === "loaded" && (oN(s), s.fonts.status === "loading" && O.push(s.fonts.ready)), b = O.length, t !== null)
            for (var k = t.suspenseyImages, m = 0, r = 0; r < k.length; r++) {
              var v = k[r];
              if (!v.complete) {
                var y = v.getBoundingClientRect();
                if (0 < y.bottom && 0 < y.right && y.top < d.innerHeight && y.left < d.innerWidth) {
                  if (m += H0(v), m > ac) {
                    O.length = b;
                    break;
                  }
                  v = new Promise(
                    cN.bind(v)
                  ), O.push(v);
                }
              }
            }
          if (0 < O.length)
            return d = Promise.race([
              Promise.all(O),
              new Promise(function(z) {
                return setTimeout(z, 500);
              })
            ]).then(n, n), (h ? Promise.allSettled([h.finished, d]) : d).then(u, u);
          if (n(), h)
            return h.finished.then(
              u,
              u
            );
          u();
        },
        types: l
      });
      s.__reactViewTransition = f;
      var p = [];
      return f.ready.then(
        function() {
          for (var d = s.documentElement.getAnimations({
            subtree: !0
          }), h = 0; h < d.length; h++) {
            var b = d[h], O = b.effect, k = O.pseudoElement;
            if (k != null && k.startsWith("::view-transition")) {
              p.push(b), b = O.getKeyframes();
              for (var m = k = void 0, r = !0, v = 0; v < b.length; v++) {
                var y = b[v], z = y.width;
                if (k === void 0) k = z;
                else if (k !== z) {
                  r = !1;
                  break;
                }
                if (z = y.height, m === void 0) m = z;
                else if (m !== z) {
                  r = !1;
                  break;
                }
                delete y.width, delete y.height, y.transform === "none" && delete y.transform;
              }
              r && k !== void 0 && m !== void 0 && (O.setKeyframes(b), r = getComputedStyle(
                O.target,
                O.pseudoElement
              ), r.width !== k || r.height !== m) && (r = b[0], r.width = k, r.height = m, r = b[b.length - 1], r.width = k, r.height = m, O.setKeyframes(b));
            }
          }
          i();
        },
        function(d) {
          s.__reactViewTransition === f && (s.__reactViewTransition = null);
          try {
            typeof d == "object" && d !== null && d.name === "InvalidStateError" && (d.message === "View transition was skipped because document visibility state is hidden." || d.message === "Skipping view transition because document visibility state has become hidden." || d.message === "Skipping view transition because viewport size changed." || d.message === "Transition was aborted because of invalid state") && (d = null), d !== null && c(d);
          } finally {
            a(), n(), i();
          }
        }
      ), f.finished.finally(function() {
        for (var d = 0; d < p.length; d++)
          p[d].cancel();
        s.__reactViewTransition === f && (s.__reactViewTransition = null), o();
      }), f;
    } catch {
      return a(), n(), i(), null;
    }
  }
  function en(t, e) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + e + ")";
  }
  en.prototype.animate = function(t, e) {
    return e = typeof e == "number" ? { duration: e } : rt({}, e), e.pseudoElement = this._selector, this._scope.animate(t, e);
  };
  en.prototype.getAnimations = function() {
    for (var t = this._scope, e = this._selector, l = t.getAnimations({ subtree: !0 }), a = [], n = 0; n < l.length; n++) {
      var u = l[n].effect;
      u !== null && u.target === t && u.pseudoElement === e && a.push(l[n]);
    }
    return a;
  };
  en.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function z0(t) {
    return {
      name: t,
      group: new en("group", t),
      imagePair: new en("image-pair", t),
      old: new en("old", t),
      new: new en("new", t)
    };
  }
  function De(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  De.prototype.addEventListener = function(t, e, l) {
    var a = null, n = null;
    if (!(l != null && typeof l != "boolean" && (a = l.signal || null, a !== null && a.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (O0(u, t, e, l) === -1) {
        var i = this, o = e;
        l != null && typeof l != "boolean" && l.once === !0 && (o = function(c) {
          i.removeEventListener(
            t,
            e,
            l
          ), typeof e == "function" ? e.call(this, c) : e.handleEvent(c);
        }), a !== null && (n = i.removeEventListener.bind(
          i,
          t,
          e,
          l
        ), a.addEventListener("abort", n, { once: !0 }), n = a.removeEventListener.bind(a, "abort", n)), a = bu(l), u.push({
          type: t,
          listener: e,
          optionsOrUseCapture: l,
          attachedListener: o,
          cleanup: n
        }), ye(
          this._fragmentFiber.child,
          !1,
          fN,
          t,
          o,
          a
        );
      }
      this._eventListeners = u;
    }
  };
  function fN(t, e, l, a) {
    return qt(t).addEventListener(
      e,
      l,
      a
    ), !1;
  }
  De.prototype.removeEventListener = function(t, e, l) {
    var a = this._eventListeners;
    if (a !== null && (e = O0(
      a,
      t,
      e,
      l
    ), e !== -1)) {
      var n = a[e];
      l = n.attachedListener;
      var u = n.cleanup;
      n = bu(n.optionsOrUseCapture), ye(
        this._fragmentFiber.child,
        !1,
        rN,
        t,
        l,
        n
      ), a.splice(e, 1), u !== null && u();
    }
  };
  function rN(t, e, l, a) {
    return qt(t).removeEventListener(
      e,
      l,
      a
    ), !1;
  }
  function bu(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function Cp(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function O0(t, e, l, a) {
    if (t.length === 0) return -1;
    a = Cp(a);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === e && u.listener === l && Cp(u.optionsOrUseCapture) === a)
        return n;
    }
    return -1;
  }
  De.prototype.dispatchEvent = function(t) {
    var e = vn(
      this._fragmentFiber
    );
    if (e === null) return !0;
    e = qt(e);
    var l = this._eventListeners;
    if (l !== null && 0 < l.length || !t.bubbles) {
      var a = e.nodeType === 9 ? e.createComment("") : document.createTextNode("");
      if (l)
        for (var n = 0; n < l.length; n++) {
          var u = l[n];
          a.addEventListener(
            u.type,
            u.attachedListener,
            bu(u.optionsOrUseCapture)
          );
        }
      if (e.appendChild(a), t = a.dispatchEvent(t), l)
        for (n = 0; n < l.length; n++)
          u = l[n], a.removeEventListener(
            u.type,
            u.attachedListener,
            bu(u.optionsOrUseCapture)
          );
      return e.removeChild(a), t;
    }
    return e.dispatchEvent(t);
  };
  De.prototype.focus = function(t) {
    ye(
      this._fragmentFiber.child,
      !0,
      _0,
      t,
      void 0,
      void 0
    );
  };
  function _0(t, e) {
    return t.tag === 6 ? !1 : (t = qt(t), TN(t, e));
  }
  De.prototype.focusLast = function(t) {
    var e = [];
    ye(
      this._fragmentFiber.child,
      !0,
      Sd,
      e,
      void 0,
      void 0
    );
    for (var l = e.length - 1; 0 <= l && !_0(e[l], t); l--) ;
  };
  function Sd(t, e) {
    return e.push(t), !1;
  }
  De.prototype.blur = function() {
    var t = vn(
      this._fragmentFiber
    );
    t !== null && (t = qt(t), t = Bi(t).activeElement, t !== null && ye(
      this._fragmentFiber.child,
      !1,
      dN,
      t,
      void 0,
      void 0
    ));
  };
  function dN(t, e) {
    return t.tag === 6 ? !1 : (t = qt(t), t === e || t.contains(e) ? (e.blur(), !0) : !1);
  }
  De.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), ye(
      this._fragmentFiber.child,
      !1,
      mN,
      t,
      void 0,
      void 0
    );
  };
  function mN(t, e) {
    return t.tag === 6 || (t = qt(t), e.observe(t)), !1;
  }
  De.prototype.unobserveUsing = function(t) {
    var e = this._observers;
    if (e !== null && e.has(t)) {
      e.delete(t), ye(
        this._fragmentFiber.child,
        !1,
        hN,
        t,
        void 0,
        void 0
      );
      for (var l = e = 0; l < Fe.length; l++) {
        var a = Fe[l];
        a.fragmentInstance === this && a.observer === t ? t.unobserve(a.instance) : Fe[e++] = a;
      }
      Fe.length = e;
    }
  };
  function hN(t, e) {
    return t.tag === 6 || (t = qt(t), e.unobserve(t)), !1;
  }
  var Fe = [], pf = !1;
  function pN(t, e, l) {
    Fe.push({
      fragmentInstance: t,
      observer: e,
      instance: l
    }), pf || (pf = !0, EN(function() {
      pf = !1;
      var a = Fe;
      Fe = [];
      for (var n = 0; n < a.length; n++) {
        var u = a[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  De.prototype.getClientRects = function() {
    var t = [];
    return ye(
      this._fragmentFiber.child,
      !1,
      vN,
      t,
      void 0,
      void 0
    ), t;
  };
  function vN(t, e) {
    if (t.tag === 6) {
      t = t.stateNode;
      var l = t.ownerDocument.createRange();
      l.selectNodeContents(t), e.push.apply(e, l.getClientRects());
    } else
      t = qt(t), e.push.apply(e, t.getClientRects());
    return !1;
  }
  De.prototype.getRootNode = function(t) {
    var e = vn(
      this._fragmentFiber
    );
    return e === null ? this : qt(e).getRootNode(t);
  };
  De.prototype.compareDocumentPosition = function(t) {
    var e = vn(
      this._fragmentFiber
    );
    if (e === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var l = [];
    ye(
      this._fragmentFiber.child,
      !1,
      Sd,
      l,
      void 0,
      void 0
    );
    var a = qt(e);
    if (l.length === 0) {
      if (l = a, oh(this._fragmentFiber)) {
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
        e != null && (l = e);
      }
      e = this._fragmentFiber;
      var n = a = l.compareDocumentPosition(t);
      return l === t ? n = Node.DOCUMENT_POSITION_CONTAINS : a & Node.DOCUMENT_POSITION_CONTAINED_BY && (l = Jp(e)[1], l === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = qt(l).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    e = qt(l[0]), n = qt(l[l.length - 1]);
    var u = oh(this._fragmentFiber) ? e.parentElement : a;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    a = u.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = e.compareDocumentPosition(t), o = n.compareDocumentPosition(t), c = i & Node.DOCUMENT_POSITION_CONTAINED_BY || o & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return o = a && u && i & Node.DOCUMENT_POSITION_FOLLOWING && o & Node.DOCUMENT_POSITION_PRECEDING, e = a && e === t || u && n === t || c || o ? Node.DOCUMENT_POSITION_CONTAINED_BY : !a && e === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, e & Node.DOCUMENT_POSITION_DISCONNECTED || e & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || gN(
      e,
      this._fragmentFiber,
      l[0],
      l[l.length - 1],
      t
    ) ? e : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function gN(t, e, l, a, n) {
    var u = tn(n);
    if (t & Node.DOCUMENT_POSITION_CONTAINED_BY) {
      if (l = !!u)
        t: {
          for (; u !== null; ) {
            if (u.tag === 7 && (u === e || u.alternate === e)) {
              l = !0;
              break t;
            }
            u = u.return;
          }
          l = !1;
        }
      return l;
    }
    if (t & Node.DOCUMENT_POSITION_CONTAINS) {
      if (u === null)
        return u = n.ownerDocument, n === u || n === u.documentElement || n === u.body;
      t: {
        for (u = e, e = vn(e); u !== null; ) {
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
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((e = !!u) && !(e = u === l) && (e = yf(
      l,
      u,
      ch
    ), e === null ? e = !1 : (ye(
      e,
      !0,
      K1,
      u,
      l
    ), u = Xn, Xn = null, e = u !== null)), e) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((e = !!u) && !(e = u === a) && (e = yf(
      a,
      u,
      ch
    ), e === null ? e = !1 : (ye(
      e,
      !0,
      $1,
      u,
      a
    ), u = Xn, gf = Xn = null, e = u !== null)), e) : !1;
  }
  function Ap(t, e) {
    var l = t.ownerDocument.createRange();
    l.selectNodeContents(t), t = l.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      e ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  De.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(N(566));
    var e = [];
    ye(
      this._fragmentFiber.child,
      !1,
      Sd,
      e,
      void 0,
      void 0
    );
    var l = t !== !1;
    if (e.length === 0) {
      var a = Jp(
        this._fragmentFiber
      );
      if (a = l ? a[1] || a[0] || vn(this._fragmentFiber) : a[0] || a[1], a === null) return;
      if (a.tag === 6) {
        t = qt(a), Ap(t, l);
        return;
      }
      if (a = qt(a), a.nodeType !== 9) {
        if (a.nodeType === 11) {
          l = "host" in a ? a.host : null, l !== null && l.scrollIntoView(t);
          return;
        }
        a.scrollIntoView(t);
      }
    }
    for (a = l ? e.length - 1 : 0; a !== (l ? -1 : e.length); ) {
      var n = e[a];
      n.tag === 6 ? (n = qt(n), Ap(n, l)) : qt(n).scrollIntoView(t), a += l ? -1 : 1;
    }
  };
  function yN(t, e) {
    return t = qt(t), C0(t, e), !1;
  }
  function C0(t, e) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(e);
  }
  function A0(t, e) {
    var l = e._eventListeners;
    if (l !== null)
      for (var a = 0; a < l.length; a++) {
        var n = l[a];
        t.addEventListener(
          n.type,
          n.attachedListener,
          bu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (l = e._observers, l !== null && l.forEach(function(u) {
      for (var i = 0, o = 0; o < Fe.length; o++) {
        var c = Fe[o];
        (c.fragmentInstance !== e || c.observer !== u || c.instance !== t) && (Fe[i++] = c);
      }
      Fe.length = i, u.observe(t);
    }), C0(t, e));
  }
  function bN(t, e) {
    var l = e._eventListeners;
    if (l !== null)
      for (var a = 0; a < l.length; a++) {
        var n = l[a];
        t.removeEventListener(
          n.type,
          n.attachedListener,
          bu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (l = e._observers, l !== null && l.forEach(function(u) {
      typeof u.rootMargin == "string" ? pN(
        e,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(e));
  }
  function wr(t) {
    var e = t.firstChild;
    for (e && e.nodeType === 10 && (e = e.nextSibling); e; ) {
      var l = e;
      switch (e = e.nextSibling, l.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          wr(l), Hc(l);
          continue;
        case "SCRIPT":
        case "STYLE":
          continue;
        case "LINK":
          if (l.rel.toLowerCase() === "stylesheet") continue;
      }
      t.removeChild(l);
    }
  }
  function SN(t, e, l, a) {
    for (; t.nodeType === 1; ) {
      var n = l;
      if (t.nodeName.toLowerCase() !== e.toLowerCase()) {
        if (!a && (t.nodeName !== "INPUT" || t.type !== "hidden"))
          break;
      } else if (a) {
        if (!t[Gi])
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
      if (t = Ye(t.nextSibling), t === null) break;
    }
    return null;
  }
  function NN(t, e, l) {
    if (e === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !l || (t = Ye(t.nextSibling), t === null)) return null;
    return t;
  }
  function D0(t, e) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = Ye(t.nextSibling), t === null)) return null;
    return t;
  }
  function Tr(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function Nd(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function wN(t, e) {
    var l = t.ownerDocument;
    if (t.data === "$~") t._reactRetry = e;
    else if (t.data !== "$?" || l.readyState !== "loading")
      e();
    else {
      var a = function() {
        e(), l.removeEventListener("DOMContentLoaded", a);
      };
      l.addEventListener("DOMContentLoaded", a), t._reactRetry = a;
    }
  }
  function Ye(t) {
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
  var Er = null;
  function Dp(t) {
    t = t.nextSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var l = t.data;
        if (l === "/$" || l === "/&") {
          if (e === 0)
            return Ye(t.nextSibling);
          e--;
        } else
          l !== "$" && l !== "$!" && l !== "$?" && l !== "$~" && l !== "&" || e++;
      }
      t = t.nextSibling;
    }
    return null;
  }
  function Mp(t) {
    t = t.previousSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var l = t.data;
        if (l === "$" || l === "$!" || l === "$?" || l === "$~" || l === "&") {
          if (e === 0) return t;
          e--;
        } else l !== "/$" && l !== "/&" || e++;
      }
      t = t.previousSibling;
    }
    return null;
  }
  function TN(t, e) {
    function l() {
      a = !0;
    }
    if (t.ownerDocument.activeElement === t) return !0;
    var a = !1;
    try {
      t.ownerDocument.addEventListener("focus", l, !0), (t.focus || HTMLElement.prototype.focus).call(t, e);
    } finally {
      t.ownerDocument.removeEventListener("focus", l, !0);
    }
    return a;
  }
  function EN(t) {
    zp(function() {
      zp(function(e) {
        return t(e);
      });
    });
  }
  function M0(t, e, l) {
    switch (e = Bi(l), t) {
      case "html":
        if (t = e.documentElement, !t) throw Error(N(452));
        return t;
      case "head":
        if (t = e.head, !t) throw Error(N(453));
        return t;
      case "body":
        if (t = e.body, !t) throw Error(N(454));
        return t;
      default:
        throw Error(N(451));
    }
  }
  function k0(t, e, l) {
    for (var a in l) {
      var n = l[a];
      l.hasOwnProperty(a) && n != null && ot(t, e, a, null, PS, n);
    }
    l.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === hl && (t.onclick = null), Hc(t);
  }
  function vf(t) {
    for (var e = t.attributes; e.length; )
      t.removeAttributeNode(e[0]);
    Hc(t);
  }
  var je = /* @__PURE__ */ new Map(), kp = /* @__PURE__ */ new Set();
  function Ri(t) {
    if (typeof t.getRootNode == "function") {
      var e = t.getRootNode();
      if (e.nodeType === 9 || e.nodeType === 11) return e;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var Zl = nt.d;
  nt.d = {
    f: zN,
    r: ON,
    D: _N,
    C: CN,
    L: AN,
    m: DN,
    X: kN,
    S: MN,
    M: BN
  };
  function zN() {
    var t = Zl.f(), e = Wc();
    return t || e;
  }
  function ON(t) {
    var e = zu(t);
    e !== null && e.tag === 5 && e.type === "form" ? vg(e) : Zl.r(t);
  }
  var Au = typeof document > "u" ? null : document;
  function B0(t, e, l) {
    var a = Au;
    if (a && typeof e == "string" && e) {
      var n = xe(e);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof l == "string" && (n += '[crossorigin="' + l + '"]'), kp.has(n) || (kp.add(n), t = { rel: t, crossOrigin: l, href: e }, a.querySelector(n) === null && (e = a.createElement("link"), It(e, "link", t), Qt(e), a.head.appendChild(e)));
    }
  }
  function _N(t) {
    Zl.D(t), B0("dns-prefetch", t, null);
  }
  function CN(t, e) {
    Zl.C(t, e), B0("preconnect", t, e);
  }
  function AN(t, e, l) {
    Zl.L(t, e, l);
    var a = Au;
    if (a && t && e) {
      var n = 'link[rel="preload"][as="' + xe(e) + '"]';
      e === "image" && l && l.imageSrcSet ? (n += '[imagesrcset="' + xe(
        l.imageSrcSet
      ) + '"]', typeof l.imageSizes == "string" && (n += '[imagesizes="' + xe(
        l.imageSizes
      ) + '"]')) : n += '[href="' + xe(t) + '"]';
      var u = n;
      switch (e) {
        case "style":
          u = Su(t);
          break;
        case "script":
          u = Du(t);
      }
      if (!(je.has(u) || (t = rt(
        {
          rel: "preload",
          href: e === "image" && l && l.imageSrcSet ? void 0 : t,
          as: e
        },
        l
      ), je.set(u, t), a.querySelector(n) !== null || e === "style" && a.querySelector($i(u)) || e === "script" && a.querySelector(Ji(u))))) {
        var i = a.createElement("link");
        It(i, "link", t), e === "style" && (i[fc] = !0, i.onload = i.onerror = function() {
          cv(i);
        }), Qt(i), a.head.appendChild(i);
      }
    }
  }
  function DN(t, e) {
    Zl.m(t, e);
    var l = Au;
    if (l && t) {
      var a = e && typeof e.as == "string" ? e.as : "script", n = 'link[rel="modulepreload"][as="' + xe(a) + '"][href="' + xe(t) + '"]', u = n;
      switch (a) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = Du(t);
      }
      if (!je.has(u) && (t = rt({ rel: "modulepreload", href: t }, e), je.set(u, t), l.querySelector(n) === null)) {
        switch (a) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (l.querySelector(Ji(u)))
              return;
        }
        a = l.createElement("link"), It(a, "link", t), Qt(a), l.head.appendChild(a);
      }
    }
  }
  function MN(t, e, l) {
    Zl.S(t, e, l);
    var a = Au;
    if (a && t) {
      var n = eu(a).hoistableStyles, u = Su(t);
      e = e || "default";
      var i = n.get(u);
      if (!i) {
        var o = { loading: 0, preload: null };
        if (i = a.querySelector(
          $i(u)
        ))
          o.loading = 5;
        else {
          t = rt(
            { rel: "stylesheet", href: t, "data-precedence": e },
            l
          ), (l = je.get(u)) && wd(t, l);
          var c = i = a.createElement("link");
          Qt(c), It(c, "link", t), c._p = new Promise(function(s, f) {
            c.onload = s, c.onerror = f;
          }), c.addEventListener("load", function() {
            o.loading |= 1;
          }), c.addEventListener("error", function() {
            o.loading |= 2;
          }), o.loading |= 4, ec(i, e, a);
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
  function kN(t, e) {
    Zl.X(t, e);
    var l = Au;
    if (l && t) {
      var a = eu(l).hoistableScripts, n = Du(t), u = a.get(n);
      u || (u = l.querySelector(Ji(n)), u || (t = rt({ src: t, async: !0 }, e), (e = je.get(n)) && Td(t, e), u = l.createElement("script"), Qt(u), It(u, "link", t), l.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function BN(t, e) {
    Zl.M(t, e);
    var l = Au;
    if (l && t) {
      var a = eu(l).hoistableScripts, n = Du(t), u = a.get(n);
      u || (u = l.querySelector(Ji(n)), u || (t = rt({ src: t, async: !0, type: "module" }, e), (e = je.get(n)) && Td(t, e), u = l.createElement("script"), Qt(u), It(u, "link", t), l.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function Bp(t, e, l, a) {
    var n = (n = ga.current) ? Ri(n) : null;
    if (!n) throw Error(N(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof l.precedence == "string" && typeof l.href == "string" ? (l = Su(l.href), e = eu(
          n
        ).hoistableStyles, a = e.get(l), a || (a = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, e.set(l, a)), a) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (l.rel === "stylesheet" && typeof l.href == "string" && typeof l.precedence == "string") {
          t = Su(l.href);
          var u = eu(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            $i(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = je.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: l.href,
            crossOrigin: l.crossOrigin,
            integrity: l.integrity,
            media: l.media,
            hrefLang: l.hrefLang,
            referrerPolicy: l.referrerPolicy
          }, je.set(t, u)), RN(
            n,
            t,
            u,
            i.state
          ))), e && a === null)
            throw Error(N(528, ""));
          return i;
        }
        if (e && a !== null)
          throw Error(N(529, ""));
        return null;
      case "script":
        return e = l.async, l = l.src, typeof l == "string" && e && typeof e != "function" && typeof e != "symbol" ? (l = Du(l), e = eu(
          n
        ).hoistableScripts, a = e.get(l), a || (a = {
          type: "script",
          instance: null,
          count: 0,
          state: null
        }, e.set(l, a)), a) : { type: "void", instance: null, count: 0, state: null };
      default:
        throw Error(N(444, t));
    }
  }
  function Su(t) {
    return 'href="' + xe(t) + '"';
  }
  function $i(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function R0(t) {
    return rt({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function RN(t, e, l, a) {
    if (e = t.querySelector(
      'link[rel="preload"][as="style"][' + e + "]"
    )) {
      if (e[fc] !== !0) {
        a.loading = 1;
        return;
      }
    } else
      e = t.createElement("link"), e[fc] = !0, e.onload = e.onerror = cv.bind(null, e), It(e, "link", l), Qt(e), t.head.appendChild(e);
    a.preload = e, e.addEventListener("load", function() {
      return a.loading |= 1;
    }), e.addEventListener("error", function() {
      return a.loading |= 2;
    });
  }
  function Du(t) {
    return '[src="' + xe(t) + '"]';
  }
  function Ji(t) {
    return "script[async]" + t;
  }
  function Rp(t, e, l) {
    if (e.count++, e.instance === null)
      switch (e.type) {
        case "style":
          var a = t.querySelector(
            'style[data-href~="' + xe(l.href) + '"]'
          );
          if (a)
            return e.instance = a, Qt(a), a;
          var n = rt({}, l, {
            "data-href": l.href,
            "data-precedence": l.precedence,
            href: null,
            precedence: null
          });
          return a = (t.ownerDocument || t).createElement(
            "style"
          ), Qt(a), It(a, "style", n), ec(a, l.precedence, t), e.instance = a;
        case "stylesheet":
          n = Su(l.href);
          var u = t.querySelector(
            $i(n)
          );
          if (u)
            return e.state.loading |= 4, e.instance = u, Qt(u), u;
          a = R0(l), (n = je.get(n)) && wd(a, n), u = (t.ownerDocument || t).createElement("link"), Qt(u);
          var i = u;
          return i._p = new Promise(function(o, c) {
            i.onload = o, i.onerror = c;
          }), It(u, "link", a), e.state.loading |= 4, ec(u, l.precedence, t), e.instance = u;
        case "script":
          return u = Du(l.src), (n = t.querySelector(
            Ji(u)
          )) ? (e.instance = n, Qt(n), n) : (a = l, (n = je.get(u)) && (a = rt({}, l), Td(a, n)), t = t.ownerDocument || t, n = t.createElement("script"), Qt(n), It(n, "link", a), t.head.appendChild(n), e.instance = n);
        case "void":
          return null;
        default:
          throw Error(N(443, e.type));
      }
    else
      e.type === "stylesheet" && (e.state.loading & 4) === 0 && (a = e.instance, e.state.loading |= 4, ec(a, l.precedence, t));
    return e.instance;
  }
  function ec(t, e, l) {
    for (var a = l.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = a.length ? a[a.length - 1] : null, u = n, i = 0; i < a.length; i++) {
      var o = a[i];
      if (o.dataset.precedence === e) u = o;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (e = l.nodeType === 9 ? l.head : l, e.insertBefore(t, e.firstChild));
  }
  function wd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.title == null && (t.title = e.title);
  }
  function Td(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.integrity == null && (t.integrity = e.integrity);
  }
  var lc = null;
  function Up(t, e, l) {
    if (lc === null) {
      var a = /* @__PURE__ */ new Map(), n = lc = /* @__PURE__ */ new Map();
      n.set(l, a);
    } else
      n = lc, a = n.get(l), a || (a = /* @__PURE__ */ new Map(), n.set(l, a));
    if (a.has(t)) return a;
    for (a.set(t, null), l = l.getElementsByTagName(t), n = 0; n < l.length; n++) {
      var u = l[n];
      if (!(u[Gi] || u[$t] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(e) || "";
        i = t + i;
        var o = a.get(i);
        o ? o.push(u) : a.set(i, [u]);
      }
    }
    return a;
  }
  function zr(t, e, l) {
    t = t.ownerDocument || t, t.head.insertBefore(
      l,
      e === "title" ? t.querySelector("head > title") : null
    );
  }
  function UN(t, e, l) {
    if (l === 1 || e.itemProp != null) return !1;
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
  function Hp(t, e) {
    return t === "img" && e.src != null && e.src !== "" && e.onLoad == null && e.loading !== "lazy";
  }
  function U0(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function H0(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function xp(t, e) {
    typeof e.decode == "function" && (t.imgCount++, e.complete || (t.imgBytes += H0(e), t.suspenseyImages.push(e)), t = qN.bind(t), e.decode().then(t, t));
  }
  function HN(t, e, l, a) {
    if (l.type === "stylesheet" && (typeof a.media != "string" || matchMedia(a.media).matches !== !1) && (l.state.loading & 4) === 0) {
      if (l.instance === null) {
        var n = Su(a.href), u = e.querySelector(
          $i(n)
        );
        if (u) {
          e = u._p, e !== null && typeof e == "object" && typeof e.then == "function" && (t.count++, t = Ui.bind(t), e.then(t, t)), l.state.loading |= 4, l.instance = u, Qt(u);
          return;
        }
        u = e.ownerDocument || e, a = R0(a), (n = je.get(n)) && wd(a, n), u = u.createElement("link"), Qt(u);
        var i = u;
        i._p = new Promise(function(o, c) {
          i.onload = o, i.onerror = c;
        }), It(u, "link", a), l.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(l, e), (e = l.state.preload) && (l.state.loading & 3) === 0 && (t.count++, l = Ui.bind(t), e.addEventListener("load", l), e.addEventListener("error", l));
    }
  }
  var ac = 0;
  function xN(t, e) {
    return t.stylesheets && t.count === 0 && nc(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(l) {
      var a = setTimeout(function() {
        if (t.stylesheets && nc(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + e);
      0 < t.imgBytes && ac === 0 && (ac = 62500 * eN());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && nc(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > ac ? 50 : 800) + e
      );
      return t.unsuspend = l, function() {
        t.unsuspend = null, clearTimeout(a), clearTimeout(n);
      };
    } : null;
  }
  function x0(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) nc(t, t.stylesheets);
      else if (t.unsuspend) {
        var e = t.unsuspend;
        t.unsuspend = null, e();
      }
    }
  }
  function Ui() {
    this.count--, x0(this);
  }
  function qN() {
    this.imgCount--, x0(this);
  }
  var Bc = null;
  function nc(t, e) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, Bc = /* @__PURE__ */ new Map(), e.forEach(LN, t), Bc = null, Ui.call(t));
  }
  function LN(t, e) {
    if (!(e.state.loading & 4)) {
      var l = Bc.get(t);
      if (l) var a = l.get(null);
      else {
        l = /* @__PURE__ */ new Map(), Bc.set(t, l);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (l.set(i.dataset.precedence, i), a = i);
        }
        a && l.set(null, a);
      }
      n = e.instance, i = n.getAttribute("data-precedence"), u = l.get(i) || a, u === a && l.set(null, n), l.set(i, n), this.count++, a = Ui.bind(this), n.addEventListener("load", a), n.addEventListener("error", a), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), e.state.loading |= 4;
    }
  }
  var Nu = {
    $$typeof: ml,
    Provider: null,
    Consumer: null,
    _currentValue: ln,
    _currentValue2: ln,
    _threadCount: 0
  };
  function YN(t, e, l, a, n, u, i, o, c) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = Xs(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = Xs(0), this.hiddenUpdates = Xs(null), this.identifierPrefix = a, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = c, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function q0(t, e, l, a, n, u, i, o, c, s, f, p) {
    return t = new YN(
      t,
      e,
      l,
      i,
      c,
      s,
      f,
      p,
      o
    ), e = 1, u === !0 && (e |= 24), u = ve(3, null, null, e), t.current = u, u.stateNode = t, e = Xr(), e.refCount++, t.pooledCache = e, e.refCount++, u.memoizedState = {
      element: a,
      isDehydrated: l,
      cache: e
    }, Zr(u), t;
  }
  function L0(t) {
    return t ? (t = Fn, t) : Fn;
  }
  function Y0(t, e, l, a, n, u) {
    n = L0(n), a.context === null ? a.context = n : a.pendingContext = n, a = ba(e), a.payload = { element: l }, u = u === void 0 ? null : u, u !== null && (a.callback = u), l = Sa(t, a, e), l !== null && (ge(l, t, e), mi(l, t, e));
  }
  function qp(t, e) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var l = t.retryLane;
      t.retryLane = l !== 0 && l < e ? l : e;
    }
  }
  function Ed(t, e) {
    qp(t, e), (t = t.alternate) && qp(t, e);
  }
  function j0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = bn(t, 67108864);
      e !== null && ge(e, t, 67108864), Ed(t, 67108864);
    }
  }
  function Lp(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Ce();
      e = Mr(e);
      var l = bn(t, e);
      l !== null && ge(l, t, e), Ed(t, e);
    }
  }
  var wu = !0;
  function jN(t, e, l, a) {
    var n = G.T;
    G.T = null;
    var u = nt.p;
    try {
      nt.p = 2, zd(t, e, l, a);
    } finally {
      nt.p = u, G.T = n;
    }
  }
  function GN(t, e, l, a) {
    var n = G.T;
    G.T = null;
    var u = nt.p;
    try {
      nt.p = 8, zd(t, e, l, a);
    } finally {
      nt.p = u, G.T = n;
    }
  }
  function zd(t, e, l, a) {
    if (wu) {
      var n = Or(a);
      if (n === null)
        mf(
          t,
          e,
          a,
          Rc,
          l
        ), Yp(t, a);
      else if (QN(
        n,
        t,
        e,
        l,
        a
      ))
        a.stopPropagation();
      else if (Yp(t, a), e & 4 && -1 < XN.indexOf(t)) {
        for (; n !== null; ) {
          var u = zu(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = Fa(u.pendingLanes);
                  if (i !== 0) {
                    var o = u;
                    for (o.pendingLanes |= 2, o.entangledLanes |= 2; i; ) {
                      var c = 1 << 31 - _e(i);
                      o.entanglements[1] |= c, i &= ~c;
                    }
                    Nl(u), (at & 6) === 0 && (Cc = ze() + 500, Ki(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                o = bn(u, 2), o !== null && ge(o, u, 2), Wc(), Ed(u, 2);
            }
          if (u = Or(a), u === null && mf(
            t,
            e,
            a,
            Rc,
            l
          ), u === n) break;
          n = u;
        }
        n !== null && a.stopPropagation();
      } else
        mf(
          t,
          e,
          a,
          null,
          l
        );
    }
  }
  function Or(t) {
    return t = Rr(t), Od(t);
  }
  var Rc = null;
  function Od(t) {
    if (Rc = null, t = tn(t), t !== null) {
      var e = qi(t);
      if (e === null) t = null;
      else {
        var l = e.tag;
        if (l === 13) {
          if (t = Zp(e), t !== null) return t;
          t = null;
        } else if (l === 31) {
          if (t = Kp(e), t !== null) return t;
          t = null;
        } else if (l === 3) {
          if (e.stateNode.current.memoizedState.isDehydrated)
            return e.tag === 3 ? e.stateNode.containerInfo : null;
          t = null;
        } else e !== t && (t = null);
      }
    }
    return Rc = t, null;
  }
  function G0(t) {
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
        switch (ab()) {
          case Pp:
            return 2;
          case tv:
            return 8;
          case sc:
          case nb:
            return 32;
          case ev:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var _r = !1, Ea = null, za = null, Oa = null, Hi = /* @__PURE__ */ new Map(), xi = /* @__PURE__ */ new Map(), fa = [], XN = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function Yp(t, e) {
    switch (t) {
      case "focusin":
      case "focusout":
        Ea = null;
        break;
      case "dragenter":
      case "dragleave":
        za = null;
        break;
      case "mouseover":
      case "mouseout":
        Oa = null;
        break;
      case "pointerover":
      case "pointerout":
        Hi.delete(e.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        xi.delete(e.pointerId);
    }
  }
  function li(t, e, l, a, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: e,
      domEventName: l,
      eventSystemFlags: a,
      nativeEvent: u,
      targetContainers: [n]
    }, e !== null && (e = zu(e), e !== null && j0(e)), t) : (t.eventSystemFlags |= a, e = t.targetContainers, n !== null && e.indexOf(n) === -1 && e.push(n), t);
  }
  function QN(t, e, l, a, n) {
    switch (e) {
      case "focusin":
        return Ea = li(
          Ea,
          t,
          e,
          l,
          a,
          n
        ), !0;
      case "dragenter":
        return za = li(
          za,
          t,
          e,
          l,
          a,
          n
        ), !0;
      case "mouseover":
        return Oa = li(
          Oa,
          t,
          e,
          l,
          a,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return Hi.set(
          u,
          li(
            Hi.get(u) || null,
            t,
            e,
            l,
            a,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, xi.set(
          u,
          li(
            xi.get(u) || null,
            t,
            e,
            l,
            a,
            n
          )
        ), !0;
    }
    return !1;
  }
  function X0(t) {
    var e = tn(t.target);
    if (e !== null) {
      var l = qi(e);
      if (l !== null) {
        if (e = l.tag, e === 13) {
          if (e = Zp(l), e !== null) {
            t.blockedOn = e, dh(t.priority, function() {
              Lp(l);
            });
            return;
          }
        } else if (e === 31) {
          if (e = Kp(l), e !== null) {
            t.blockedOn = e, dh(t.priority, function() {
              Lp(l);
            });
            return;
          }
        } else if (e === 3 && l.stateNode.current.memoizedState.isDehydrated) {
          t.blockedOn = l.tag === 3 ? l.stateNode.containerInfo : null;
          return;
        }
      }
    }
    t.blockedOn = null;
  }
  function uc(t) {
    if (t.blockedOn !== null) return !1;
    for (var e = t.targetContainers; 0 < e.length; ) {
      var l = Or(t.nativeEvent);
      if (l === null) {
        l = t.nativeEvent;
        var a = new l.constructor(
          l.type,
          l
        );
        Df = a, l.target.dispatchEvent(a), Df = null;
      } else
        return e = zu(l), e !== null && j0(e), t.blockedOn = l, !1;
      e.shift();
    }
    return !0;
  }
  function jp(t, e, l) {
    uc(t) && l.delete(e);
  }
  function VN() {
    _r = !1, Ea !== null && uc(Ea) && (Ea = null), za !== null && uc(za) && (za = null), Oa !== null && uc(Oa) && (Oa = null), Hi.forEach(jp), xi.forEach(jp);
  }
  function Lo(t, e) {
    t.blockedOn === e && (t.blockedOn = null, _r || (_r = !0, Lt.unstable_scheduleCallback(
      Lt.unstable_NormalPriority,
      VN
    )));
  }
  var Yo = null;
  function Gp(t) {
    Yo !== t && (Yo = t, Lt.unstable_scheduleCallback(
      Lt.unstable_NormalPriority,
      function() {
        Yo === t && (Yo = null);
        for (var e = 0; e < t.length; e += 3) {
          var l = t[e], a = t[e + 1], n = t[e + 2];
          if (typeof a != "function") {
            if (Od(a || l) === null)
              continue;
            break;
          }
          var u = zu(l);
          u !== null && (t.splice(e, 3), e -= 3, Zf(
            u,
            {
              pending: !0,
              data: n,
              method: l.method,
              action: a
            },
            a,
            n
          ));
        }
      }
    ));
  }
  function Tu(t) {
    function e(c) {
      return Lo(c, t);
    }
    Ea !== null && Lo(Ea, t), za !== null && Lo(za, t), Oa !== null && Lo(Oa, t), Hi.forEach(e), xi.forEach(e);
    for (var l = 0; l < fa.length; l++) {
      var a = fa[l];
      a.blockedOn === t && (a.blockedOn = null);
    }
    for (; 0 < fa.length && (l = fa[0], l.blockedOn === null); )
      X0(l), l.blockedOn === null && fa.shift();
    if (l = (t.ownerDocument || t).$$reactFormReplay, l != null)
      for (a = 0; a < l.length; a += 3) {
        var n = l[a], u = l[a + 1], i = n[be] || null;
        if (typeof u == "function")
          i || Gp(l);
        else if (i) {
          var o = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[be] || null)
              o = i.formAction;
            else if (Od(n) !== null) continue;
          } else o = i.action;
          typeof o == "function" ? l[a + 1] = o : (l.splice(a, 3), a -= 3), Gp(l);
        }
      }
  }
  function Q0() {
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
      n !== null && (n(), n = null), a || setTimeout(l, 20);
    }
    function l() {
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
      return navigation.addEventListener("navigate", t), navigation.addEventListener("navigatesuccess", e), navigation.addEventListener("navigateerror", e), setTimeout(l, 100), function() {
        a = !0, navigation.removeEventListener("navigate", t), navigation.removeEventListener("navigatesuccess", e), navigation.removeEventListener("navigateerror", e), n !== null && (n(), n = null);
      };
    }
  }
  function _d(t) {
    this._internalRoot = t;
  }
  Pc.prototype.render = _d.prototype.render = function(t) {
    var e = this._internalRoot;
    if (e === null) throw Error(N(409));
    var l = e.current, a = Ce();
    Y0(l, a, t, e, null, null);
  };
  Pc.prototype.unmount = _d.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var e = t.containerInfo;
      Y0(t.current, 2, null, t, null, null), Wc(), e[Eu] = null;
    }
  };
  function Pc(t) {
    this._internalRoot = t;
  }
  Pc.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var e = ov();
      t = { blockedOn: null, target: t, priority: e };
      for (var l = 0; l < fa.length && e !== 0 && e < fa[l].priority; l++) ;
      fa.splice(l, 0, t), l === 0 && X0(t);
    }
  };
  var Xp = Qp.version;
  if (Xp !== "19.3.1")
    throw Error(
      N(
        527,
        Xp,
        "19.3.1"
      )
    );
  nt.findDOMNode = function(t) {
    var e = t._reactInternals;
    if (e === void 0)
      throw typeof t.render == "function" ? Error(N(188)) : (t = Object.keys(t).join(","), Error(N(268, t)));
    return t = Z1(e), t = t !== null ? $p(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var ZN = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: G,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (ai = __REACT_DEVTOOLS_GLOBAL_HOOK__, !ai.isDisabled && ai.supportsFiber))
    try {
      Li = ai.inject(
        ZN
      ), Oe = ai;
    } catch {
    }
  var ai;
  ts.createRoot = function(t, e) {
    if (!Vp(t)) throw Error(N(299));
    var l = !1, a = "", n = Eg, u = zg, i = Og;
    return e != null && (e.unstable_strictMode === !0 && (l = !0), e.identifierPrefix !== void 0 && (a = e.identifierPrefix), e.onUncaughtError !== void 0 && (n = e.onUncaughtError), e.onCaughtError !== void 0 && (u = e.onCaughtError), e.onRecoverableError !== void 0 && (i = e.onRecoverableError)), e = q0(
      t,
      1,
      !1,
      null,
      null,
      l,
      a,
      null,
      n,
      u,
      i,
      Q0
    ), t[Eu] = e.current, yd(t), new _d(e);
  };
  ts.hydrateRoot = function(t, e, l) {
    if (!Vp(t)) throw Error(N(299));
    var a = !1, n = "", u = Eg, i = zg, o = Og, c = null;
    return l != null && (l.unstable_strictMode === !0 && (a = !0), l.identifierPrefix !== void 0 && (n = l.identifierPrefix), l.onUncaughtError !== void 0 && (u = l.onUncaughtError), l.onCaughtError !== void 0 && (i = l.onCaughtError), l.onRecoverableError !== void 0 && (o = l.onRecoverableError), l.formState !== void 0 && (c = l.formState)), e = q0(
      t,
      1,
      !0,
      e,
      l ?? null,
      a,
      n,
      c,
      u,
      i,
      o,
      Q0
    ), e.context = L0(null), l = e.current, a = Ce(), a = Mr(a), n = ba(a), n.callback = null, Sa(l, n, a), l = a, e.current.lanes = l, ji(e, l), Nl(e), t[Eu] = e.current, yd(t), new Pc(e);
  };
  ts.version = "19.3.1";
});

// node_modules/react-dom/client.js
var $0 = il((xT, K0) => {
  "use strict";
  function Z0() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Z0);
      } catch (t) {
        console.error(t);
      }
  }
  Z0(), K0.exports = V0();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var W0 = il((es) => {
  "use strict";
  var KN = /* @__PURE__ */ Symbol.for("react.transitional.element"), $N = /* @__PURE__ */ Symbol.for("react.fragment");
  function J0(t, e, l) {
    var a = null;
    if (l !== void 0 && (a = "" + l), e.key !== void 0 && (a = "" + e.key), "key" in e) {
      l = {};
      for (var n in e)
        n !== "key" && (l[n] = e[n]);
    } else l = e;
    return e = l.ref, {
      $$typeof: KN,
      type: t,
      key: a,
      ref: e !== void 0 ? e : null,
      props: l
    };
  }
  es.Fragment = $N;
  es.jsx = J0;
  es.jsxs = J0;
});

// node_modules/react/jsx-runtime.js
var R = il((YT, F0) => {
  "use strict";
  F0.exports = W0();
});

// screens/index.jsx
var r1 = D(vo(), 1), d1 = D($0(), 1);

// screens/decided.jsx
import * as Wd from "../../api.js";
import { draft as lw, drafts as aw } from "../../kit.js";
import * as Fl from "../now-rules.js";

// design/react/kit/build.jsx
var is = D(Zt(), 1);

// design/react/kit/pane.jsx
var Bd = D(Zt(), 1);

// design/react/kit/names.js
var dt = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var wl = D(R(), 1);
function Ra({ small: t, children: e }) {
  return /* @__PURE__ */ (0, wl.jsx)("svg", { className: dt("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: e });
}
var I0 = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function Ua({ state: t, label: e }) {
  return /* @__PURE__ */ (0, wl.jsx)("svg", { className: dt("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...e ? { role: "img", "aria-label": e } : { "aria-hidden": !0 }, children: I0[t] ? /* @__PURE__ */ (0, wl.jsx)("path", { d: I0[t] }) : /* @__PURE__ */ (0, wl.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var Nn = ({ label: t }) => /* @__PURE__ */ (0, wl.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function tl() {
  return /* @__PURE__ */ (0, wl.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, wl.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var Kl = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, wl.jsx)("span", { className: "dot", role: "img", "aria-label": t }), wn = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, wl.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var P0 = D(Zt(), 1), ls = (0, P0.createContext)(null);

// design/react/kit/sizes.jsx
var ne = D(Zt(), 1), Cd = D(vo(), 1);
var el = D(R(), 1), as = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, ns = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, JN = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, WN = 1100, $l = (0, ne.createContext)(null), Ad = /* @__PURE__ */ new Map(), FN = (t) => {
  try {
    return Ad.get(t) || localStorage.getItem(`design-size:${t}`) || ns[t];
  } catch {
    return Ad.get(t) || ns[t];
  }
}, ty = (t, e) => {
  Ad.set(t, e);
  try {
    localStorage.setItem(`design-size:${t}`, e);
  } catch {
  }
};
function Dd(t, e) {
  let [l, a] = (0, ne.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [n, u] = (0, ne.useState)(null), [, i] = (0, ne.useState)(0), o = (0, ne.useRef)(0), c = (0, ne.useRef)(null), s = () => {
    let T = e.current, Y = T?.closest(".app");
    if (!Y) return;
    let j = T.querySelector(".zone"), Tt = j?.querySelector(":scope > .below");
    Tt?.offsetHeight && (o.current = Tt.offsetHeight);
    let ie = { width: Y.clientWidth, zone: j?.clientHeight || 0, below: o.current };
    a((ul) => ul.width === ie.width && ul.zone === ie.zone && ul.below === ie.below ? ul : ie);
  };
  (0, ne.useLayoutEffect)(s), (0, ne.useLayoutEffect)(() => {
    let T = e.current?.closest(".app");
    if (!T) return;
    let Y = 0, j = new ResizeObserver(() => {
      cancelAnimationFrame(Y), Y = requestAnimationFrame(() => f(s));
    });
    return j.observe(T), () => {
      cancelAnimationFrame(Y), j.disconnect();
    };
  }, []), (0, ne.useLayoutEffect)(() => () => {
    c.current && (c.current(), u(null));
  }, [t]);
  function f(T) {
    let Y = e.current?.closest(".app");
    Y && globalThis.redraw ? globalThis.redraw.around(Y, () => (0, Cd.flushSync)(T)) : (0, Cd.flushSync)(T);
  }
  let p = l.width < 900, d = !!t && !p, h = t === "build", b = h ? ["contracted", "standard", "expanded"] : l.width >= WN ? ["narrow", "half", "full"] : ["narrow", "full"], O = (T) => b.includes(T) ? T : b[0], k = d ? n?.size || O(FN(t)) : null, m = (T) => {
    if (h) return T === "contracted" ? 45 : T === "standard" ? Math.max(264, Math.round(l.zone / 2)) : l.zone - l.below;
    let Y = l.width - (e.current.querySelector(".side")?.offsetWidth || 0);
    return T === "narrow" ? l.width < 1200 ? 300 : 372 : T === "half" ? Math.round(Y / 2) : Y;
  }, r = (T) => e.current.matches(T) ? e.current : e.current.querySelector(T), v = () => r(h ? ".buildpart" : ".sized"), y = (T) => h ? { height: `${T.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(T).gridTemplateColumns }, z = (T) => {
    let Y = v(), j = matchMedia("(prefers-reduced-motion: reduce)").matches, Tt = Y && !j && y(Y);
    if (f(T), !Tt) return;
    let ie = getComputedStyle(Y);
    Y.animate([Tt, y(Y)], { duration: parseFloat(ie.getPropertyValue("--t-regular")) || 0, easing: ie.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, U = (T) => {
    !b.includes(T) || T === k || z(() => {
      ty(t, T), i((Y) => Y + 1);
    });
  };
  return {
    active: d,
    phone: p,
    build: h,
    size: k,
    ladder: b,
    drag: n,
    extent: m,
    set: U,
    start: (T) => {
      if (T.button || c.current) return;
      T.preventDefault(), T.currentTarget.focus({ preventScroll: !0 });
      let Y = r(h ? ".zone" : ".sized").getBoundingClientRect(), j = { x: T.clientX, y: T.clientY }, Tt = null, ie = ($a) => {
        if (!Tt && Math.abs($a.clientX - j.x) + Math.abs($a.clientY - j.y) < 3) return;
        let h1 = h ? $a.clientY - Y.top : Y.right - $a.clientX, Es = Math.round(Math.min(Math.max(h1, m(b[0])), m(b.at(-1)))), p1 = b.reduce((_m, Cm) => Math.abs(m(Cm) - Es) < Math.abs(m(_m) - Es) ? Cm : _m);
        Tt = { px: Es, size: p1 }, f(() => u(Tt));
      }, ul = () => {
        removeEventListener("pointermove", ie), removeEventListener("pointerup", mo), removeEventListener("pointercancel", Ka), removeEventListener("keydown", Om, !0), c.current = null;
      }, mo = () => {
        ul(), Tt && z(() => {
          ty(t, Tt.size), u(null);
        });
      }, Ka = () => {
        ul(), Tt && z(() => u(null));
      }, Om = ($a) => {
        $a.key === "Escape" && ($a.preventDefault(), Ka());
      };
      addEventListener("pointermove", ie), addEventListener("pointerup", mo), addEventListener("pointercancel", Ka), addEventListener("keydown", Om, !0), c.current = ul;
    },
    usual: () => U(b.includes(ns[t]) ? ns[t] : b[0]),
    step: (T) => U(b[b.indexOf(k) + T]),
    /* Where a build is low, a question takes one line in Standard. */
    short: h && k === "standard" && l.zone > 0 && l.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => U(b.at(-2)),
    talk: () => {
      k === b.at(-1) && (h || k === "full") && U(b.at(-2)), e.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function Md() {
  let { size: t, ladder: e, build: l, step: a } = (0, ne.useContext)($l), n = e.indexOf(t), u = (c, s) => {
    let f = e[n + c], p = f ? `${c > 0 ? "Expand" : "Contract"} to ${as[f]}` : `Already the ${c > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, el.jsx)("button", { type: "button", className: "icon-btn", "data-f": c > 0 ? "bigger" : "smaller", "aria-disabled": !f, "aria-label": p, title: f ? p : void 0, onClick: () => a(c), children: /* @__PURE__ */ (0, el.jsx)(Ra, { children: /* @__PURE__ */ (0, el.jsx)("path", { d: JN[s] }) }) });
  }, i = u(-1, l ? "up" : "right"), o = u(1, l ? "down" : "left");
  return /* @__PURE__ */ (0, el.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    l ? i : o,
    /* @__PURE__ */ (0, el.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: as[t] }),
    l ? o : i
  ] });
}
function kd() {
  let { size: t, build: e, start: l, step: a, set: n, ladder: u, usual: i } = (0, ne.useContext)($l), o = (c) => {
    let s = e ? "ArrowDown" : "ArrowLeft", f = e ? "ArrowUp" : "ArrowRight";
    if (c.key === s) a(1);
    else if (c.key === f) a(-1);
    else if (c.key === "Home") n(u[0]);
    else if (c.key === "End") n(u.at(-1));
    else return;
    c.preventDefault();
  };
  return /* @__PURE__ */ (0, el.jsx)(
    "div",
    {
      className: `grab ${e ? "y" : "x"}`,
      "data-f": "grab",
      role: "separator",
      tabIndex: 0,
      "aria-orientation": e ? "horizontal" : "vertical",
      "aria-label": `Size: ${as[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: l,
      onKeyDown: o,
      onDoubleClick: i
    }
  );
}
function us({ sizes: t }) {
  let { drag: e, ladder: l, extent: a, build: n, size: u } = t;
  return e ? /* @__PURE__ */ (0, el.jsx)("div", { className: "stops", "aria-hidden": "true", children: l.map((i) => {
    let o = a(i), c = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${o}` : "Expanded \xB7 all but the box" : `${as[i]} \xB7 ${o}`;
    return /* @__PURE__ */ (0, el.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: o } : { left: `calc(100% - ${o}px)` }, children: /* @__PURE__ */ (0, el.jsx)("span", { children: c }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var te = D(R(), 1);
function Ge({ label: t, title: e, aside: l, actions: a, onClose: n, foot: u, children: i, prose: o }) {
  let c = (0, Bd.useContext)(ls), s = (0, Bd.useContext)($l);
  return /* @__PURE__ */ (0, te.jsxs)("aside", { className: "pane", "aria-label": t || e, children: [
    /* @__PURE__ */ (0, te.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, te.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, te.jsx)("h2", { className: "title", children: e }),
      l && s?.size !== "narrow" && /* @__PURE__ */ (0, te.jsx)("span", { className: "aside", children: l }),
      s && /* @__PURE__ */ (0, te.jsx)("span", { className: "spacer" }),
      a,
      n && (s ? /* @__PURE__ */ (0, te.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, te.jsx)(Ra, { children: /* @__PURE__ */ (0, te.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, te.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      s && /* @__PURE__ */ (0, te.jsx)(Md, {})
    ] }),
    c && /* @__PURE__ */ (0, te.jsx)("div", { className: "narrow-only", children: c }),
    /* @__PURE__ */ (0, te.jsx)("div", { className: o ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, te.jsx)("div", { className: "foot", children: u }),
    s && /* @__PURE__ */ (0, te.jsx)(kd, {})
  ] });
}

// design/react/kit/build.jsx
var Rd = D(R(), 1);

// design/react/kit/composer.jsx
var ey = D(Zt(), 1);
var Tl = D(R(), 1);
function Ud({ label: t = "Message", placeholder: e, value: l, onChange: a, onSend: n, disabled: u, to: i, tools: o, about: c, onDropAbout: s, className: f }) {
  let p = (0, ey.useRef)(null), d = (b) => {
    b.preventDefault();
    let O = l.trim();
    O && !u && n(O);
  }, h = (b) => {
    b.key !== "Enter" || b.shiftKey || b.nativeEvent.isComposing || b.currentTarget.closest(".app")?.clientWidth < 900 || (b.preventDefault(), b.repeat || p.current.requestSubmit());
  };
  return /* @__PURE__ */ (0, Tl.jsxs)("form", { ref: p, className: dt("composer", f), onSubmit: d, children: [
    c && /* @__PURE__ */ (0, Tl.jsxs)("div", { className: "about-line", children: [
      /* @__PURE__ */ (0, Tl.jsx)("span", { children: c }),
      s && /* @__PURE__ */ (0, Tl.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: s, children: "\xD7" })
    ] }),
    /* @__PURE__ */ (0, Tl.jsx)("textarea", { rows: 1, "aria-label": t, placeholder: e, value: l, onChange: (b) => a(b.target.value), onKeyDown: h }),
    /* @__PURE__ */ (0, Tl.jsxs)("div", { className: "to", children: [
      /* @__PURE__ */ (0, Tl.jsxs)("span", { children: [
        o,
        i
      ] }),
      /* @__PURE__ */ (0, Tl.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, children: "\u2191" })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var xd = D(Zt(), 1);

// design/react/kit/button.jsx
var Hd = D(R(), 1);
function _({ variant: t, type: e = "button", className: l, ...a }) {
  return /* @__PURE__ */ (0, Hd.jsx)("button", { type: e, className: dt("btn", t, l), ...a });
}
function mt({ muted: t, type: e = "button", className: l, ...a }) {
  return /* @__PURE__ */ (0, Hd.jsx)("button", { type: e, className: dt("link", t && "muted", l), ...a });
}

// design/react/kit/cover.jsx
var ly = D(R(), 1);

// design/react/kit/field.jsx
var IN = D(Zt(), 1);
var Tn = D(R(), 1);
function Wi({ rows: t, onChange: e, className: l, ...a }) {
  return /* @__PURE__ */ (0, Tn.jsx)(
    t ? "textarea" : "input",
    {
      className: dt("field", l),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...a,
      onChange: e && ((u) => e(u.target.value, u))
    }
  );
}
function Xe({ radio: t, answer: e, hint: l, onChange: a, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, Tn.jsxs)("label", { className: dt("tick", e && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, Tn.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: a && ((o) => a(o.target.checked, o)) }),
    (u || l) && /* @__PURE__ */ (0, Tn.jsxs)("span", { children: [
      u,
      l && /* @__PURE__ */ (0, Tn.jsx)("small", { children: l })
    ] })
  ] });
}

// design/react/kit/list.jsx
var Mt = D(R(), 1);
function Ha({ title: t, words: e, acts: l, children: a }) {
  return /* @__PURE__ */ (0, Mt.jsxs)("section", { className: "group", children: [
    l || e ? /* @__PURE__ */ (0, Mt.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, Mt.jsxs)("h2", { children: [
        t,
        e && /* @__PURE__ */ (0, Mt.jsx)("span", { children: e })
      ] }),
      l && /* @__PURE__ */ (0, Mt.jsx)("div", { className: "acts", children: l })
    ] }) : t && /* @__PURE__ */ (0, Mt.jsx)("h2", { children: t }),
    /* @__PURE__ */ (0, Mt.jsx)("ul", { children: a })
  ] });
}
function Qe({ id: t, name: e, why: l, mark: a, num: n, tone: u, picked: i, onPick: o, pickLabel: c, grip: s, current: f, onOpen: p, end: d, inside: h, className: b, ...O }) {
  return /* @__PURE__ */ (0, Mt.jsxs)(Mt.Fragment, { children: [
    /* @__PURE__ */ (0, Mt.jsxs)("li", { className: dt("line-item", b), "data-row": t, children: [
      o && /* @__PURE__ */ (0, Mt.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, Mt.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": c || `Pick ${e}`, onChange: (k) => o(k.target.checked) }) }),
      s && /* @__PURE__ */ (0, Mt.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, Mt.jsxs)("button", { type: "button", className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": f ? "true" : void 0, onClick: p, ...O, children: [
        /* @__PURE__ */ (0, Mt.jsx)("span", { className: "mark", children: a }),
        /* @__PURE__ */ (0, Mt.jsx)("span", { className: "name", children: e }),
        /* @__PURE__ */ (0, Mt.jsx)("span", { className: dt("why", u), children: l }),
        n && /* @__PURE__ */ (0, Mt.jsx)("span", { className: "num", children: n })
      ] }),
      d
    ] }),
    h && /* @__PURE__ */ (0, Mt.jsx)("li", { className: "inside", children: h })
  ] });
}

// design/react/kit/layout.jsx
var Mu = D(Zt(), 1);

// design/react/kit/kept.js
var ay = D(Zt(), 1), os = "foot", qd = /* @__PURE__ */ new Map();
function Ld(t, e) {
  return (0, ay.useCallback)((l) => {
    if (!l) return;
    let a = !1, n = () => l.scrollHeight - l.clientHeight, u = () => {
      if (a || !l.clientHeight) return;
      let f = qd.has(t) ? qd.get(t) : e ? os : 0;
      (f === os ? n() <= 0 : n() < f) || (l.scrollTop = f === os ? l.scrollHeight : f, c());
    }, i = new ResizeObserver(() => u()), o = new MutationObserver(() => u()), c = () => {
      a = !0, i.disconnect(), o.disconnect();
    }, s = () => {
      l.scrollTop && c(), a && l.clientHeight && qd.set(t, e && n() - l.scrollTop < 1 ? os : l.scrollTop);
    };
    return i.observe(l), o.observe(l, { childList: !0, subtree: !0 }), u(), l.addEventListener("scroll", s, { passive: !0 }), () => {
      c(), l.removeEventListener("scroll", s);
    };
  }, [t, e]);
}

// design/react/kit/layout.jsx
var J = D(R(), 1), Yd = (t) => t.closest(".app")?.clientWidth < 900;
function PN() {
  let t = (0, Mu.useRef)(null);
  return (0, Mu.useLayoutEffect)(() => {
    let e = t.current.parentElement, l = e.querySelector(":scope > .pane"), a = document.activeElement, n = Yd(e) ? "pushes-in" : "slides-in";
    l.classList.add(n);
    let u = () => l.classList.remove(n);
    return l.addEventListener("animationend", u), Yd(e) && l.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      l.removeEventListener("animationend", u);
      let i = e.querySelector(":scope > .pane"), o = i?.contains(document.activeElement), c = e.querySelector(':scope > .screen > .scroll [aria-current="true"]') || a;
      if (i && e.isConnected && Yd(e) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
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
  }, []), /* @__PURE__ */ (0, J.jsx)("span", { ref: t, hidden: !0 });
}
var jd = (t, e) => typeof t == "function" ? t(e) : t, ny = (t) => ({ size: t.size, short: t.short, talk: t.talk }), uy = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function Jl({ name: t, side: e, head: l, banner: a, children: n, foot: u, opened: i, bar: o, cover: c, scrollClass: s, kind: f }) {
  let p = Ld(t), d = (0, Mu.useRef)(null), h = Dd(f, d), b = jd(i, ny(h)), O = !!b && h.active;
  return /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
    /* @__PURE__ */ (0, J.jsxs)("div", { ref: d, className: dt("frame", b && "opened", O && `sized size-${h.size}`, h.drag && "dragging"), style: uy(h.drag), inert: !!c, children: [
      e,
      /* @__PURE__ */ (0, J.jsxs)("section", { className: dt("screen", o && "with-bar"), children: [
        /* @__PURE__ */ (0, J.jsx)("header", { className: "head", children: l }),
        a,
        /* @__PURE__ */ (0, J.jsx)("div", { ref: p, className: dt("scroll", s), children: n }, t),
        u
      ] }),
      b && /* @__PURE__ */ (0, J.jsx)(PN, {}),
      /* @__PURE__ */ (0, J.jsx)(ls.Provider, { value: a || null, children: /* @__PURE__ */ (0, J.jsx)($l.Provider, { value: O ? h : null, children: b }) }),
      O && /* @__PURE__ */ (0, J.jsx)(us, { sizes: h }),
      o
    ] }),
    c
  ] });
}
var tw = { narrow: "narrow-pane", wide: "wide" };
function Gd({ name: t, side: e, title: l, from: a, tabs: n, actions: u, onBack: i, banner: o, top: c, children: s, below: f, pane: p, size: d = "narrow", onPane: h, onTurn: b, paneNames: O, answering: k, cover: m, kind: r }) {
  let v = Ld(`talk:${t}`, !0), y = (0, Mu.useRef)(null), z = Dd(r, y), U = ny(z), A = jd(p, U), T = !!A && z.active, Y = T && z.build, j = /* @__PURE__ */ (0, J.jsx)("div", { ref: v, className: "talk", children: /* @__PURE__ */ (0, J.jsx)("div", { className: "column", children: s }) }, t), Tt = /* @__PURE__ */ (0, J.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, J.jsx)($l.Provider, { value: T ? z : null, children: jd(f, U) }) }), ie = /* @__PURE__ */ (0, J.jsx)($l.Provider, { value: T ? z : null, children: A }), ul = Y ? `build size-${z.size}` : dt(A && "with-pane", A && (T ? `sized size-${z.size}` : tw[z.build ? "wide" : d]), A && h && "on-pane", A && k && "answering");
  return /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
    /* @__PURE__ */ (0, J.jsxs)("div", { ref: y, className: "frame", inert: !!m, children: [
      e,
      /* @__PURE__ */ (0, J.jsxs)("section", { className: dt("chat", ul, z.drag && "dragging"), style: uy(z.drag), children: [
        /* @__PURE__ */ (0, J.jsxs)("header", { className: "head tight stacks", children: [
          /* @__PURE__ */ (0, J.jsxs)("div", { className: "head-row", children: [
            i && /* @__PURE__ */ (0, J.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: i, children: "\u2039" }),
            /* @__PURE__ */ (0, J.jsx)("h1", { children: l })
          ] }),
          (a || n || u) && /* @__PURE__ */ (0, J.jsxs)("div", { className: "head-row", children: [
            a && /* @__PURE__ */ (0, J.jsx)("span", { className: "aside", children: a }),
            /* @__PURE__ */ (0, J.jsx)("span", { className: "spacer" }),
            /* @__PURE__ */ (0, J.jsxs)("span", { className: "end-of-row", children: [
              n,
              u
            ] })
          ] })
        ] }),
        /* @__PURE__ */ (0, J.jsxs)("div", { className: "chat-top", children: [
          o,
          c,
          A && O && /* @__PURE__ */ (0, J.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: O.map((mo, Ka) => /* @__PURE__ */ (0, J.jsx)("button", { type: "button", "aria-pressed": !!h == !!Ka, onClick: () => b(!!Ka), children: mo }, Ka)) })
        ] }),
        Y ? /* @__PURE__ */ (0, J.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, J.jsx)(us, { sizes: z }),
          ie,
          j,
          Tt
        ] }) : /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
          j,
          Tt,
          ie,
          T && /* @__PURE__ */ (0, J.jsx)(us, { sizes: z })
        ] })
      ] })
    ] }),
    m
  ] });
}

// design/react/kit/menu.jsx
var En = D(Zt(), 1);
var Nt = D(R(), 1), ew = /* @__PURE__ */ (0, Nt.jsx)(Ra, { children: /* @__PURE__ */ (0, Nt.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), Xd = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function Qd({ item: t }) {
  let { label: e, run: l, href: a, icon: n, tail: u, danger: i, disabled: o, menu: c, className: s, ...f } = t, p = /* @__PURE__ */ (0, Nt.jsxs)(Nt.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, Nt.jsx)("span", { className: "name", children: e }),
    u && /* @__PURE__ */ (0, Nt.jsx)("span", { className: "tail", children: u })
  ] }), d = { className: dt("nav", i && "danger", s), onClick: l, ...f };
  return a ? /* @__PURE__ */ (0, Nt.jsx)("a", { href: a, ...d, children: p }) : /* @__PURE__ */ (0, Nt.jsx)("button", { type: "button", disabled: o, ...d, ...c ? { "data-menu": "" } : {}, children: p });
}
var iy = (t, e) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((l) => iy(l, t.label)) : [{ ...t, label: e ? t.wide || `${e} ${t.label.toLowerCase()}` : t.label }], Vd = (t) => t.key ?? t.label;
function oy({ items: t }) {
  return /* @__PURE__ */ (0, Nt.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((e, l) => {
    if (e === "-") return [/* @__PURE__ */ (0, Nt.jsx)("li", { role: "separator" }, `-${l}`)];
    let { items: a, wide: n, key: u, ...i } = e;
    return a ? [
      ...iy(e).map((o, c) => {
        if (o === "-") return /* @__PURE__ */ (0, Nt.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${Vd(e)}-${c}`);
        let { items: s, wide: f, key: p, ...d } = o;
        return /* @__PURE__ */ (0, Nt.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, Nt.jsx)(Qd, { item: d }) }, `wide:${d.label}`);
      }),
      /* @__PURE__ */ (0, Nt.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, Nt.jsx)(Qd, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, Nt.jsx)(oy, { items: a })
      ] }, Vd(e))
    ] : [/* @__PURE__ */ (0, Nt.jsx)("li", { children: /* @__PURE__ */ (0, Nt.jsx)(Qd, { item: i }) }, Vd(e))];
  }) });
}
function zn({ label: t, items: e, className: l = "icon-btn", children: a = ew, ...n }) {
  let u = (0, En.useRef)(null), i = (0, En.useRef)(null), o = e.filter(Boolean), c = (s) => s?.getAttribute("aria-expanded") === "true";
  return (0, En.useLayoutEffect)(() => {
    let s = i.current, f = u.current;
    i.current = f, c(f) ? Xd(f) : !f && c(s) && Xd(document);
  }), (0, En.useEffect)(() => () => {
    let s = i.current;
    c(s) && queueMicrotask(() => Xd(document));
  }, []), o.length ? /* @__PURE__ */ (0, Nt.jsxs)(Nt.Fragment, { children: [
    /* @__PURE__ */ (0, Nt.jsx)("button", { ref: u, type: "button", className: l, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: a }),
    /* @__PURE__ */ (0, Nt.jsx)(oy, { items: o })
  ] }) : null;
}

// design/react/kit/panel.jsx
var Ve = D(R(), 1);
function Ze({ label: t, onSubmit: e, children: l }) {
  return /* @__PURE__ */ (0, Ve.jsx)(e ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: e && ((n) => {
    n.preventDefault(), e(n);
  }), children: l });
}
function Fi({ action: t, children: e }) {
  return /* @__PURE__ */ (0, Ve.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, Ve.jsx)("p", { children: e }),
    t
  ] });
}
function Zd({ title: t, className: e, children: l }) {
  return /* @__PURE__ */ (0, Ve.jsxs)("div", { className: dt("empty", e), children: [
    /* @__PURE__ */ (0, Ve.jsx)("h2", { children: t }),
    l
  ] });
}
function Kd({ count: t, said: e = `${t} picked`, onClear: l, children: a }) {
  return /* @__PURE__ */ (0, Ve.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, Ve.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, Ve.jsx)("span", { className: "said", role: "status", children: t ? e : "" }),
    /* @__PURE__ */ (0, Ve.jsxs)("div", { className: "acts", children: [
      a,
      l && /* @__PURE__ */ (0, Ve.jsx)("button", { type: "button", className: "link", onClick: l, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var cy = D(R(), 1);

// design/react/kit/steps.jsx
var $d = D(R(), 1);

// screens/shell.jsx
var Ru = D(R(), 1), El = /* @__PURE__ */ (0, Ru.jsx)("div", { className: "side", "aria-hidden": "true" }), ku = /* @__PURE__ */ (0, Ru.jsx)("span", {});
function Bu(t) {
  try {
    localStorage.getItem(`design-size:${t}`) || localStorage.setItem(`design-size:${t}`, "half");
  } catch {
  }
  return t;
}
var On = () => matchMedia("(max-width: 899px)").matches, zl = (t) => t.down && /* @__PURE__ */ (0, Ru.jsxs)(Fi, { children: [
  /* @__PURE__ */ (0, Ru.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function xa(t, e, l) {
  let a = history.state;
  location.hash === e ? (location.hash = l, history.replaceState({ list: e }, "")) : history.replaceState(a, "", l), t.draw();
}
function Ol(t, e) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", e), t.draw();
}

// screens/decided.jsx
var W = D(R(), 1), qa = { kept: 0, undone: 0 }, Uu = [], Wl = null, Ii = "", Pi = "#decided", Jd = (t) => `${Pi}/${encodeURIComponent(t)}`;
function sy() {
  qa.kept = qa.undone = Uu.length = 0, Wl = null, Ii = "";
}
function fy({ context: t, at: e }) {
  let { now: l, kept: a } = t, n = t.down, u = l?.decided || [], i = u.find((r) => r.id === e.id);
  i?.id === Ii && (Ii = ""), i && Wl?.id !== i.id && (Wl = { id: i.id, since: Date.now() }), e.id && e.id !== Ii && l && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((r) => r.id === e.id) && location.hash === Jd(e.id) && Ol(t, Pi);
  });
  let o = () => !n && (!Wl || Fl.settled(Wl.since, Date.now())), c = (r) => {
    r.repeat && (r.key === "Enter" || r.key === " ") && r.preventDefault();
  }, s = (r) => () => {
    o() && (Wl && (Wl.since = Date.now()), t.tell(r));
  }, f = (r) => xa(t, Pi, Jd(r)), p = (r, v) => s(async () => {
    let y = u.map((T) => T.id), z = y.indexOf(r[0].id);
    for (let T of r)
      await Wd.post("look_over", { decided: T.id, how: v }), qa[v] += 1, v === "kept" && Uu.push(T.id);
    if (!e.id || location.hash !== Jd(e.id)) return;
    let U = new Set(r.map((T) => T.id)), A = [...y.slice(z + 1), ...y.slice(0, z)].find((T) => !U.has(T));
    A ? f(A) : Ol(t, Pi);
  }), d = s(async () => {
    let r = Uu[Uu.length - 1];
    await Wd.post("look_over", { decided: r, how: "again" }), Uu.pop(), qa.kept -= 1, Ii = r, f(r);
  }), h = (r, v, y, z) => /* @__PURE__ */ (0, W.jsx)(_, { "data-f": r, variant: v, disabled: n, onKeyDown: c, onClick: z, children: y }), b = Uu.length > 0 && /* @__PURE__ */ (0, W.jsx)(mt, { "data-f": "oneBack", disabled: n, onKeyDown: c, onClick: d, children: "Back to the one before" }), O = u.filter((r) => !r.undoing), k = qa.kept + qa.undone, m = null;
  if (i) {
    let r = Fl.preview(l, i), v = a.projects.get(i.project)?.name || "", y = i.chat ? /* @__PURE__ */ (0, W.jsx)("a", { className: "btn", href: Fl.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => lw(i.chat, Fl.aboutDecided(i.what, aw[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      o() && (Wl && (Wl.since = Date.now()), t.start(i.project, l.opens[i.stream] ? i.stream : void 0, { words: Fl.aboutDecided(i.what) }));
    });
    m = /* @__PURE__ */ (0, W.jsxs)(
      Ge,
      {
        title: i.what,
        onClose: () => Ol(t, Pi),
        foot: /* @__PURE__ */ (0, W.jsxs)("div", { className: "acts", children: [
          h(`keep:${i.id}`, "needs", "Keep", p([i], "kept")),
          i.undo && h(`undo:${i.id}`, void 0, "Undo", p([i], "undone")),
          y
        ] }),
        children: [
          t.hinted && /* @__PURE__ */ (0, W.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
          /* @__PURE__ */ (0, W.jsx)("p", { className: "muted", children: v }),
          /* @__PURE__ */ (0, W.jsx)("h3", { className: "lp-what", children: i.what }),
          /* @__PURE__ */ (0, W.jsxs)("dl", { className: "pairs", children: [
            /* @__PURE__ */ (0, W.jsx)("dt", { children: "Why" }),
            /* @__PURE__ */ (0, W.jsx)("dd", { children: i.why }),
            /* @__PURE__ */ (0, W.jsx)("dt", { children: "What it changed" }),
            /* @__PURE__ */ (0, W.jsx)("dd", { children: i.changed || "ae didn't note this." }),
            /* @__PURE__ */ (0, W.jsx)("dt", { children: "To undo it" }),
            /* @__PURE__ */ (0, W.jsx)("dd", { children: i.back })
          ] }),
          r && /* @__PURE__ */ (0, W.jsxs)("div", { className: "report", children: [
            /* @__PURE__ */ (0, W.jsx)("p", { className: "muted", children: `Next in ${r.title}` }),
            /* @__PURE__ */ (0, W.jsx)("ol", { children: r.tickets.map((z, U) => /* @__PURE__ */ (0, W.jsxs)("li", { className: z.added ? "added" : void 0, children: [
              z.title,
              z.added && /* @__PURE__ */ (0, W.jsx)("em", { children: "added" })
            ] }, U)) })
          ] }),
          i.undoing && /* @__PURE__ */ (0, W.jsx)("p", { children: `Undo didn't finish, so work on this ticket waits. ${i.undo ? "Press Undo again, or Keep." : "Keep lets it go on."}` }),
          /* @__PURE__ */ (0, W.jsx)("p", { className: "muted", children: i.undo ? "Nothing is deleted: a dropped ticket keeps its text." : "ae can't undo this one safely by itself. Talk about it to change it." })
        ]
      },
      i.id
    );
  }
  return /* @__PURE__ */ (0, W.jsxs)(
    Jl,
    {
      name: "decided",
      side: El,
      bar: ku,
      kind: Bu("decided"),
      banner: zl(t),
      opened: m,
      head: /* @__PURE__ */ (0, W.jsxs)(W.Fragment, { children: [
        /* @__PURE__ */ (0, W.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, W.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(On() && i) && /* @__PURE__ */ (0, W.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, W.jsx)(Ha, { title: `${u.length} left`, children: u.map((r) => /* @__PURE__ */ (0, W.jsx)(Qe, { id: r.id, name: r.what, why: a.projects.get(r.project)?.name || "", tone: "muted", "data-f": `decided:${r.id}`, current: r.id === e.id, onOpen: () => f(r.id) }, r.id)) }) : l && /* @__PURE__ */ (0, W.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, W.jsx)("h2", { children: k ? "That was all of it" : "Nothing to look over" }),
          k > 0 && /* @__PURE__ */ (0, W.jsx)("p", { children: `${qa.kept} kept, ${qa.undone} undone.` }),
          /* @__PURE__ */ (0, W.jsx)("a", { className: "btn", href: "#now", "data-f": "home", children: "Back to Now" })
        ] }),
        /* @__PURE__ */ (0, W.jsxs)("p", { className: "lp-under", children: [
          O.length > 1 && /* @__PURE__ */ (0, W.jsx)(mt, { "data-f": "keepAll", disabled: n, onKeyDown: c, onClick: p(O, "kept"), children: `Keep all ${O.length}` }),
          b
        ] })
      ]
    }
  );
}

// screens/health.jsx
var fs = D(Zt(), 1);
import { about as uw, facts as iw, hundredths as dy, limitOf as ow, PARTS as ss, roughly as Fd, SAYS as my, sizeOf as cw, WRONG_LIMIT as ry } from "../../health-rules.js";
import * as L from "../health.js";
import { say as sw } from "../../kit.js";
import { many as Cn } from "../../rules.js";
var S = D(R(), 1), Id = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, Pd = (t, e) => `#health/${encodeURIComponent(t)}${e ? `/${e}` : ""}`, La = (t) => /* @__PURE__ */ (0, S.jsx)("p", { className: "muted", children: t }), cs = (t) => /* @__PURE__ */ (0, S.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, S.jsx)(Nn, {}),
  " ",
  t
] });
function fw({ all: t }, e) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, S.jsx)(wn, {}) } : t.says?.length ? { why: my[t.says[0].what](t.says[0], t, L.took)[0], mark: /* @__PURE__ */ (0, S.jsx)(wn, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${L.took(t.middle)} in the middle of the last ${Cn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: e ? "ae isn't running." : "Working it out.", mark: e ? null : /* @__PURE__ */ (0, S.jsx)(Nn, {}) };
}
function rw({ all: t }) {
  let e = t && !t.wrong ? Object.values(t.share).reduce((a, n) => a + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !e) return { why: "Nothing merged here yet" };
  let l = dy(ss.map(([a]) => t.share[a]), e);
  return { why: ss.map(([, a], n) => [a, l[n]]).sort((a, n) => n[1] - a[1]).slice(0, 2).map(([a, n]) => `${a} ${n}%`).join(", ") };
}
function dw({ trees: t, clearing: e }) {
  if (e) return { why: `Clearing ${Cn(e, "worktree")}.`, mark: /* @__PURE__ */ (0, S.jsx)(Nn, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, S.jsx)(wn, {}) };
  let l = t.worktrees.filter((a) => !a.why).length;
  return { why: t.worktrees.length ? `${Cn(t.worktrees.length, "worktree")}, ${l} can go` : "None" };
}
var mw = { tests: fw, time: rw, trees: dw }, Hu = 320, xu = 56, _n = 5;
function hw({ runs: t, limit: e }) {
  let l = t.map((o) => o.seconds), a = Math.max(...l, e || 0) || 1, n = (Hu - 2 * _n) / Math.max(1, t.length - 1), u = (o) => (_n + (t.length > 1 ? o * n : Hu - 2 * _n)).toFixed(1), i = (o) => (xu - _n - o / a * (xu - 2 * _n)).toFixed(1);
  return /* @__PURE__ */ (0, S.jsxs)("svg", { className: "spark", viewBox: `0 0 ${Hu} ${xu}`, role: "img", "aria-label": `${Cn(t.length, "run")}, from ${L.took(Math.min(...l))} to ${L.took(Math.max(...l))}. The last took ${L.took(l.at(-1))}.`, children: [
    /* @__PURE__ */ (0, S.jsx)("line", { className: "floor", x1: "0", x2: Hu, y1: xu - _n, y2: xu - _n }),
    e > 0 && /* @__PURE__ */ (0, S.jsx)("line", { className: "limit", x1: "0", x2: Hu, y1: i(e), y2: i(e) }),
    /* @__PURE__ */ (0, S.jsx)("polyline", { points: l.map((o, c) => `${u(c)},${i(o)}`).join(" ") }),
    /* @__PURE__ */ (0, S.jsx)("circle", { cx: u(t.length - 1), cy: i(l.at(-1)), r: "4" }),
    l.map((o, c) => /* @__PURE__ */ (0, S.jsx)("rect", { className: "hit", x: (u(c) - n / 2).toFixed(1), y: "0", width: Math.min(n, Hu).toFixed(1), height: xu, children: /* @__PURE__ */ (0, S.jsx)("title", { children: `${L.took(o)}, run ${c + 1} of ${t.length}` }) }, c))
  ] });
}
function pw({ context: t, project: e, limit: l, typed: a }) {
  let n = a ?? (l || "");
  return /* @__PURE__ */ (0, S.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = ow(String(n).trim());
    i ? L.setLimit(e, i) : (L.ui.limitWrong = e, sw(ry), t.draw());
  }, children: [
    /* @__PURE__ */ (0, S.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, S.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      L.type(e, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, S.jsx)(_, { type: "submit", disabled: t.down, children: l ? "Change it" : "Set it" }),
    l > 0 && /* @__PURE__ */ (0, S.jsx)(_, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => L.setLimit(e, 0), children: "No limit" }),
    L.ui.limitWrong === e && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: ry })
  ] });
}
function vw({ context: t, project: e, all: l, typed: a }) {
  let { runs: n, limit: u } = l, i = n.map((c) => c.seconds), o = L.ui.shownRuns === e;
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    l.says?.length > 0 && /* @__PURE__ */ (0, S.jsxs)("div", { className: "lp-says", children: [
      l.says.map((c) => {
        let [s, f] = my[c.what](c, l, L.took);
        return /* @__PURE__ */ (0, S.jsxs)("p", { children: [
          /* @__PURE__ */ (0, S.jsx)("b", { children: s }),
          f
        ] }, c.what);
      }),
      /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "askhealth", disabled: t.down, onClick: () => L.haveLookedInto(e, l), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsxs)("p", { children: [
        /* @__PURE__ */ (0, S.jsx)("b", { children: L.took(l.middle) }),
        ` is the middle of the last ${Cn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, S.jsx)("b", { children: L.took(l.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, S.jsx)(hw, { runs: n, limit: u }),
      La(`First ${L.took(i[0])}, last ${L.took(i.at(-1))}, fastest ${L.took(Math.min(...i))}, slowest ${L.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${L.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, S.jsxs)("div", { children: [
        /* @__PURE__ */ (0, S.jsxs)(mt, { muted: !0, "data-f": "eachrun", "aria-expanded": o, onClick: () => {
          L.ui.shownRuns = o ? "" : e, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, S.jsx)(tl, {})
        ] }),
        o && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
          La("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, S.jsx)("ul", { className: "runs", children: [...i].reverse().map((c, s) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
            /* @__PURE__ */ (0, S.jsx)("span", { children: s ? `${s + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, S.jsx)("span", { children: L.took(c) })
          ] }, s)) })
        ] })
      ] })
    ] }) : La("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, S.jsx)(pw, { context: t, project: e, limit: u, typed: a })
  ] });
}
function gw({ all: { share: t, pieces: e } }) {
  let l = Object.values(t).reduce((n, u) => n + u, 0);
  if (!e || !l) return La("Nothing was merged here yet that ae kept all the times of.");
  let a = dy(ss.map(([n]) => t[n]), l);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("p", { children: e > 1 ? `The last ${e} merged pieces of work, from proposed to merged. They took ${Fd(l / e)} on average.` : `The one merged piece of work, from proposed to merged. It took ${Fd(l)}.` }),
    /* @__PURE__ */ (0, S.jsx)("ul", { className: "shares", children: ss.map(([n, u], i) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
      /* @__PURE__ */ (0, S.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, S.jsx)("i", { style: { width: `${t[n] / l * 100}%` } }) }),
      /* @__PURE__ */ (0, S.jsx)("span", { children: `${a[i]}%` }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "muted", children: Fd(t[n] / e) })
    ] }, n)) }),
    La("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function yw({ context: t, project: e, one: l, on: a, looking: n }) {
  let u = /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("small", { children: iw(l) }),
    /* @__PURE__ */ (0, S.jsx)("small", { id: `about-${l.id}`, children: l.why || uw(l) })
  ] });
  return l.why ? /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)("b", { children: l.name }),
    u
  ] }) : /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)(
      Xe,
      {
        "data-f": `tree${l.id}`,
        "aria-describedby": `about-${l.id}`,
        checked: a.has(l.id),
        disabled: t.down || L.ui.sure === e || n,
        onChange: (i) => L.tick(e, l, i),
        children: /* @__PURE__ */ (0, S.jsx)("b", { children: l.name })
      }
    ),
    u
  ] });
}
function bw({ context: t, project: e, going: l }) {
  let a = l.length === 1, n = l.filter((o) => o.branch_goes), u = l.some((o) => o.origin_goes), i = n.length ? ` ${a ? "Its branch goes" : n.length < l.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, S.jsxs)(Ze, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, S.jsxs)("p", { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: `Delete ${a ? "this folder" : `these ${l.length} folders`} for good? ` }),
      `${l.map((o) => o.name).join(", ")}, with all that's in ${a ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, S.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "nevermind", onClick: () => {
        L.ui.sure = "", t.draw(), L.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "clearsure", disabled: t.down, onClick: () => L.clear(e, l.map((o) => o.id)), children: a ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function Sw({ context: t, project: e, trees: l, looking: a, clearing: n, came: u, ticked: i }) {
  let o = u && /* @__PURE__ */ (0, S.jsx)("ul", { className: "bullets", children: u.map((m) => /* @__PURE__ */ (0, S.jsx)("li", { children: m }, m)) });
  if (n) return cs(`Clearing ${Cn(n, "worktree")}. ae looks at each again first.`);
  if (!l) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    cs("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let c = a ? cs("Looking again.") : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(mt, { "data-f": "treesagain", disabled: t.down, onClick: () => L.lookAgain(e), children: "Look again" }) });
  if (l.wrong) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: `They couldn't be looked at. ${l.wrong}` }),
    c
  ] });
  let { worktrees: s, problems: f } = l, p = s.filter((m) => !m.why), d = s.filter((m) => m.why), h = s.reduce((m, r) => m + r.size, 0), b = s.every((m) => m.whole), O = p.filter((m) => i.has(m.id)), k = (m) => /* @__PURE__ */ (0, S.jsx)(yw, { context: t, project: e, one: m, on: i, looking: a }, m.id);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: s.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: Cn(s.length, "worktree") }),
      `, ${cw(h, b)}${b || h >= 1e6 ? " together" : ""}. ${p.length ? `${p.length} can go.` : "None can go now."}`
    ] }) : f.length ? "ae could look at none of them." : "There are none of this project in your projects folder." }),
    s.length + f.length > 0 && c,
    f.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "ae couldn't look at these" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: f.map((m) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
        /* @__PURE__ */ (0, S.jsx)("b", { children: m.name }),
        /* @__PURE__ */ (0, S.jsx)("small", { children: m.why })
      ] }, m.name)) })
    ] }),
    p.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: p.map(k) }),
      L.ui.sure === e && O.length ? /* @__PURE__ */ (0, S.jsx)(bw, { context: t, project: e, going: O }) : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "cleartrees", disabled: t.down || !O.length || a, onClick: () => {
        L.ui.sure = e, t.draw(), L.focus("nevermind");
      }, children: O.length ? `Clear the ${O.length} ticked` : "Nothing is ticked" }) }),
      La("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    d.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: d.map(k) })
    ] })
  ] });
}
function hy({ context: t, at: e, back: l }) {
  let a = t.kept.projects.get(e.project), n = [...t.kept.projects.values()].filter((f) => L.withRepo(f) || f.id === e.project), u = a && Id[e.open] ? e.open : "";
  a && queueMicrotask(() => L.wanted(e.project, !0));
  let i = () => Ol(t, Pd(e.project));
  u !== "trees" && (L.ui.sure = "");
  let o = (0, fs.useRef)(null);
  (0, fs.useEffect)(() => {
    if (!a) return;
    let f = o.current;
    o.current = { project: e.project, part: u }, !u && !f?.part && f?.project !== e.project && document.querySelector(`#screens [data-row="${e.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [e.project, u, !!a]);
  let c = u && L.of(e.project), s = null;
  if (u) {
    let { all: f } = c, p = u === "trees" ? /* @__PURE__ */ (0, S.jsx)(Sw, { context: t, project: e.project, ...c }) : t.down && (!f || f.wrong) ? La("ae isn't running.") : f ? f.wrong ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("p", { children: `It couldn't be worked out. ${f.wrong}` }),
      /* @__PURE__ */ (0, S.jsx)(_, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => L.again(e.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, S.jsx)(vw, { context: t, project: e.project, all: f, typed: c.typed }) : /* @__PURE__ */ (0, S.jsx)(gw, { all: f }) : cs("Working it out.");
    s = /* @__PURE__ */ (0, S.jsxs)(Ge, { title: Id[u], aside: a.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      p
    ] }, `${e.project}/${u}`);
  }
  return /* @__PURE__ */ (0, S.jsxs)(
    Jl,
    {
      name: "health",
      side: El,
      bar: ku,
      kind: Bu("health"),
      banner: zl(t),
      opened: s,
      head: /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
        /* @__PURE__ */ (0, S.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: l, children: "\u2039" }),
        /* @__PURE__ */ (0, S.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !a && t.ready && La("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((f) => {
          let p = L.of(f.id);
          return /* @__PURE__ */ (0, S.jsx)(Ha, { title: f.name, children: Object.entries(Id).map(([d, h]) => {
            let b = mw[d](p, t.down);
            return /* @__PURE__ */ (0, S.jsx)(
              Qe,
              {
                id: `${f.id}/${d}`,
                name: h,
                why: b.why,
                tone: b.tone || "muted",
                mark: b.mark,
                "data-f": `health:${f.id}:${d}`,
                current: f.id === e.project && d === u,
                onOpen: () => xa(t, Pd(e.project), Pd(f.id, d))
              },
              d
            );
          }) }, f.id);
        })
      ]
    }
  );
}

// screens/new.jsx
import * as gy from "../../api.js";
import { draft as al, drafts as ue, say as yy } from "../../kit.js";
import { route as Nw } from "../chat-rules.js";
import { talk as ww } from "../now-rules.js";
var V = D(R(), 1), eo = "new", rs = "new:where", to = "new:tries", qu = "new:for", tm = "new:mode", ja = {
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
}, Tw = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], ll = !1, Ya = "", lo = !1, Ga = "", ao = "", em = !1;
async function by(t, e, l, a, n) {
  ll = !0, t.draw();
  let u = JSON.stringify(a), i = ue[to]?.[u] || crypto.randomUUID();
  al(to, { ...ue[to], [u]: i });
  let o, c = await t.tell(async () => {
    o = await gy.post(e, { ...l, once: i }), t.merge({ conversations: [o] });
  });
  if (ll = !1, c) {
    let { [u]: s, ...f } = ue[to] || {};
    al(to, Object.keys(f).length ? f : ""), n();
  }
  t.draw(), c && Nw(location.hash).view === "new" && (location.hash = ww(o.id));
}
var Sy = (t) => t.kept.projects.has(ue[rs]) ? ue[rs] : [...t.kept.projects.keys()][0] || "";
async function py(t) {
  let e = String(ue[eo] || "").trim(), l = Sy(t);
  if (!(ll || !l)) {
    if (ao = "words", lo = !e, lo) {
      t.draw(), yy("There's nothing in it yet."), lm();
      return;
    }
    al(rs, l), await by(t, "start_chat", { project: l, words: e }, [l, e], () => al(eo, ""));
  }
}
async function vy(t, e) {
  let l = String(ue[ja[e].words] || "").trim() || ja[e].otherwise || "", a = t.kept.projects.has(ue[qu]) ? ue[qu] : "", n = e === "bug" && ue[tm] || "prove";
  if (!ll) {
    if (ao = e, Ga = !a && "Choose a project." || !l && ja[e].none || "", Ga) {
      t.draw(), yy(Ga), document.getElementById(`new-${a ? "what" : "project"}-${e}`)?.focus();
      return;
    }
    await by(t, "start_flow", { project: a, kind: e, words: l, mode: n }, e === "bug" ? [e, n, a, l] : [e, a, l], () => {
      al(ja[e].words, ""), al(qu, ""), Ya = "";
    });
  }
}
function Ew({ context: t, kind: e, told: l }) {
  let a = ja[e], n = ue[tm] || "prove", u = t.kept.projects.has(ue[qu]) ? ue[qu] : "", i = (o, c, s) => /* @__PURE__ */ (0, V.jsx)(Xe, { radio: !0, name: "new-mode", value: o, hint: s, checked: n === o, disabled: ll, onChange: () => {
    al(tm, o), t.draw();
  }, children: c });
  return /* @__PURE__ */ (0, V.jsxs)("form", { className: "setup", onSubmit: (o) => {
    o.preventDefault(), vy(t, e);
  }, children: [
    /* @__PURE__ */ (0, V.jsx)("label", { htmlFor: `new-project-${e}`, children: "Project" }),
    /* @__PURE__ */ (0, V.jsxs)("select", { className: "field", id: `new-project-${e}`, value: u, disabled: ll, onChange: (o) => {
      al(qu, o.target.value), Ga = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, V.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((o) => /* @__PURE__ */ (0, V.jsx)("option", { value: o.id, children: o.name }, o.id))
    ] }),
    /* @__PURE__ */ (0, V.jsx)("label", { htmlFor: `new-what-${e}`, children: a.ask }),
    /* @__PURE__ */ (0, V.jsx)(
      Wi,
      {
        rows: 2,
        id: `new-what-${e}`,
        placeholder: a.hint,
        value: ue[a.words] || "",
        readOnly: ll,
        onChange: (o) => {
          al(a.words, o), Ga = "", t.draw();
        },
        onKeyDown: (o) => {
          o.key !== "Enter" || o.shiftKey || o.nativeEvent?.isComposing || On() || (o.preventDefault(), o.repeat || vy(t, e));
        }
      }
    ),
    e === "bug" && /* @__PURE__ */ (0, V.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, V.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: `Steps: ${a.steps}.` }),
    l && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: l }),
    /* @__PURE__ */ (0, V.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, V.jsx)(_, { type: "submit", variant: "go", "aria-disabled": ll, children: "Start" }) })
  ] });
}
function Ny({ context: t, back: e }) {
  let l = [...t.kept.projects.values()], a = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!Ya && ao === Ya, u = lo && "There's nothing in it yet." || (n ? "" : a), i = /* @__PURE__ */ (0, V.jsx)(Ge, { title: "Flows", children: Tw.map(([o, c]) => /* @__PURE__ */ (0, V.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, V.jsx)("h2", { children: o }),
    /* @__PURE__ */ (0, V.jsx)("div", { children: c.length ? c.map(([s, f, p]) => /* @__PURE__ */ (0, V.jsxs)("div", { children: [
      /* @__PURE__ */ (0, V.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${s}`,
          disabled: !(s in ja) || !l.length,
          "aria-expanded": s in ja ? Ya === s : void 0,
          onClick: () => {
            Ya = Ya === s ? "" : s, Ga = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, V.jsxs)("b", { children: [
              f,
              !(s in ja) && /* @__PURE__ */ (0, V.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, V.jsx)("span", { children: p })
          ]
        }
      ),
      Ya === s && /* @__PURE__ */ (0, V.jsx)(Ew, { context: t, kind: s, told: ao === s ? Ga || (n ? a : "") : "" })
    ] }, s)) : /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, o)) });
  return /* @__PURE__ */ (0, V.jsxs)(
    Gd,
    {
      name: "new",
      side: El,
      title: "New",
      kind: "writeup",
      onBack: e,
      banner: zl(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: em,
      onTurn: (o) => {
        em = o, t.draw();
      },
      below: ({ size: o }) => /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
        o === "full" && (t.now ? u : a) && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : a }),
        t.now && (l.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, V.jsx)("div", { onSubmit: () => {
            String(ue[eo] || "").trim() || py(t);
          }, children: /* @__PURE__ */ (0, V.jsx)(
            Ud,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: ue[eo] || "",
              disabled: ll,
              onChange: (c) => {
                ll || (al(eo, c), lo = !1, t.draw());
              },
              onSend: () => py(t),
              to: /* @__PURE__ */ (0, V.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: Sy(t), disabled: ll, onChange: (c) => {
                al(rs, c.target.value), t.draw();
              }, children: l.map((c) => /* @__PURE__ */ (0, V.jsx)("option", { value: c.id, children: c.name }, c.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, V.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, V.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, V.jsx)(_, { onClick: () => t.newProject(), children: "New project" })
        ] }))
      ] }),
      children: [
        /* @__PURE__ */ (0, V.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", children: a }),
        /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        u && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: u })
      ]
    }
  );
}
function wy() {
  Ya = "", lo = !1, em = !1, Ga = ao = "";
}
var lm = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var Vy = D(Zt(), 1);
import { talk as Vw } from "../lead-chat.js";
import * as Za from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as Uw } from "../design.js";
import { clock as Hw } from "../../kit.js";
import { talk as ky } from "../lead-chat.js";
import { talk as By } from "../now-rules.js";
import * as Ct from "../live-rules.js";

// screens/plan/store.js
var sm = {};
N1(sm, {
  address: () => Lu,
  answer: () => Bt,
  ctx: () => Yt,
  draw: () => K,
  everyList: () => uo,
  forget: () => um,
  jot: () => om,
  jotted: () => cm,
  listOf: () => Gu,
  move: () => wt,
  on: () => Me,
  pause: () => Yu,
  pick: () => ms,
  send: () => ht,
  show: () => im,
  shut: () => Il,
  stale: () => Qa,
  step: () => io,
  targets: () => _l,
  toggle: () => An,
  ui: () => E,
  where: () => ju
});
import * as Xa from "../../api.js";
import { say as Ow } from "../../kit.js";
var _w = 3e4, Cw = 3e3, nl = /* @__PURE__ */ new Map(), nm = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = nm(), ds = /* @__PURE__ */ new Map(), Me = "", Yt = null, am = !1, no = 0, K = () => Yt.draw(), Bt = () => nl.get(Me)?.answer || null, Lu = (t, e) => `#plan/${encodeURIComponent(t)}${e ? `/${encodeURIComponent(e)}` : ""}`;
async function Aw(t) {
  nl.set(t, { ...nl.get(t), asked: Date.now() });
  try {
    let e = await Xa.get("live", { project: t });
    nl.get(t).asked !== -1 && nl.set(t, { asked: Date.now(), answer: e });
  } catch (e) {
    e instanceof Xa.Down || nl.set(t, { asked: Date.now(), answer: { ...nl.get(t).answer || { builds: null }, problem: e.message } });
  }
  K();
}
function Qa(t) {
  let e = nl.get(t);
  e && nl.set(t, { ...e, asked: 0 });
}
function um() {
  E = nm(), Me = "", clearTimeout(no), no = 0;
}
function im(t, e, l = "") {
  Yt = t, e !== Me && (E = nm(), Me = e), l !== E.open && (E.open = l, E.edit = null);
  let a = nl.get(e);
  !Yt.down && Yt.ready && (!a || Date.now() - a.asked >= _w) && Aw(e);
  let n = Bt(), u = (i) => i === "looking" || i === "planning";
  !no && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (no = setTimeout(() => {
    no = 0, Qa(e), K();
  }, Cw));
}
function An(t) {
  E.open === t ? Il() : xa(Yt, Lu(Me), Lu(Me, t));
}
var Il = () => Ol(Yt, Lu(Me));
function om(t) {
  return ds.has(t) || ds.set(t, { title: "", label: "" }), ds.get(t);
}
var cm = (t) => ds.set(t, { title: "", label: "" });
async function ht(t, e) {
  if (am) return !1;
  am = !0;
  let l = Me, a = !1;
  try {
    let n = await Xa.post(t, { project: l, ...e });
    nl.set(l, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? e.to : "" }, a = !0;
  } catch (n) {
    E.receipt = { words: n instanceof Xa.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? e.press : "" }, Qa(l);
  }
  return am = !1, Ow(E.receipt.words), K(), a;
}
async function wt(t, e, l = {}) {
  await ht("live_move", { tickets: t, to: e, ...l }) && (E.picked.clear(), t.includes(E.open) ? Il() : K());
}
var Yu = async (t, e) => {
  try {
    await Xa.post(e ? "resume" : "pause", t);
  } catch (l) {
    E.receipt = { words: l.message, bad: !0 };
  }
  Qa(Me), K();
}, Ty = () => Bt().running || [], uo = () => [...Ty().map((t) => [t.id, t.tickets]), ...Bt().builds.map((t) => [t.id, t.tickets]), ["backlog", Bt().backlog]], _l = () => [...Ty(), ...Bt().builds], ju = (t) => uo().find(([, e]) => e.some((l) => l.id === t))?.[0], Gu = (t) => uo().find(([e]) => e === t)?.[1] || [];
function io(t, e) {
  let l = ju(t), a = Gu(l), n = a.findIndex((o) => o.id === t), u = n + e;
  if (u < 0 || u >= a.length) return;
  let i = a[e < 0 ? u : u + 1]?.id;
  wt([t], l, i ? { before: i } : {});
}
function ms(t, e) {
  e ? E.picked.add(t) : E.picked.delete(t), K();
}

// screens/plan/parts.jsx
var Xu = D(R(), 1);
function Va(t, e, l, a) {
  let n = l.filter(Boolean).map(([u, i, o]) => ({ label: u, "data-f": o, run: () => {
    i(), K();
  } }));
  return a ? /* @__PURE__ */ (0, Xu.jsxs)(zn, { label: e, items: n, className: "btn", "data-f": t, children: [
    a,
    /* @__PURE__ */ (0, Xu.jsx)(tl, {})
  ] }) : /* @__PURE__ */ (0, Xu.jsx)(zn, { label: e, items: n, "data-f": t });
}
var Cl = ({ into: t, name: e, f: l, rows: a, onWords: n, ...u }) => /* @__PURE__ */ (0, Xu.jsx)(Wi, { rows: a, "data-f": l, value: t[e], onChange: (i) => {
  t[e] = i, n ? n() : K();
}, ...u }), fm = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as Pl from "../live-rules.js";
var H = D(R(), 1), Dw = (t) => (e) => {
  e.dataTransfer.setData("text/plain", `ticket:${t}`), e.dataTransfer.effectAllowed = "move";
}, dm = (t) => {
  let [e, l] = String(t.dataTransfer.getData("text/plain")).split(":");
  return e === "ticket" ? l : "";
}, Ey = (t) => t?.querySelectorAll(".grip").forEach((e) => e.setAttribute("draggable", "true")), rm = (t, e) => t.currentTarget.parentNode.classList[e ? "add" : "remove"]("drop-here"), zy = (t) => ({ picked: E.picked.has(t.id), onPick: (e) => ms(t.id, e), pickLabel: `Select ${t.title}` });
function Oy({ t, list: e }) {
  let l = e === "backlog" ? null : Bt().builds.find((u) => u.id === e), a = [..._l().map((u) => [u.name, () => wt([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => wt([t.id], "new"), `add:${t.id}:new`]], n = !l && !E.selecting && !t.minutes && (_l().length ? Va(`add:${t.id}`, `Add ${t.title} to a build`, a, "Add to\u2026") : /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `start:${t.id}`, onClick: () => wt([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, H.jsx)(
    Qe,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, H.jsx)(Ua, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [Pl.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? Pl.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && zy(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? ms(t.id, !E.picked.has(t.id)) : An(t.id);
      },
      draggable: !0,
      onDragStart: Dw(t.id),
      onDragOver: (u) => {
        u.preventDefault(), rm(u, !0);
      },
      onDragLeave: (u) => rm(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), rm(u, !1);
        let i = dm(u);
        i && i !== t.id && wt([i], e, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), io(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var Mw = { merged: /* @__PURE__ */ (0, H.jsx)(Ua, { state: "done" }), building: /* @__PURE__ */ (0, H.jsx)(Nn, {}), held: /* @__PURE__ */ (0, H.jsx)(wn, {}) };
function _y({ t, b: e }) {
  return /* @__PURE__ */ (0, H.jsx)(
    Qe,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, H.jsx)(Ua, { state: "paused" }) : Mw[t.state] || /* @__PURE__ */ (0, H.jsx)(Ua, { state: "todo" }),
      why: [Pl.state(t, e), Pl.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && An(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && zy(t),
      current: E.open === t.id,
      onOpen: () => An(t.id)
    }
  );
}
var Cy = ({ t }) => !t.tried && /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `right:${t.id}`, onClick: () => ht("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `wrong:${t.id}`, onClick: () => ht("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), Ay = (t) => (e, l, a) => () => {
  E.edit = { ticket: t.id, mode: e, name: l, text: a, was: { title: t.title, text: t.text } }, K();
}, Dy = (t) => Object.entries(Pl.LABELS).filter(([e]) => e !== t.type).map(([e, l]) => [`Label: ${l}`, () => ht("live_edit", { ticket: t.id, label: e }), `lb:${e}`]);
function kw(t, e, l) {
  let a = Gu(e), n = a.findIndex((f) => f.id === t.id), u = l ? a.slice(n).map((f) => f.id) : [], i = _l().filter((f) => f.id !== e), o = l && Bt().builds.at(-1) === l, c = [
    ...i.map((f) => [f.name, () => wt([t.id], f.id), `to:${f.id}`]),
    l && o && a.length > 1 && ["A follow-up build", () => wt([t.id], "new", { after: e }), "tonext"],
    !l && ["A new build", () => wt([t.id], "new"), "tonew"],
    l && ["Backlog", () => wt([t.id], "backlog", { top: !0 }), "toback"]
  ], s = Ay(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => wt([t.id], e, { top: !0 }), "top"],
      n > 0 && ["Move up", () => io(t.id, -1), "up"],
      n < a.length - 1 && ["Move down", () => io(t.id, 1), "down"],
      ["Split in two", s("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      l && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => wt(u, "new", { after: e }), "here"],
      ...Dy(t),
      ["Drop", () => ht("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
      /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `editw:${t.id}`, onClick: s("edit", t.title, t.text), children: "Edit" }),
      Va(`v:${t.id}`, `Move ${t.title}`, c, l ? "Move" : "Add to")
    ] })
  };
}
function Bw(t, e) {
  let l = Ay(t), a = t.held && /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
      a,
      /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, H.jsx)(Cy, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
        a,
        /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => Yu({ task: t.task }, t.paused), "pause"],
        ["Edit words", l("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `stop:${t.id}`, onClick: () => ht("live_stop", { build: e.id, ticket: t.id }), children: `Stop and move to ${e.follow}` })
    };
  let n = [
    ..._l().filter((o) => o.id !== e.id).map((o) => [o.name, () => wt([t.id], o.id), `to:${o.id}`]),
    ["A follow-up build", () => wt([t.id], "new", { after: e.id }), "tonext"],
    ["Backlog", () => wt([t.id], "backlog", { top: !0 }), "toback"]
  ], u = e.tickets.findIndex((o) => o.id === t.id), i = e.tickets.slice(u).filter((o) => ["waiting", "new", "held"].includes(o.state)).map((o) => o.id);
  return {
    words: a,
    more: [
      ["Split in two", l("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => wt(i, "new", { after: e.id }), "here"],
      ...Dy(t),
      ["Drop", () => ht("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
      /* @__PURE__ */ (0, H.jsx)(_, { "data-f": `editw:${t.id}`, onClick: l("edit", t.title, t.text), children: "Edit" }),
      Va(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function mm(t) {
  let e = Bt();
  for (let a of e.running || []) {
    let n = a.tickets.find((u) => u.id === t);
    if (n) return { t: n, running: a, where: a.name };
  }
  for (let a of e.builds) {
    let n = a.tickets.find((u) => u.id === t);
    if (n) return { t: n, build: a, key: a.id, where: a.name };
  }
  let l = e.backlog.find((a) => a.id === t);
  if (l) return { t: l, key: "backlog", where: "Backlog" };
  for (let a of e.finished || []) {
    let n = a.tickets.find((u) => u.id === t);
    if (n) return { t: n, finished: a, where: a.name };
  }
  return null;
}
function My({ found: t, project: e, talk: l }) {
  let { t: a, running: n, build: u, key: i, finished: o } = t, c = E.edit?.ticket === a.id, s = o ? { words: /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: Pl.state({ ...a, state: "merged" }, o) }), more: [], acts: a.tried ? null : /* @__PURE__ */ (0, H.jsx)(Cy, { t: a }) } : n ? Bw(a, n) : kw(a, i, u);
  return /* @__PURE__ */ (0, H.jsx)(
    Ge,
    {
      title: a.title,
      onClose: Il,
      actions: !c && s.more.some(Boolean) ? Va(`m:${a.id}`, `More for ${a.title}`, s.more) : null,
      foot: !c && /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
        s.acts,
        /* @__PURE__ */ (0, H.jsx)(_, { variant: "quiet", "data-f": "talkpane", onClick: l, children: "Talk to the lead" })
      ] }),
      children: /* @__PURE__ */ (0, H.jsxs)("div", { className: "reading", children: [
        /* @__PURE__ */ (0, H.jsxs)("p", { className: "meta", children: [
          e,
          " \xB7 ",
          t.where
        ] }),
        c ? /* @__PURE__ */ (0, H.jsx)(Rw, { t: a }) : /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
          /* @__PURE__ */ (0, H.jsx)("p", { children: a.text || "No words yet." }),
          s.words
        ] })
      ] })
    }
  );
}
function Rw({ t }) {
  let e = E.edit.mode === "split", l = E.edit;
  return /* @__PURE__ */ (0, H.jsxs)("form", { className: "lp-more", onSubmit: async (n) => {
    n.preventDefault();
    let u = l.name.trim(), i = l.text.trim();
    if (!u || e && !i) {
      E.receipt = { words: e ? "Both parts need a title." : "A ticket needs a title.", bad: !0 }, K();
      return;
    }
    let o = e ? null : { ...u !== l.was.title && { title: u }, ...i !== l.was.text.trim() && { text: i } };
    if (o && !Object.keys(o).length) {
      E.edit = null, K();
      return;
    }
    await ht(e ? "live_split" : "live_edit", { ticket: t.id, ...e ? { first: u, second: i } : o }) && (E.edit = null, K());
  }, children: [
    /* @__PURE__ */ (0, H.jsxs)("label", { children: [
      /* @__PURE__ */ (0, H.jsx)("span", { className: "muted", children: e ? "First part" : "Title" }),
      /* @__PURE__ */ (0, H.jsx)(Cl, { into: l, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, H.jsxs)("label", { children: [
      /* @__PURE__ */ (0, H.jsx)("span", { className: "muted", children: e ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, H.jsx)(Cl, { into: l, name: "text", f: "edit:text", rows: e ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, H.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, H.jsx)(_, { "data-f": "editok", variant: "go", type: "submit", children: e ? "Split" : "Save" }),
      /* @__PURE__ */ (0, H.jsx)(_, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, K();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var w = D(R(), 1);
function hm({ tickets: t, list: e, none: l }) {
  return /* @__PURE__ */ (0, w.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      ref: Ey,
      onDragOver: (a) => a.preventDefault(),
      onDragStart: (a) => {
        if (!a.target.classList?.contains("grip")) return;
        let n = a.target.closest("[data-row]");
        a.dataTransfer.setData("text/plain", `ticket:${n.dataset.row}`), a.dataTransfer.effectAllowed = "move", a.dataTransfer.setDragImage?.(n, 0, 0);
      },
      onDrop: (a) => {
        a.preventDefault();
        let n = dm(a), u = a.target.closest?.("[data-row]")?.dataset.row;
        n && n !== u && wt([n], e, u ? { before: u } : {});
      },
      children: t.length ? t.map((a) => /* @__PURE__ */ (0, w.jsx)(Oy, { t: a, list: e }, a.id)) : /* @__PURE__ */ (0, w.jsx)("li", { className: "muted", children: l })
    }
  );
}
var oo = () => {
  E.panel = null, K();
}, Ry = (t) => /* @__PURE__ */ (0, w.jsx)(_, { "data-f": t, variant: "quiet", onClick: oo, children: "Keep it as it is" }), Uy = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([e, l]) => /* @__PURE__ */ (0, w.jsx)(Xe, { radio: !0, name: "lp-to", "data-f": `to:${e}`, checked: E.panel.to === e, onChange: () => {
  E.panel.to = e, K();
}, children: l }, e));
function xw({ b: t }) {
  let e = E.panel, l = Ct.plural(t.tickets.length);
  return /* @__PURE__ */ (0, w.jsxs)(Ze, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `Nothing has merged. ${l} not started.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${l}, goes` }),
      Uy("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await ht("live_cancel", { build: t.id, to: e.to }) && oo();
      }, children: "Cancel the build" }),
      Ry("keepit")
    ] })
  ] });
}
function qw({ b: t }) {
  let e = E.panel, l = (i) => t.tickets.filter((o) => o.state === i).length, a = l("merged"), n = l("building"), u = t.tickets.length - a - n;
  return /* @__PURE__ */ (0, w.jsxs)(Ze, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: a ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: [a ? `${Ct.plural(a)} merged, and stay merged.` : "Nothing has merged.", n ? `${Ct.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${Ct.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${Ct.plural(n + u)}, goes` }),
      Uy(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await ht("live_finish", { build: t.id, to: e.to }) && oo();
      }, children: a ? "Finish here" : "Cancel the build" }),
      Ry("keepit")
    ] })
  ] });
}
function Lw({ b: t }) {
  let e = E.edit;
  return /* @__PURE__ */ (0, w.jsxs)(Ze, { onSubmit: async (l) => {
    l.preventDefault(), await ht("live_rename", { build: t.id, name: e.name, outcome: e.outcome }) && (E.edit = null, K());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Cl, { into: e, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, w.jsx)(Cl, { into: e, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, K();
      }, children: "Not now" })
    ] })
  ] });
}
function Hy({ b: t }) {
  let e = Bt().backlog, l = t.review ? t.review.look : t.look;
  if (!e.length || l === "looking" || l === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, w.jsx)(mt, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, K();
  }, children: "+ Add from the backlog" }) });
  let a = E.picking.ids;
  return /* @__PURE__ */ (0, w.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, w.jsx)("ul", { children: e.map((n) => /* @__PURE__ */ (0, w.jsx)("li", { children: /* @__PURE__ */ (0, w.jsxs)(Xe, { "data-f": `p:${n.id}`, checked: a.has(n.id), onChange: (u) => {
      u ? a.add(n.id) : a.delete(n.id), K();
    }, children: [
      /* @__PURE__ */ (0, w.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, w.jsxs)("span", { className: "muted", children: [
        " ",
        Ct.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = e.filter((u) => a.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? wt(n, t.id) : K();
      }, children: a.size ? `Add ${a.size}` : "Add" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, K();
      }, children: "Not now" })
    ] })
  ] });
}
function xy(t, e) {
  let l = !e && !Bt().running?.length, a = () => ht("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `start:${t.id}`, variant: l ? "needs" : void 0, onClick: () => ht("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: a, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `plan:${t.id}`, variant: "needs", onClick: a, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `retry:${t.id}`, onClick: a, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", K(), fm(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function qy({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, w.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (e) => {
    e.preventDefault();
    let l = E.words.trim();
    if (!l) {
      fm(`reply:${t.id}`)?.focus();
      return;
    }
    await ht("live_answer", { build: t.id, words: l }) && (E.answering = null, E.words = "", K());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Cl, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var Ly = (t) => () => {
  let e = Yt.kept.design_sets.get(t.design.set);
  e && Uw(e, t.design.key);
}, Yy = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], Yw = (t, e) => /* @__PURE__ */ (0, w.jsx)(mt, { "data-f": e, onClick: () => {
  location.hash = By(t);
}, children: "Open its chat" }), jw = "The design is being changed. This build waits for your sign-off.", jy = (t) => t.redesign && /* @__PURE__ */ (0, w.jsxs)("p", { className: "muted", children: [
  jw,
  " ",
  Yw(t.design_chat, `signat:${t.id}`)
] });
function Gy({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let e = _l().filter((l) => l.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, w.jsxs)(Ze, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: Ct.redesign(e) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `redo:${t.id}`, onClick: async () => {
        await ht("live_redesign", { build: t.id }) && oo();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: oo, children: "Keep the design" })
    ] })
  ] });
}
function Gw({ b: t }) {
  if (!t.gone?.length) return null;
  let e = Ct.without(t), l = t.gone.length === 1 && Bt().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((o) => o.id === t.gone[0].id)), a = async (u) => {
    await ht("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, K());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, w.jsxs)(Ze, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(Kl, {}),
      " ",
      e.asks
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: e.agreed }),
    t.without && /* @__PURE__ */ (0, w.jsxs)("p", { children: [
      /* @__PURE__ */ (0, w.jsx)("b", { children: "Recommended: change the outcome " }),
      `to \u201C${t.without.replace(/\.$/, "")}\u201D${l ? `, and build ${t.gone[0].title} next.` : "."}`
    ] }),
    n ? /* @__PURE__ */ (0, w.jsxs)("form", { onSubmit: (u) => {
      u.preventDefault(), a(n.outcome);
    }, children: [
      /* @__PURE__ */ (0, w.jsx)(Cl, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, K();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? a(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, K());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `putback:${t.id}`, onClick: () => ht("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => ky(Me, Yt), children: "Talk about it" })
    ] })
  ] });
}
function Xw({ b: t }) {
  if (!t.ask) return null;
  let e = t.tickets.filter((a) => a.state === "held"), l = Bt().builds[0];
  return /* @__PURE__ */ (0, w.jsxs)(Ze, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(Kl, {}),
      " ",
      `${t.name} takes ${Ct.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `${Ct.plural(e.length)} more than you agreed to: ${e.map((a) => a.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => ht("live_keep", { build: t.id }), children: `Keep, about ${Ct.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `putnext:${t.id}`, onClick: () => wt(e.map((a) => a.id), l ? l.id : "new", l ? { top: !0 } : { after: t.id }), children: l ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => ky(Me, Yt), children: "Talk about it" })
    ] })
  ] });
}
var Qw = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, w.jsx)(Kl, {});
function Xy({ b: t, index: e }) {
  let l = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      !l && /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, w.jsx)(Qw, { b: t }),
        " ",
        Ct.status(t, e, Hw)
      ] }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, w.jsx)(mt, { "data-f": `design:${t.id}`, onClick: Ly(t), children: "Design" }),
        !t.redesign && xy(t, e),
        Va(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          Yy(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    l ? /* @__PURE__ */ (0, w.jsx)(Lw, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Ct.reason(t) }),
    jy(t),
    /* @__PURE__ */ (0, w.jsx)(qy, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(Gy, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(xw, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(hm, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, w.jsx)(Hy, { b: t })
  ] });
}
var pm = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: () => ht("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function Qy({ b: t }) {
  let e = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, l = t.tickets.some((a) => a.state === "merged");
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsx)("span", { className: "lp-count", children: Ct.running(t) }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `restart:${t.id}`, onClick: () => ht("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        pm(t) || ["question", "plan", "failed"].includes(e.look) && xy(e, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `pause:${t.id}`, onClick: () => Yu({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        Va(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => Yu({ stream: t.stream }, t.paused), `pause:${t.id}`],
          Yt.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = By(Yt.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", Ly(t), `open:${t.id}`],
          Yy(t),
          [l ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    e.why && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Ct.reason(e) }),
    jy(t),
    /* @__PURE__ */ (0, w.jsx)(qy, { b: e }),
    /* @__PURE__ */ (0, w.jsx)(Gy, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(qw, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(Gw, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, w.jsx)(Xw, { b: t }),
    /* @__PURE__ */ (0, w.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((a) => /* @__PURE__ */ (0, w.jsx)(_y, { t: a, b: t }, a.id)) }),
    /* @__PURE__ */ (0, w.jsx)(Hy, { b: t })
  ] });
}

// screens/plan/screen.jsx
var M = D(R(), 1);
function Zw({ project: t }) {
  let e = (0, Vy.useReducer)((a) => a + 1, 0)[1], l = om(t);
  return /* @__PURE__ */ (0, M.jsxs)("form", { className: "lp-adder", onSubmit: async (a) => {
    a.preventDefault();
    let n = l.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await ht("live_add", { title: n, ...l.label && { label: l.label } }) && (cm(t), K());
  }, children: [
    /* @__PURE__ */ (0, M.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, M.jsx)(Cl, { into: l, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: e }),
      /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, M.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !l.title, children: Object.entries(Za.LABELS).map(([a, n]) => /* @__PURE__ */ (0, M.jsx)(_, { "data-f": `new:${a}`, "aria-pressed": l.label === a, onClick: () => {
      l.label = l.label === a ? "" : a, K();
    }, children: n }, a)) })
  ] });
}
function Kw() {
  let t = Bt()?.builds ? uo().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], e = t.map((n) => n.id), l = e.length ? ju(e[0]) : "", a = !l || l === "backlog" ? [] : Gu(l).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, M.jsx)(Kd, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "selnew", variant: "go", onClick: () => wt(e, "new", l === "backlog" ? {} : { after: l }), children: l === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    _l().filter((n) => e.some((u) => ju(u) !== n.id)).map((n) => /* @__PURE__ */ (0, M.jsx)(_, { "data-f": `sel-to:${n.id}`, onClick: () => wt(e, n.id), children: `To ${n.name}` }, n.id)),
    e.some((n) => ju(n) !== "backlog") && /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "selback", onClick: () => wt(e, "backlog", { top: !0 }), children: "To backlog" }),
    a.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, M.jsx)(mt, { "data-f": "selallnew", onClick: () => {
      a.forEach((n) => E.picked.add(n.id)), K();
    }, children: `Select all ${a.length} new features` }),
    /* @__PURE__ */ (0, M.jsx)(mt, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), K();
    }, children: "Clear" })
  ] }) });
}
function $w({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, M.jsx)("section", { className: "group", children: t.map((e) => /* @__PURE__ */ (0, M.jsxs)("div", { "data-build": e.id, children: [
    /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${e.id}`, "aria-expanded": E.shown === e.id, onClick: () => {
      E.shown = E.shown === e.id ? "" : e.id, K();
    }, children: `${e.name}, finished. ${e.note}` }),
    E.shown === e.id && /* @__PURE__ */ (0, M.jsx)("ul", { children: e.tickets.map((l) => /* @__PURE__ */ (0, M.jsx)(Qe, { id: l.id, name: l.title, "data-f": `t:${l.id}`, mark: /* @__PURE__ */ (0, M.jsx)(Ua, { state: "done" }), why: Za.state({ ...l, state: "merged" }, e), tone: "muted", current: E.open === l.id, onOpen: () => An(l.id) }, l.id)) })
  ] }, e.id)) }) : null;
}
function Jw() {
  let t = Bt(), e = t.running || [], l = t.finished || [];
  return !t.builds.length && !e.length && !t.backlog.length && !t.dropped.length && !l.length ? /* @__PURE__ */ (0, M.jsx)(Zd, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    e.map((a) => /* @__PURE__ */ (0, M.jsx)(Qy, { b: a }, `running-${a.id}`)),
    t.builds.map((a, n) => /* @__PURE__ */ (0, M.jsx)(Xy, { b: a, index: n }, `build-${a.id}`)),
    /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, M.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, M.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "lp-count", children: `${Za.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, M.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, M.jsx)(hm, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, M.jsx)($w, { done: l }, "finished"),
    t.dropped.length > 0 && /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", children: [
      /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": "dropped", "aria-expanded": E.dropped, onClick: () => {
        E.dropped = !E.dropped, K();
      }, children: `Dropped, ${t.dropped.length}` }),
      E.dropped && /* @__PURE__ */ (0, M.jsx)("ul", { children: t.dropped.map((a) => /* @__PURE__ */ (0, M.jsxs)("li", { className: "lp-dropped", children: [
        /* @__PURE__ */ (0, M.jsx)("span", { children: a.title }),
        /* @__PURE__ */ (0, M.jsx)(mt, { "data-f": `back:${a.id}`, onClick: () => ht("live_put_back", { ticket: a.id }), children: "Put back" })
      ] }, a.id)) })
    ] }, "dropped")
  ] });
}
function Ww() {
  let t = Bt(), e = Za.waiting(t.builds, t.running || []);
  return e.length ? /* @__PURE__ */ (0, M.jsxs)(_, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % e.length, K(), document.getElementById("screens")?.querySelector(`[data-build="${e[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, M.jsx)(Kl, {}),
    ` ${e.length} ${e.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function Fw({ project: t, name: e, needs: l }) {
  if (!On()) return /* @__PURE__ */ (0, M.jsx)("h1", { children: e });
  let a = [...Yt.kept.projects.values()].map((n) => ({
    label: n.name,
    href: Lu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: l(n.id) ? /* @__PURE__ */ (0, M.jsx)(Kl, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, M.jsx)("h1", { children: /* @__PURE__ */ (0, M.jsxs)(zn, { label: `Project: ${e}`, items: a, className: "lp-pick", "data-f": "pick", children: [
    e,
    /* @__PURE__ */ (0, M.jsx)(tl, {})
  ] }) });
}
function Zy({ project: t, needs: e }) {
  let l = Yt.kept.projects.get(t)?.name || "", a = Bt(), n = E.receipt, u = !!a?.builds, i = () => Vw(t, Yt), o = u && E.open ? mm(E.open) : null;
  return u && E.open && !o && queueMicrotask(() => {
    E.open && Bt()?.builds && !mm(E.open) && Il();
  }), /* @__PURE__ */ (0, M.jsxs)(
    Jl,
    {
      name: `plan:${t}`,
      side: El,
      bar: ku,
      kind: "ticket",
      head: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        /* @__PURE__ */ (0, M.jsx)(Fw, { project: t, name: l, needs: e }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "spacer" }),
        u && (a.builds.length > 0 || a.backlog.length > 0) && /* @__PURE__ */ (0, M.jsx)(mt, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), K();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, M.jsx)(Ww, {}),
        /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: On() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (Yt.down || n) && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        zl(Yt),
        n && /* @__PURE__ */ (0, M.jsxs)(Fi, { action: n.press ? /* @__PURE__ */ (0, M.jsx)(mt, { "data-f": "undo", onClick: () => ht("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, M.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, M.jsx)("span", { children: n.words }),
          n.joined && pm(a?.running?.find((c) => c.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, M.jsx)(Kw, {}),
      opened: o ? /* @__PURE__ */ (0, M.jsx)(My, { found: o, project: l, talk: i }, o.t.id) : null,
      children: [
        a?.problem && /* @__PURE__ */ (0, M.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, M.jsxs)("span", { children: [
          a.problem,
          " ",
          /* @__PURE__ */ (0, M.jsx)(mt, { "data-f": "again", onClick: () => {
            Qa(t), K();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
          /* @__PURE__ */ (0, M.jsx)(Zw, { project: t }),
          /* @__PURE__ */ (0, M.jsx)(Jw, {})
        ] }) : !a && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/settings/screen.jsx
import * as Em from "../alerts.js";
import * as q from "../settings.js";

// screens/settings/laptop.jsx
var Jy = D(Zt(), 1);
import * as Dl from "../alerts.js";
import * as et from "../settings.js";
import * as co from "../setup.js";

// screens/settings/parts.jsx
import * as Ot from "../settings.js";
var tt = D(R(), 1), vm = (...t) => t.filter(Boolean).join(" "), hs = () => /* @__PURE__ */ (0, tt.jsxs)("span", { className: "unsaved", children: [
  /* @__PURE__ */ (0, tt.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }),
  "not saved"
] }), Dn = (t, e) => Ot.edits.get(t)?.[e] != null, Al = (t, e) => Dn(t, e) && /* @__PURE__ */ (0, tt.jsx)(hs, {});
function ta({ scope: t, field: e }) {
  let l = Ot.ui.wrong[t]?.[e];
  return l ? /* @__PURE__ */ (0, tt.jsx)("p", { className: "trouble", role: "alert", id: `why-${e}`, children: l }) : null;
}
var ps = (t, e) => Ot.ui.wrong[t]?.[e] ? { "aria-invalid": "true", "aria-describedby": `why-${e}` } : {}, de = ({ title: t, id: e, children: l }) => /* @__PURE__ */ (0, tt.jsxs)("section", { className: "lp-part", id: e, children: [
  t && /* @__PURE__ */ (0, tt.jsx)("h3", { children: t }),
  l
] }), jt = ({ children: t }) => /* @__PURE__ */ (0, tt.jsx)("p", { className: "hint", children: t }), vs = ({ f: t, id: e, title: l, open: a, unsaved: n }) => /* @__PURE__ */ (0, tt.jsx)("h3", { children: /* @__PURE__ */ (0, tt.jsxs)("button", { type: "button", className: "fold-head", "data-f": t, "aria-expanded": a, onClick: () => Ot.fold(e, a), children: [
  l,
  n && /* @__PURE__ */ (0, tt.jsx)(hs, {}),
  /* @__PURE__ */ (0, tt.jsx)(tl, {})
] }) }), Iw = (t) => Array.isArray(t) ? t.map((e, l) => e.code ? /* @__PURE__ */ (0, tt.jsx)("code", { children: e.code }, l) : e) : t, gs = ({ field: t, about: e }) => e ? /* @__PURE__ */ (0, tt.jsx)("p", { className: "hint", id: `hint-${t}`, children: Iw(e) }) : null;
function gm({ context: t, scope: e, field: l, short: a, ...n }) {
  let u = vm(Ot.HINTS[l] && `hint-${l}`, Ot.ui.wrong[e]?.[l] && `why-${l}`);
  return /* @__PURE__ */ (0, tt.jsx)(
    "input",
    {
      type: "text",
      className: vm("field", a && "short"),
      autoComplete: "off",
      spellCheck: !1,
      "data-f": `${e}${l}`,
      placeholder: Ot.HINTS[l]?.[1],
      ...ps(e, l),
      ...n,
      "aria-describedby": u || void 0,
      value: Ot.valueOf(e, l) ?? "",
      onChange: (i) => Ot.change(e, l, i.target.value),
      onKeyDown: (i) => {
        i.key === "Enter" && !t.down && (i.preventDefault(), Ot.enter(e, l));
      }
    }
  );
}
function Qu({ context: t, scope: e, field: l, label: a, about: n = Ot.HINTS[l]?.[0], ...u }) {
  return /* @__PURE__ */ (0, tt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, tt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, tt.jsxs)("span", { className: "label", children: [
        a,
        Al(e, l)
      ] }),
      /* @__PURE__ */ (0, tt.jsx)(gm, { context: t, scope: e, field: l, ...u })
    ] }),
    /* @__PURE__ */ (0, tt.jsx)(ta, { scope: e, field: l }),
    /* @__PURE__ */ (0, tt.jsx)(gs, { field: l, about: n })
  ] });
}
function ea({ scope: t, field: e, label: l, options: a, about: n, now: u = Ot.valueOf(t, e), pick: i = (o) => Ot.change(t, e, o) }) {
  return /* @__PURE__ */ (0, tt.jsxs)("fieldset", { className: "set", ...ps(t, e), children: [
    /* @__PURE__ */ (0, tt.jsxs)("legend", { className: "label", children: [
      l,
      Al(t, e)
    ] }),
    /* @__PURE__ */ (0, tt.jsx)("div", { className: "segmented", children: a.map(([o, c, s]) => /* @__PURE__ */ (0, tt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, tt.jsx)("input", { type: "radio", name: `${t}${e}`, value: o, checked: o === u, disabled: !!s, "data-f": `${t}${e}${o}`, onChange: () => i(o) }),
      /* @__PURE__ */ (0, tt.jsx)("span", { children: c })
    ] }, o)) }),
    /* @__PURE__ */ (0, tt.jsx)(ta, { scope: t, field: e }),
    [n].flat().filter(Boolean).map((o) => /* @__PURE__ */ (0, tt.jsx)(jt, { children: o }, o))
  ] });
}
function ys({ scope: t, field: e, options: l, className: a, ...n }) {
  return /* @__PURE__ */ (0, tt.jsx)("select", { className: vm("field", a), "data-f": `${t}${e}`, ...ps(t, e), ...n, value: Ot.valueOf(t, e) ?? "", onChange: (u) => Ot.change(t, e, u.target.value), children: l.map(([u, i]) => /* @__PURE__ */ (0, tt.jsx)("option", { value: u, children: i }, u)) });
}
function bs({ scope: t, field: e, label: l, about: a, off: n = !1 }) {
  let u = Ot.valueOf(t, e) === "yes" && !n;
  return /* @__PURE__ */ (0, tt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, tt.jsxs)(Xe, { checked: u, disabled: n, "data-f": `${t}${e}`, hint: a, ...ps(t, e), onChange: () => Ot.change(t, e, u ? "no" : "yes"), children: [
      l,
      Al(t, e)
    ] }),
    /* @__PURE__ */ (0, tt.jsx)(ta, { scope: t, field: e })
  ] });
}

// screens/settings/laptop.jsx
var C = D(R(), 1), { LAPTOP: pt, WORK: Ky, USUAL: Pw } = et;
function tT() {
  let { mode: t } = globalThis;
  return /* @__PURE__ */ (0, C.jsx)(de, { title: "How ae looks", children: /* @__PURE__ */ (0, C.jsx)(
    ea,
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
function eT() {
  let { on: t, shut: e, how: l, why: a, still: n, example: u, kinds: i } = Dl.shownNow();
  return /* @__PURE__ */ (0, C.jsxs)(de, { title: "Alerts", children: [
    /* @__PURE__ */ (0, C.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, C.jsx)("p", { className: "label", children: t ? "Alerts are on" : e ? /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
        /* @__PURE__ */ (0, C.jsx)("span", { className: "words-bad", children: "! " }),
        "Alerts are blocked"
      ] }) : "Alerts are off" }),
      /* @__PURE__ */ (0, C.jsx)(jt, { children: a }),
      e && l === "denied" ? /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
        /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "alertscheck", onClick: Dl.check, children: "Check again" }),
        n && /* @__PURE__ */ (0, C.jsx)("p", { className: "hint", role: "status", children: "Checked just now: this browser still blocks them." })
      ] }) : l !== "none" && (t ? /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "alertsoff", onClick: Dl.turnOff, children: "Turn them off" }) : /* @__PURE__ */ (0, C.jsx)(_, { variant: "go", "data-f": "alertson", onClick: Dl.turnOn, children: "Turn them on" })),
      u && /* @__PURE__ */ (0, C.jsxs)("div", { className: "note-box", role: "status", children: [
        /* @__PURE__ */ (0, C.jsx)("small", { children: "How one looks, from your computer:" }),
        /* @__PURE__ */ (0, C.jsx)("b", { children: "Alerts are on" }),
        /* @__PURE__ */ (0, C.jsx)("span", { children: "This is how one looks." })
      ] })
    ] }),
    t && /* @__PURE__ */ (0, C.jsxs)("fieldset", { className: "set", children: [
      /* @__PURE__ */ (0, C.jsx)("legend", { className: "label", children: "Tell me when" }),
      i.map(({ id: o, name: c, about: s, checked: f }) => /* @__PURE__ */ (0, C.jsx)(Xe, { checked: f, "data-f": `alert${o}`, hint: s, onChange: () => Dl.flip(o), children: c }, o)),
      /* @__PURE__ */ (0, C.jsx)(jt, { children: "Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb." })
    ] }),
    /* @__PURE__ */ (0, C.jsx)(jt, { children: "Saved at once, for this browser only." })
  ] });
}
var lT = () => /* @__PURE__ */ (0, C.jsxs)("div", { className: "note-box", children: [
  /* @__PURE__ */ (0, C.jsxs)("p", { children: [
    /* @__PURE__ */ (0, C.jsx)("b", { children: co.CANT.title }),
    co.CANT.what
  ] }),
  /* @__PURE__ */ (0, C.jsxs)("details", { children: [
    /* @__PURE__ */ (0, C.jsx)("summary", { children: co.CANT.how }),
    /* @__PURE__ */ (0, C.jsx)("ol", { className: "numbered", children: co.CANT.steps.map((t) => /* @__PURE__ */ (0, C.jsx)("li", { children: t }, t)) })
  ] })
] });
function Wy({ context: t }) {
  let { most: e, folder_note: l, screens_note: a } = et.told.get(pt);
  return /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)(tT, {}),
    /* @__PURE__ */ (0, C.jsx)(eT, {}),
    /* @__PURE__ */ (0, C.jsxs)(de, { title: "This laptop", children: [
      /* @__PURE__ */ (0, C.jsx)(Qu, { context: t, scope: pt, field: "agents_at_once", label: "Agents at once", about: `Over all projects. ${e} at most.`, inputMode: "numeric", short: !0 }),
      /* @__PURE__ */ (0, C.jsx)(Qu, { context: t, scope: pt, field: "projects_folder", label: "Projects folder", about: `Where your repos are. A whole path, or one starting with ~.${l ? ` ${l}` : ""}` }),
      a && /* @__PURE__ */ (0, C.jsx)(lT, {})
    ] })
  ] });
}
function aT() {
  let t = !et.toolOf("codex")?.there, e = t ? "claude,codex" : et.valueOf(pt, "reviewers"), l = et.valueOf(pt, "review_out"), [a, n] = e.split(",").map(et.labelOf);
  return /* @__PURE__ */ (0, C.jsxs)(de, { title: "Reviews", children: [
    /* @__PURE__ */ (0, C.jsx)(ea, { scope: pt, field: "reviewers", label: "Reviews by", now: e, options: [["codex,claude", t ? "Codex (not on this laptop)" : et.labelOf("codex"), t], ["claude,codex", et.labelOf("claude")]] }),
    /* @__PURE__ */ (0, C.jsx)(
      ea,
      {
        scope: pt,
        field: "review_out",
        label: "When the reviewer is out of usage",
        options: [["next", "Use the next one", t], ["wait", "Wait for it", t]],
        about: t ? "Only Claude Code is here, so there is no one to wait for." : l === "wait" ? `Reviews wait for ${a}, then go on by themselves.` : `${n} reviews instead. Risky work waits for ${a}.`
      }
    )
  ] });
}
function $y(t, e, l, a) {
  let n = `${t.name}.${e}.${l}`, u = e === "reviews" ? "by level" : Pw[t.name]?.[e]?.[l] || "its own", i = [.../* @__PURE__ */ new Set([...t[`${l}s`], et.told.get(pt).values[n]])];
  return /* @__PURE__ */ (0, C.jsx)(
    ys,
    {
      scope: pt,
      field: n,
      options: i.map((o) => [o, o === "auto" ? `auto (${u})` : o]),
      "aria-label": `${t.label}, ${a}, ${l}`,
      className: Dn(pt, n) ? "edited" : ""
    }
  );
}
function nT() {
  return et.told.get(pt).tools.filter((t) => t.there || t.name !== "codex").map((t) => {
    let e = Ky.some(([l]) => (/* @__PURE__ */ new Set([...t.models, et.told.get(pt).values[`${t.name}.${l}.model`]])).size > 1);
    return /* @__PURE__ */ (0, C.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, C.jsx)("h4", { className: "label", children: `${t.label}${t.there ? "" : " (not on this laptop)"}` }),
      /* @__PURE__ */ (0, C.jsxs)("div", { className: "matrix", children: [
        /* @__PURE__ */ (0, C.jsx)("span", { className: "col-head" }),
        /* @__PURE__ */ (0, C.jsx)("span", { className: "col-head", children: e && "model" }),
        /* @__PURE__ */ (0, C.jsx)("span", { className: "col-head", children: "effort" }),
        Ky.map(([l, a, n]) => /* @__PURE__ */ (0, C.jsxs)(Jy.Fragment, { children: [
          /* @__PURE__ */ (0, C.jsxs)("span", { className: "label", children: [
            a,
            Al(pt, `${t.name}.${l}.model`) || Al(pt, `${t.name}.${l}.effort`)
          ] }),
          e ? $y(t, l, "model", a) : /* @__PURE__ */ (0, C.jsx)("span", { className: "none" }),
          $y(t, l, "effort", a),
          ["model", "effort"].map((u) => et.ui.wrong[pt]?.[`${t.name}.${l}.${u}`] && /* @__PURE__ */ (0, C.jsx)("div", { className: "under", children: /* @__PURE__ */ (0, C.jsx)(ta, { scope: pt, field: `${t.name}.${l}.${u}` }) }, u)),
          t.name === "claude" && /* @__PURE__ */ (0, C.jsx)("p", { className: "hint under", children: n })
        ] }, l))
      ] }),
      !e && /* @__PURE__ */ (0, C.jsx)(jt, { children: `ae can't list ${t.label}'s models, so it picks its own.` })
    ] }, t.name);
  });
}
function uT() {
  return /* @__PURE__ */ (0, C.jsx)(de, { title: "Models and effort", children: et.chosenThemselves() ? /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)(nT, {}),
    /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "bylevel", onClick: et.byLevel, children: "Go back to by level" })
  ] }) : /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)("p", { children: "ae picks them by the level of each ticket. Risky work gets the stronger model and more effort." }),
    /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "choosemodels", onClick: et.chooseMyself, children: "Choose them myself" })
  ] }) });
}
function iT() {
  let t = et.told.get(pt).tools.map((a) => [a, `${a.name}.permissions`]).filter(([, a]) => et.told.get(pt).values[a] !== void 0);
  if (!t.length) return null;
  let e = t.some(([, a]) => Dn(pt, a)), l = et.unfolded.has(pt) || e || t.some(([, a]) => et.ui.wrong[pt]?.[a]);
  return /* @__PURE__ */ (0, C.jsxs)(de, { children: [
    /* @__PURE__ */ (0, C.jsx)(vs, { f: "terminal", id: pt, title: "Only for agents in a terminal", open: l, unsaved: e }),
    !l && /* @__PURE__ */ (0, C.jsx)(jt, { children: `${t.map(([a]) => a.label).join(" and ")}'s permissions.` }),
    l && /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
      /* @__PURE__ */ (0, C.jsx)(jt, { children: "No agent of this app goes by these." }),
      t.map(([a, n]) => /* @__PURE__ */ (0, C.jsx)(
        ea,
        {
          scope: pt,
          field: n,
          label: `${a.label}: permissions`,
          options: [["ask", "ask me"], ["auto", "auto"]],
          about: et.valueOf(pt, n) === "auto" ? "It decides what is safe, and asks about the rest." : "It asks before it changes files or runs commands."
        },
        n
      ))
    ] })
  ] });
}
function Fy() {
  let t = et.valueOf(pt, "tool");
  return /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)(aT, {}),
    /* @__PURE__ */ (0, C.jsx)(uT, {}),
    /* @__PURE__ */ (0, C.jsx)(de, { title: "Leads", children: /* @__PURE__ */ (0, C.jsx)(
      ea,
      {
        scope: pt,
        field: "tool",
        label: "The leads' AI tool",
        options: et.told.get(pt).tools.map((e) => [e.name, `${e.label}${e.there ? "" : " (not on this laptop)"}`, !e.there && e.name !== t]),
        about: ["Leads and builders run on it.", !et.toolOf(t)?.there && et.toolOf(t)?.install]
      }
    ) }),
    /* @__PURE__ */ (0, C.jsx)(iT, {})
  ] });
}

// screens/settings/phone.jsx
import { when as oT } from "../../kit.js";
import * as la from "../phone-settings.js";
var Q = D(R(), 1), Ss = (t, e, l, a, n, u) => /* @__PURE__ */ (0, Q.jsx)(_, { variant: a, "data-f": e, disabled: !!la.ui.busy || t.down, onClick: () => la.press(l, u), children: n }), so = (t) => /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: t });
function ym(t) {
  let [e, ...l] = t.split(/(?<=\.) +/), a = l.length > 1 && l.pop();
  return /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    /* @__PURE__ */ (0, Q.jsxs)("p", { className: "trouble", role: "alert", children: [
      /* @__PURE__ */ (0, Q.jsx)("b", { children: e }),
      l.length > 0 && ` ${l.join(" ")}`
    ] }),
    a && /* @__PURE__ */ (0, Q.jsx)("p", { children: a })
  ] });
}
function cT({ context: t }) {
  let { said: e, busy: l, failed: a } = la.ui, n = a || e.problem, u = (i) => Ss(t, "phonesetup", "phone_setup", "go", l === "phone_setup" ? "Setting up\u2026" : i);
  return n ? /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    ym(n),
    u("Try again")
  ] }) : /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    /* @__PURE__ */ (0, Q.jsx)("p", { children: "Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet." }),
    /* @__PURE__ */ (0, Q.jsx)("p", { children: "This runs, once:" }),
    /* @__PURE__ */ (0, Q.jsx)("pre", { children: e.command }),
    so("It's never opened to the internet: ae doesn't use Funnel."),
    u("Set it up")
  ] });
}
function sT({ rows: t }) {
  let e = t.length + 8, l = t.flatMap((a, n) => [...a].map((u, i) => u === "1" ? `M${i} ${n}h1v1h-1z` : "")).join("");
  return /* @__PURE__ */ (0, Q.jsxs)("svg", { className: "qr", viewBox: `-4 -4 ${e} ${e}`, role: "img", "aria-label": "A code for the phone's camera", shapeRendering: "crispEdges", children: [
    /* @__PURE__ */ (0, Q.jsx)("rect", { x: "-4", y: "-4", width: e, height: e, fill: "#fff" }),
    /* @__PURE__ */ (0, Q.jsx)("path", { fill: "#000", d: l })
  ] });
}
function fT({ context: t }) {
  let { code: e, address: l } = la.ui.said;
  return /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    /* @__PURE__ */ (0, Q.jsx)("p", { children: "Scan this with the phone's camera." }),
    /* @__PURE__ */ (0, Q.jsx)(sT, { rows: e.qr }),
    /* @__PURE__ */ (0, Q.jsxs)("p", { className: "muted", children: [
      "Or open ",
      /* @__PURE__ */ (0, Q.jsx)("b", { children: l }),
      " on your phone and type"
    ] }),
    /* @__PURE__ */ (0, Q.jsx)("p", { className: "codebig", children: e.code }),
    so("It works once, for 5 minutes."),
    Ss(t, "phonecancel", "phone_cancel", "quiet", "Cancel")
  ] });
}
var rT = (t) => new Date(t).toDateString() === (/* @__PURE__ */ new Date()).toDateString(), dT = (t) => rT(t) ? "Paired today." : `Paired ${new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long" })}.`;
function bm(t) {
  let e = la.ui.said.phones;
  return e.length > 0 && /* @__PURE__ */ (0, Q.jsx)("ul", { className: "holdings", children: e.map((l) => /* @__PURE__ */ (0, Q.jsxs)("li", { children: [
    /* @__PURE__ */ (0, Q.jsxs)("span", { children: [
      /* @__PURE__ */ (0, Q.jsx)("b", { children: l.name }),
      " ",
      /* @__PURE__ */ (0, Q.jsxs)("span", { className: "muted", children: [
        dT(l.paired),
        " ",
        l.here ? "Here now." : `Last here at ${oT(l.seen)}.`
      ] })
    ] }),
    Ss(t, `phoneremove${l.id}`, "phone_remove", void 0, "Remove", { id: l.id })
  ] }, l.id)) });
}
function mT({ context: t }) {
  let { said: e, failed: l, removed: a } = la.ui, n = e.phones.length > 0, u = (i, o) => Ss(t, "phonepair", "phone_pair", i, o);
  return e.ran_out ? /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    bm(t),
    l && ym(l),
    /* @__PURE__ */ (0, Q.jsx)("p", { children: "That code wasn't used in 5 minutes, so it no longer works." }),
    u("go", "Show a new code")
  ] }) : /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    bm(t) || /* @__PURE__ */ (0, Q.jsx)("p", { children: a ? "The phone was removed. It shows nothing of your work any more." : "No phone is paired." }),
    l && ym(l),
    u(n ? void 0 : "go", n ? "Pair another phone" : "Pair a phone"),
    so("A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here."),
    so("Your Mac does the work, so it has to be awake.")
  ] });
}
function Iy({ context: t }) {
  let { said: e } = la.ui;
  return e ? /* @__PURE__ */ (0, Q.jsx)("div", { className: "lp-phone", children: e.code ? /* @__PURE__ */ (0, Q.jsx)(fT, { context: t }) : e.ready ? /* @__PURE__ */ (0, Q.jsx)(mT, { context: t }) : /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
    /* @__PURE__ */ (0, Q.jsx)(cT, { context: t }),
    bm(t)
  ] }) }) : /* @__PURE__ */ (0, Q.jsx)("div", { className: "lp-phone", children: so("Looking at Tailscale.") });
}

// screens/settings/project.jsx
var Ns = D(Zt(), 1);
import * as a1 from "../../api.js";
import * as n1 from "../health.js";
import { homeless as hT, when as pT } from "../../kit.js";
import * as u1 from "../now-rules.js";
import * as x from "../settings.js";
import { seeing as vT, tried as gT } from "../../rules.js";
import * as kn from "../setup.js";
import * as St from "../work-settings.js";
var g = D(R(), 1), Py = "what you said yes to. To change them, tell the lead.", Ke = { main: "Main branch", check_command: "Checked with", page_command: "Starts the app", page_address: "Answers at", page_files: "The browser gets", page_setup: "Fetches what it needs", page_data: "Which files are your data", page_listen: "How its command takes the address and port", tickets_repo: "The repo for its tickets" };
function yT({ context: t, id: e, name: l, ask: a, asked: n }) {
  let { ui: u } = St, i = St.onIn(e), o = St.terminal(e), c = o.length === 1, s = t.down || u.going, f = St.atWork(e), p = (d, h) => u.failed?.id === e && u.failed.part === d && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `${h} ${u.failed.why}` });
  return /* @__PURE__ */ (0, g.jsxs)(de, { title: "Work", id: "at-work", children: [
    i ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on. " }),
        "Agents build here what you approve."
      ] }),
      u.asking === e ? /* @__PURE__ */ (0, g.jsxs)(Ze, { label: "Switch work off?", children: [
        /* @__PURE__ */ (0, g.jsxs)("p", { children: [
          /* @__PURE__ */ (0, g.jsx)("b", { children: `Switch work off in ${l}? ` }),
          f > 0 && `${f === 1 ? "The builder that's at work is" : `The ${f} at work are`} stopped. `,
          "Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again."
        ] }),
        /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "nevermind", onClick: St.shut, children: "Never mind" }),
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoffsure", disabled: s, onClick: () => St.switchOff(e), children: "Switch it off" })
        ] })
      ] }) : /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoff", disabled: s, onClick: () => St.ask(e), children: "Switch work off" }),
      p("work", "Not switched off."),
      o.length > 0 && /* @__PURE__ */ (0, g.jsx)(jt, { children: `${St.names(o)} may still be open in a terminal. ae can't see what ${c ? "it does" : "they do"} there, or stop ${c ? "it" : "them"}: let ${c ? "it" : "them"} finish, or close ${c ? "it" : "them"}.` })
    ] }) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is off. " }),
        "You can talk to the lead, and nothing is built here."
      ] }),
      !n && /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "asklead", disabled: s || !a, onClick: () => St.askLead(a), children: "Have the lead ask me" })
    ] }),
    /* @__PURE__ */ (0, g.jsxs)("div", { children: [
      /* @__PURE__ */ (0, g.jsxs)(mt, { muted: !0, "data-f": "holds", "aria-expanded": u.holds, onClick: St.holds, children: [
        "What holds an agent, and what doesn't",
        /* @__PURE__ */ (0, g.jsx)(tl, {})
      ] }),
      u.holds && /* @__PURE__ */ (0, g.jsx)("ul", { className: "bullets", children: St.held(e).map((d) => /* @__PURE__ */ (0, g.jsx)("li", { children: d }, d)) })
    ] })
  ] });
}
function bT({ context: t, id: e }) {
  let { ui: l } = St, a = St.foldersIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(de, { title: "Folders the lead may read", children: [
    a.length ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(jt, { children: "Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut." }),
      /* @__PURE__ */ (0, g.jsx)("ul", { className: "holdings", children: a.map((n, u) => /* @__PURE__ */ (0, g.jsxs)("li", { children: [
        /* @__PURE__ */ (0, g.jsx)("code", { children: hT(n) }),
        /* @__PURE__ */ (0, g.jsx)(_, { "data-f": `take${u}`, disabled: t.down || l.going, onClick: () => St.takeBack(e, n, u), children: "Take it back" })
      ] }, n)) })
    ] }) : /* @__PURE__ */ (0, g.jsx)(jt, { children: "None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here." }),
    l.failed?.id === e && l.failed.part === "folders" && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `Not taken back. ${l.failed.why}` }),
    l.took?.id === e && !a.includes(l.took.folder) && /* @__PURE__ */ (0, g.jsx)("p", { className: "hint folderhead", tabIndex: -1, role: "status", children: "Taken back. The lead asks again from its next look on. What it has read stays in its conversation." })
  ] });
}
var fo = (t) => /* @__PURE__ */ (0, g.jsx)("code", { children: t });
function Sm(t, e, l, a, n) {
  let u = Ke[l], i = `${e}|${l}`, o = x.told.get(e).values[l] ?? "", c = x.ui.editing === i || !!x.ui.wrong[e]?.[l] || Dn(e, l), s = a ?? o, p = a != null && o !== a && (o || l === "check_command") && ["main", "check_command"].includes(l) && (l === "check_command" ? /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved here: ",
    o ? fo(o) : "nothing",
    ". Used when work is next switched on, if the lead names no check. To change it now, have the lead look again."
  ] }) : /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved for next time: ",
    fo(o),
    ". It counts once you switch work off and on again, unless the lead names another."
  ] }));
  if (c) {
    let d = x.valueOf(e, l);
    return /* @__PURE__ */ (0, g.jsxs)(Ns.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
      /* @__PURE__ */ (0, g.jsx)("dd", { children: /* @__PURE__ */ (0, g.jsxs)("div", { className: "edit", "data-key": i, children: [
        a != null && s !== d && /* @__PURE__ */ (0, g.jsxs)("small", { children: [
          "Now: ",
          s ? fo(s) : "nothing"
        ] }),
        l === "main" ? /* @__PURE__ */ (0, g.jsx)(wm, { id: e }) : /* @__PURE__ */ (0, g.jsx)(gm, { context: t, scope: e, field: l, "aria-label": u }),
        /* @__PURE__ */ (0, g.jsx)(ta, { scope: e, field: l }),
        /* @__PURE__ */ (0, g.jsx)(gs, { field: l, about: x.HINTS[l][0] }),
        Al(e, l),
        /* @__PURE__ */ (0, g.jsx)(mt, { "data-f": `cancel${i}`, onClick: () => x.cancel(e, l), children: "Cancel" })
      ] }) })
    ] }, l);
  }
  return /* @__PURE__ */ (0, g.jsxs)(Ns.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
    /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
      /* @__PURE__ */ (0, g.jsxs)("div", { className: "value", children: [
        s ? fo(s) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
        /* @__PURE__ */ (0, g.jsx)(mt, { "data-f": `change${i}`, "aria-label": `Change: ${u}`, onClick: () => x.opens(e, l), children: "Change" })
      ] }),
      n,
      p
    ] })
  ] }, l);
}
var Mn = (t, e, l) => /* @__PURE__ */ (0, g.jsxs)(Ns.Fragment, { children: [
  /* @__PURE__ */ (0, g.jsx)("dt", { children: t }),
  /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
    e ? fo(e) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
    l
  ] })
] }, t);
function wm({ id: t }) {
  let e = x.told.get(t), l = ["hint-main", x.ui.wrong[t]?.main && "why-main"].filter(Boolean).join(" ");
  return /* @__PURE__ */ (0, g.jsx)(ys, { scope: t, field: "main", options: (e.branches.length ? e.branches : [e.values.main]).map((a) => [a, a]), "aria-label": Ke.main, "aria-describedby": l });
}
function ST({ context: t, see: e }) {
  let l = kn.pictureUrl(e, t.draw);
  return l ? /* @__PURE__ */ (0, g.jsx)("figure", { className: "shot small-shot", children: /* @__PURE__ */ (0, g.jsx)("img", { src: l, width: e.width, height: e.height, alt: "Picture of the app" }) }) : /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: kn.noPicture(l) });
}
function NT(t, e) {
  let l = x.told.get(e), a = x.onIn(e), n = a || x.lastYes(e), u = x.askedOf(e), i = x.leadOf(e, n), o = { tell: t.tell }, c = () => kn.tell(o, i, "Please look at how the project is set up again."), s = (U, A, T, Y) => /* @__PURE__ */ (0, g.jsx)(_, { "data-f": U, variant: T, disabled: t.down || !i, onClick: A, children: Y }), f = (U, A) => s("openchat", () => {
    location.hash = u1.talk(u?.conversation || n.outcome.see?.planning || n.conversation);
  }, A, U);
  if (u) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      "The lead has found how. ",
      /* @__PURE__ */ (0, g.jsx)("b", { children: "It waits for your yes." })
    ] }),
    f("Read and answer", "needs")
  ] });
  if (!n) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once." }),
    s("setup", () => kn.tell(o, i, "I'd like to set this project up. Look up how it's run and checked, and ask me."), void 0, "Set it up now")
  ] });
  let { about: p, outcome: d } = n, h = vT(n), b = gT(n), O = d.see || {}, k = a && p.page_command && /* @__PURE__ */ (0, g.jsx)(jt, { children: `Its app's command, address, files and fetch command are ${Py}` });
  if (a && x.trying(n)) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "ae is trying it now." }),
    k,
    f("See how it goes")
  ] });
  if (a && h === "failed") return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "! Agents can't see this app. " }),
      O.why,
      " Planning here waits."
    ] }),
    k,
    /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
      f("See what to do", "go"),
      s("tryagain", () => t.tell(() => a1.post("retry", { decision: n.id, part: "try" })), void 0, "Try again")
    ] })
  ] });
  let m = { passed: "Passed", failed: "Didn't pass when ae tried it", anyway: "Didn't pass, and you said to go on" }[b], r = p.own?.length > 0 && /* @__PURE__ */ (0, g.jsx)("small", { children: `${p.own.join(", ")} is your own data.` }), v = !l.why_not, y = v && x.valueOf(e, "stays") === "yes" && !l.gone, z = () => p.page_command ? a || !v ? [
    Mn(Ke.page_command, p.page_command),
    Mn(Ke.page_address, p.page_address),
    Mn(Ke.page_files, p.page_files, r),
    Mn(Ke.page_setup, p.page_setup, a && /* @__PURE__ */ (0, g.jsx)("small", { children: `These four are ${Py}` }))
  ] : x.APP.map((U) => Sm(t, e, U, null)) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: "The app" }),
    /* @__PURE__ */ (0, g.jsx)("dd", { children: l.values?.page_command ? "Run as set under More settings." : "No screen yet. ae asks when the first one appears." })
  ] });
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    v && /* @__PURE__ */ (0, g.jsx)(jt, { children: a ? "Work is on: ae goes by what you said yes to." : "Work is off, so no yes counts. Lines with Change are what's saved here, and the others are from your last yes." }),
    /* @__PURE__ */ (0, g.jsxs)("dl", { className: "pairs", children: [
      y ? Sm(t, e, "main", a ? p.into : null) : Mn(Ke.main, p.into),
      p.setup && Mn("Gets a copy ready", p.setup),
      v ? Sm(t, e, "check_command", a ? p.checks : null, a && p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })) : Mn(Ke.check_command, p.checks, p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })),
      z()
    ] }),
    h === "cant" ? /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "No agent can look at it on this laptop. " }),
      "Planning goes on."
    ] }) : h === "passed" && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(ST, { context: t, see: O }),
      /* @__PURE__ */ (0, g.jsx)(jt, { children: `Seen ${pT(O.at)}. ae looks again each time planning starts.` })
    ] }),
    /* @__PURE__ */ (0, g.jsx)("div", { children: s("lookagain", c, void 0, "Have the lead look again") })
  ] });
}
function wT({ context: t, id: e }) {
  let l = x.told.get(e), a = x.moreFields(e), n = x.onIn(e) || x.lastYes(e), u = x.valueOf(e, "stays") === "yes", i = a.some((f) => Dn(e, f)), o = x.unfolded.has(e) || i || a.some((f) => x.ui.wrong[e]?.[f]), c = a.includes("check_command") ? "Its check command, how its app is run, and what's only for a terminal." : a.includes("page_command") ? "How its app is run, and what's only for a terminal." : "Pictures for a walkthrough, and what's only for a terminal.", s = (f) => /* @__PURE__ */ (0, g.jsx)(Qu, { context: t, scope: e, field: f, label: Ke[f] }, f);
  return /* @__PURE__ */ (0, g.jsxs)(de, { id: "at-more", children: [
    /* @__PURE__ */ (0, g.jsx)(vs, { f: `${e}more`, id: e, title: "More settings", open: o, unsaved: i }),
    !o && /* @__PURE__ */ (0, g.jsx)(jt, { children: c }),
    o && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      a.includes("main") && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            Ke.main,
            Al(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(wm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(ta, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(gs, { field: "main", about: x.HINTS.main[0] })
      ] }),
      a.includes("check_command") && s("check_command"),
      a.includes("page_command") && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        /* @__PURE__ */ (0, g.jsx)("h4", { children: "How its app is run" }),
        /* @__PURE__ */ (0, g.jsx)(jt, { children: "Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these." }),
        x.APP.map(s)
      ] }),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "For a walkthrough's pictures" }),
      s("page_data"),
      s("page_listen"),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "Only for agents in a terminal" }),
      /* @__PURE__ */ (0, g.jsx)(jt, { children: "No agent of this app goes by these." }),
      /* @__PURE__ */ (0, g.jsx)(bs, { scope: e, field: "install_dependencies", label: "Install dependencies in each new worktree", about: n?.about.setup ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        "This app gets its copies ready with ",
        /* @__PURE__ */ (0, g.jsx)("code", { children: n.about.setup }),
        "."
      ] }) : "This app uses the command that you say yes to." }),
      /* @__PURE__ */ (0, g.jsx)(bs, { scope: e, field: "copy_env_files", label: "Copy .env files into each new worktree", about: "This app never does: they stay out of an agent's folder." }),
      /* @__PURE__ */ (0, g.jsx)(
        bs,
        {
          scope: e,
          field: "lead_may_merge_small_fixes",
          label: "The lead may merge small fixes without asking you",
          off: u || !l.has_gh,
          about: u ? "While its work stays here, you approve every merge." : l.has_gh ? "In this app it changes nothing: here ae merges what is reviewed and checked." : "The lead can't merge without gh."
        }
      )
    ] })
  ] });
}
var Nm = (t, e) => /* @__PURE__ */ (0, g.jsx)(mt, { "data-f": `jump${t}`, onClick: () => document.querySelector(`#at-${t}`)?.scrollIntoView({ block: "start" }), children: e }), t1 = ({ id: t }) => /* @__PURE__ */ (0, g.jsx)(de, { children: /* @__PURE__ */ (0, g.jsx)("p", { children: /* @__PURE__ */ (0, g.jsx)(mt, { "data-f": "tohealth", onClick: () => {
  location.hash = n1.address(t);
}, children: "Health: tests, time and old folders \u203A" }) }) });
function e1(t, e, l) {
  let a = x.onIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    (!l.why_not || a) && /* @__PURE__ */ (0, g.jsx)(yT, { context: t, id: e, name: x.nameOf(e), ask: x.leadOf(e, a), asked: !!x.askedOf(e) }),
    /* @__PURE__ */ (0, g.jsx)(bT, { context: t, id: e })
  ] });
}
var l1 = (t, e) => /* @__PURE__ */ (0, g.jsx)(de, { title: "How it's set up", id: "at-setup", children: NT(t, e) });
function i1({ context: t, id: e }) {
  let l = x.told.get(e);
  if (!l) return /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: x.ui.trouble || "Looking at it." });
  if (l.why_not) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: l.why_not }),
    /* @__PURE__ */ (0, g.jsx)(t1, { id: e }),
    e1(t, e, l),
    l1(t, e)
  ] });
  let a = x.valueOf(e, "stays") === "yes", n = x.valueOf(e, "tickets") === "github", u = x.onIn(e)?.about;
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    l.answered === !1 && /* @__PURE__ */ (0, g.jsxs)("div", { className: "note-box", children: [
      /* @__PURE__ */ (0, g.jsx)("p", { children: "These have no answers from you yet. What's here is a suggestion." }),
      !x.edits.has(e) && /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "asis", onClick: () => x.asIs(e), children: "Use them as they are" })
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
      Nm("work", "Work"),
      Nm("setup", "How it's set up"),
      Nm("more", "More settings")
    ] }),
    /* @__PURE__ */ (0, g.jsxs)(de, { children: [
      /* @__PURE__ */ (0, g.jsx)(ea, { scope: e, field: "stays", label: "Its work", options: [["yes", "stays on this laptop"], ["no", l.on_github ? "goes to GitHub" : "may be pushed", !l.may_leave]], about: !l.may_leave && "It has no copy anywhere else." }),
      l.gone && a && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            Ke.main,
            Al(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(wm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(ta, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(jt, { children: /* @__PURE__ */ (0, g.jsx)("b", { children: `It was ${l.gone}, which isn't there any more. Choose where finished work goes.` }) })
      ] }),
      /* @__PURE__ */ (0, g.jsx)(
        ea,
        {
          scope: e,
          field: "tickets",
          label: "Its tickets",
          options: [["files", "files on this laptop", !l.has_gh && n], ["github", "GitHub Issues", !l.has_gh]],
          about: [!l.has_gh && "GitHub Issues need gh, which isn't on this laptop or doesn't run.", "Tickets it has now stay where they are. It counts at once."]
        }
      ),
      n && /* @__PURE__ */ (0, g.jsx)(Qu, { context: t, scope: e, field: "tickets_repo", label: Ke.tickets_repo })
    ] }),
    /* @__PURE__ */ (0, g.jsx)(t1, { id: e }),
    e1(t, e, l),
    l1(t, e),
    /* @__PURE__ */ (0, g.jsx)(wT, { context: t, id: e })
  ] });
}

// screens/settings/screen.jsx
var B = D(R(), 1), { LAPTOP: Vu, LIST: zm } = q, o1 = (t, e) => `${zm}/${t}${e ? `/${encodeURIComponent(e)}` : ""}`, c1 = (t) => /* @__PURE__ */ (0, B.jsx)("ul", { children: t.map((e, l) => /* @__PURE__ */ (0, B.jsxs)("li", { children: [
  e.what,
  e.now && /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
    ": ",
    /* @__PURE__ */ (0, B.jsx)("span", { className: "muted", children: e.was }),
    " \u2192 ",
    /* @__PURE__ */ (0, B.jsx)("b", { children: e.now })
  ] })
] }, l)) }), ws = (t) => q.narrow() && t.length > 1 ? /* @__PURE__ */ (0, B.jsxs)("details", { open: q.ui.listOpen, onToggle: (e) => {
  q.ui.listOpen = e.target.open;
}, children: [
  /* @__PURE__ */ (0, B.jsx)("summary", { children: `${t.length} changes` }),
  c1(t)
] }) : c1(t), Tm = (t) => /* @__PURE__ */ (0, B.jsx)("p", { className: "trouble", role: "alert", children: t });
function TT(t) {
  let { asking: e, saved: l, saving: a, trouble: n, failed: u, wrong: i, elsewhere: o } = q.ui, c = t.down;
  if (e) {
    let [h, ...b] = e.question.split(`
`).sort((k, m) => m.endsWith("?") - k.endsWith("?")), O = q.pending();
    return /* @__PURE__ */ (0, B.jsx)("div", { className: "savebar", role: "group", "aria-label": h, children: /* @__PURE__ */ (0, B.jsxs)("div", { className: "confirm", children: [
      /* @__PURE__ */ (0, B.jsx)("h3", { tabIndex: -1, children: `${q.nameOf(e.scope)}: ${h}` }),
      b.map((k) => /* @__PURE__ */ (0, B.jsx)("p", { children: k }, k)),
      l && /* @__PURE__ */ (0, B.jsxs)("div", { children: [
        /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "Already saved:" }),
        ws(l.list)
      ] }),
      O.length > 0 && /* @__PURE__ */ (0, B.jsxs)("div", { children: [
        /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "Yes saves:" }),
        ws(O)
      ] }),
      /* @__PURE__ */ (0, B.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, B.jsx)(_, { variant: "needs", "data-f": "agree", disabled: c, onClick: q.agree, children: "Yes, and save" }),
        /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "goback", onClick: q.goBack, children: "No, go back" })
      ] })
    ] }) });
  }
  let s = q.pending(), f = Object.values(i).reduce((h, b) => h + Object.keys(b).length, 0);
  if (!s.length && !l && !n && !u && !o.size) return null;
  let p = Object.keys(i).filter((h) => i[h].tickets?.includes("Change this once")).map(q.nameOf), d = c || u || n || o.size > 0 || f > 0 || s.length > 0;
  return /* @__PURE__ */ (0, B.jsx)("div", { className: "savebar", children: /* @__PURE__ */ (0, B.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, B.jsxs)("div", { className: "said", children: [
      l && /* @__PURE__ */ (0, B.jsxs)("div", { children: [
        /* @__PURE__ */ (0, B.jsxs)("p", { children: [
          /* @__PURE__ */ (0, B.jsx)("b", { children: "Saved." }),
          ` ${q.whenItCounts(l.list)} ${q.besides(l.list)}`,
          " ",
          /* @__PURE__ */ (0, B.jsx)(mt, { "data-f": "closesaved", onClick: q.closeSaved, children: "Close" })
        ] }),
        ws(l.list)
      ] }),
      d && /* @__PURE__ */ (0, B.jsxs)("div", { children: [
        c && Tm("ae isn't running. What you changed stays here, and can be saved once it's back."),
        u && !c && Tm(`Not saved. ${u}`),
        n && !c && Tm(`ae couldn't read them. ${n}`),
        [...o].map(([h, b]) => /* @__PURE__ */ (0, B.jsxs)("p", { className: "trouble", role: "alert", children: [
          `${h === Vu ? "" : `${q.nameOf(h)}: `}${b} `,
          /* @__PURE__ */ (0, B.jsx)(mt, { "data-f": `read${h}`, onClick: () => q.readAgain(h), children: "Read them again" })
        ] }, h)),
        f > 0 && /* @__PURE__ */ (0, B.jsx)("p", { className: "trouble", children: p.length ? `Not saved. ${p.join(" and ")}: its tickets can't move yet. Why is under \u201CIts tickets\u201D.` : "Not saved. Put right what's marked, and save again." }),
        s.length > 0 && /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
          /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "Not saved yet:" }),
          ws(s)
        ] })
      ] })
    ] }),
    s.length > 0 && /* @__PURE__ */ (0, B.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, B.jsx)(_, { variant: "quiet", "data-f": "putback", disabled: a, onClick: q.putBack, children: "Put it back" }),
      /* @__PURE__ */ (0, B.jsx)(_, { variant: "go", "data-f": "savesettings", disabled: a || c || o.size > 0, onClick: () => q.save(), children: a ? "Saving..." : "Save" })
    ] })
  ] }) });
}
var s1 = (t) => [...q.edits].some(([e, l]) => e === Vu && Object.keys(l).some((a) => (/^(projects_folder|agents_at_once)$/.test(a) ? "general" : "tools") === t));
function ET(t) {
  if (t === "general") return Em.trouble() ? `Light or dark, ${Em.trouble()}, this laptop` : "Light or dark, alerts, this laptop";
  if (t === "phone") return "Use ae from your phone";
  if (!q.told.get(Vu)) return "";
  let l = q.toolOf("codex")?.there ? q.valueOf(Vu, "reviewers").split(",")[0] : "claude";
  return `${q.labelOf(q.valueOf(Vu, "tool"))} builds, ${q.labelOf(l)} reviews`;
}
function zT(t, e) {
  return e.id === "projects" ? t.down && !q.told.has(e.project) ? /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "ae isn't running." }) : /* @__PURE__ */ (0, B.jsx)(i1, { context: t, id: e.project }) : e.id === "phone" ? /* @__PURE__ */ (0, B.jsx)(Iy, { context: t }) : q.told.get(Vu) ? e.id === "tools" ? /* @__PURE__ */ (0, B.jsx)(Fy, {}) : /* @__PURE__ */ (0, B.jsx)(Wy, { context: t }) : /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: t.down ? "ae isn't running." : q.ui.trouble || "Looking at what's on this laptop." });
}
function f1({ context: t, at: e, back: l }) {
  let a = [...t.kept.projects.values()], n = () => Ol(t, zm), u = TT(t), i = (c, s, f, p, d, h) => /* @__PURE__ */ (0, B.jsx)(
    Qe,
    {
      id: c,
      name: f,
      why: d ? `${p ? `${p} \xB7 ` : ""}not saved` : p,
      tone: "muted",
      "data-f": s,
      mark: d ? /* @__PURE__ */ (0, B.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }) : void 0,
      current: h === location.hash,
      onOpen: () => xa(t, zm, h)
    },
    c
  ), o = null;
  if (e.id) {
    let c = e.id !== "projects" || t.kept.projects.has(e.project), s = e.id === "projects" ? q.nameOf(e.project) : q.SECTIONS[e.id], f = e.id === "projects" ? q.edits.has(e.project) : s1(e.id);
    o = /* @__PURE__ */ (0, B.jsx)(Ge, { label: s || "Settings", title: /* @__PURE__ */ (0, B.jsx)("span", { tabIndex: -1, "data-f": "setitle", children: s || "Settings" }), aside: f && /* @__PURE__ */ (0, B.jsx)(hs, {}), onClose: n, foot: u, children: /* @__PURE__ */ (0, B.jsx)("div", { className: "lp-form", "data-f": `settings:${e.id}/${e.project}`, inert: q.ui.saving, children: c ? zT(t, e) : t.ready && /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "This project isn't here." }) }) }, `${e.id}/${e.project}`);
  }
  return /* @__PURE__ */ (0, B.jsxs)(
    Jl,
    {
      name: "settings",
      side: El,
      kind: Bu("settings"),
      banner: zl(t),
      opened: o,
      foot: !o && u,
      head: /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
        /* @__PURE__ */ (0, B.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "setback", "aria-label": "Back", onClick: l, children: "\u2039" }),
        /* @__PURE__ */ (0, B.jsx)("h1", { tabIndex: -1, children: "Settings" })
      ] }),
      children: [
        /* @__PURE__ */ (0, B.jsx)(Ha, { title: "This laptop", children: Object.entries(q.SECTIONS).map(([c, s]) => i(c, `sec:${c}`, s, ET(c), s1(c), o1(c))) }),
        /* @__PURE__ */ (0, B.jsx)(Ha, { title: "Projects", children: a.map((c) => i(`project:${c.id}`, `set${c.id}`, c.name, q.standing(c.id), q.edits.has(c.id), o1("projects", c.id))) }),
        !a.length && t.ready && /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "There are no projects yet." })
      ]
    }
  );
}

// screens/index.jsx
var Bn = D(R(), 1);
import * as m1 from "../settings.js";
var OT = ["decided", "health", "new", "plan", "settings"], sE = lm, fE = Qa, Zu = null, Ts = null, ro = "";
function rE(t, e, l) {
  let a = OT.includes(e.view) ? e.view : "";
  if (Zu || (Zu = document.getElementById("screens")), a !== ro && (ro === "plan" && (um(), document.body.classList.remove("selecting")), ro === "decided" && sy(), ro === "new" && wy(), ro = a), Zu.hidden = !a, !a && !Ts) return;
  Ts || (Ts = (0, d1.createRoot)(Zu)), a === "plan" && im(t, e.project, e.open);
  let n = a && /* @__PURE__ */ (0, Bn.jsx)("div", { className: "app", children: a === "plan" ? /* @__PURE__ */ (0, Bn.jsx)(Zy, { project: e.project, needs: l.needs }) : a === "health" ? /* @__PURE__ */ (0, Bn.jsx)(hy, { context: t, at: e, back: l.back }) : a === "decided" ? /* @__PURE__ */ (0, Bn.jsx)(fy, { context: t, at: e }) : a === "settings" ? /* @__PURE__ */ (0, Bn.jsx)(f1, { context: t, at: e, back: l.settingsBack }) : /* @__PURE__ */ (0, Bn.jsx)(Ny, { context: t, back: l.newBack }) });
  globalThis.redraw.around(Zu, () => (0, r1.flushSync)(() => Ts.render(n || null)));
}
function dE(t, e) {
  let { ui: l } = sm;
  if (e.view === "plan") {
    if (l.edit || l.panel || l.picking || l.answering) l.edit = l.panel = l.picking = l.answering = null;
    else if (l.open) {
      Il();
      return;
    } else if (l.picked.size) l.picked.clear();
    else return;
    t.draw();
    return;
  }
  if (e.view === "settings") {
    if (m1.shutAsk()) return;
    if (!e.id) {
      location.hash = "#now";
      return;
    }
  }
  Zu?.querySelector(".pane .head .back")?.click?.();
}
export {
  OT as VIEWS,
  rE as draw,
  dE as escape,
  sE as focusNew,
  fE as stale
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
