var v1 = Object.create;
var zs = Object.defineProperty;
var g1 = Object.getOwnPropertyDescriptor;
var y1 = Object.getOwnPropertyNames;
var b1 = Object.getPrototypeOf, S1 = Object.prototype.hasOwnProperty;
var ol = (t, e) => () => {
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
var jm = ol((G) => {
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
  function xn(t, e, l) {
    this.props = t, this.context = e, this.refs = Hm, this.updater = l || Rm;
  }
  xn.prototype.isReactComponent = {};
  xn.prototype.setState = function(t, e) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, e, "setState");
  };
  xn.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function xm() {
  }
  xm.prototype = xn.prototype;
  function As(t, e, l) {
    this.props = t, this.context = e, this.refs = Hm, this.updater = l || Rm;
  }
  var Ds = As.prototype = new xm();
  Ds.constructor = As;
  Um(Ds, xn.prototype);
  Ds.isPureReactComponent = !0;
  var Dm = Array.isArray;
  function _s() {
  }
  var gt = { H: null, A: null, T: null, S: null }, qm = Object.prototype.hasOwnProperty;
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
  function Hn(t, e, l, a, n) {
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
              return i = t._init, Hn(
                i(t._payload),
                e,
                l,
                a,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = a === "" ? "." + Os(t, 0) : a, Dm(n) ? (l = "", i != null && (l = i.replace(Mm, "$&/") + "/"), Hn(n, e, l, "", function(s) {
        return s;
      })) : n != null && (ks(n) && (n = U1(
        n,
        l + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          Mm,
          "$&/"
        ) + "/") + i
      )), e.push(n)), 1;
    i = 0;
    var c = a === "" ? "." : a + ":";
    if (Dm(t))
      for (var o = 0; o < t.length; o++)
        a = t[o], u = c + Os(a, o), i += Hn(
          a,
          e,
          l,
          u,
          n
        );
    else if (o = R1(t), typeof o == "function")
      for (t = o.call(t), o = 0; !(a = t.next()).done; )
        a = a.value, u = c + Os(a, o++), i += Hn(
          a,
          e,
          l,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return Hn(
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
  function mc(t, e, l) {
    if (t == null) return t;
    var a = [], n = 0;
    return Hn(t, a, "", "", function(u) {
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
    var e = gt.T, l = {};
    l.types = e !== null ? e.types : null, gt.T = l;
    try {
      var a = t(), n = gt.S;
      n !== null && n(l, a), typeof a == "object" && a !== null && typeof a.then == "function" && a.then(_s, km);
    } catch (u) {
      km(u);
    } finally {
      e !== null && l.types !== null && (e.types = l.types), gt.T = e;
    }
  }
  function Ym(t) {
    var e = gt.T;
    if (e !== null) {
      var l = e.types;
      l === null ? e.types = [t] : l.indexOf(t) === -1 && l.push(t);
    } else Lm(Ym.bind(null, t));
  }
  var L1 = {
    map: mc,
    forEach: function(t, e, l) {
      mc(
        t,
        function() {
          e.apply(this, arguments);
        },
        l
      );
    },
    count: function(t) {
      var e = 0;
      return mc(t, function() {
        e++;
      }), e;
    },
    toArray: function(t) {
      return mc(t, function(e) {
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
  G.Activity = k1;
  G.Children = L1;
  G.Component = xn;
  G.Fragment = E1;
  G.Profiler = O1;
  G.PureComponent = As;
  G.StrictMode = z1;
  G.Suspense = D1;
  G.ViewTransition = B1;
  G.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = gt;
  G.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return gt.H.useMemoCache(t);
    }
  };
  G.addTransitionType = Ym;
  G.cache = function(t) {
    return function() {
      return t.apply(null, arguments);
    };
  };
  G.cacheSignal = function() {
    return null;
  };
  G.cloneElement = function(t, e, l) {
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
      for (var i = Array(u), c = 0; c < u; c++)
        i[c] = arguments[c + 2];
      a.children = i;
    }
    return Ms(t.type, n, a);
  };
  G.createContext = function(t) {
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
  G.createElement = function(t, e, l) {
    var a, n = {}, u = null;
    if (e != null)
      for (a in e.key !== void 0 && (u = "" + e.key), e)
        qm.call(e, a) && a !== "key" && a !== "__self" && a !== "__source" && (n[a] = e[a]);
    var i = arguments.length - 2;
    if (i === 1) n.children = l;
    else if (1 < i) {
      for (var c = Array(i), o = 0; o < i; o++)
        c[o] = arguments[o + 2];
      n.children = c;
    }
    if (t && t.defaultProps)
      for (a in i = t.defaultProps, i)
        n[a] === void 0 && (n[a] = i[a]);
    return Ms(t, u, n);
  };
  G.createRef = function() {
    return { current: null };
  };
  G.forwardRef = function(t) {
    return { $$typeof: A1, render: t };
  };
  G.isValidElement = ks;
  G.lazy = function(t) {
    return {
      $$typeof: Bm,
      _payload: { _status: -1, _result: t },
      _init: q1
    };
  };
  G.memo = function(t, e) {
    return {
      $$typeof: M1,
      type: t,
      compare: e === void 0 ? null : e
    };
  };
  G.startTransition = Lm;
  G.unstable_useCacheRefresh = function() {
    return gt.H.useCacheRefresh();
  };
  G.use = function(t) {
    return gt.H.use(t);
  };
  G.useActionState = function(t, e, l) {
    return gt.H.useActionState(t, e, l);
  };
  G.useCallback = function(t, e) {
    return gt.H.useCallback(t, e);
  };
  G.useContext = function(t) {
    return gt.H.useContext(t);
  };
  G.useDebugValue = function() {
  };
  G.useDeferredValue = function(t, e) {
    return gt.H.useDeferredValue(t, e);
  };
  G.useEffect = function(t, e) {
    return gt.H.useEffect(t, e);
  };
  G.useEffectEvent = function(t) {
    return gt.H.useEffectEvent(t);
  };
  G.useId = function() {
    return gt.H.useId();
  };
  G.useImperativeHandle = function(t, e, l) {
    return gt.H.useImperativeHandle(t, e, l);
  };
  G.useInsertionEffect = function(t, e) {
    return gt.H.useInsertionEffect(t, e);
  };
  G.useLayoutEffect = function(t, e) {
    return gt.H.useLayoutEffect(t, e);
  };
  G.useMemo = function(t, e) {
    return gt.H.useMemo(t, e);
  };
  G.useOptimistic = function(t, e) {
    return gt.H.useOptimistic(t, e);
  };
  G.useReducer = function(t, e, l) {
    return gt.H.useReducer(t, e, l);
  };
  G.useRef = function(t) {
    return gt.H.useRef(t);
  };
  G.useState = function(t) {
    return gt.H.useState(t);
  };
  G.useSyncExternalStore = function(t, e, l) {
    return gt.H.useSyncExternalStore(
      t,
      e,
      l
    );
  };
  G.useTransition = function() {
    return gt.H.useTransition();
  };
  G.version = "19.3.1";
});

// node_modules/react/index.js
var Zt = ol((DT, Gm) => {
  "use strict";
  Gm.exports = jm();
});

// node_modules/react-dom/cjs/react-dom.production.js
var Vm = ol((ee) => {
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
  function ua() {
  }
  var oe = {
    d: {
      f: ua,
      r: function() {
        throw Error(Qm(522));
      },
      D: ua,
      C: ua,
      L: ua,
      m: ua,
      X: ua,
      S: ua,
      M: ua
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
  var $u = Y1.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function hc(t, e) {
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
    var e = $u.T, l = oe.p;
    try {
      if ($u.T = null, oe.p = 2, t) return t();
    } finally {
      $u.T = e, oe.p = l, oe.d.f();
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
      var l = e.as, a = hc(l, e.crossOrigin), n = typeof e.integrity == "string" ? e.integrity : void 0, u = typeof e.fetchPriority == "string" ? e.fetchPriority : void 0;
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
          var l = hc(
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
      var l = e.as, a = hc(l, e.crossOrigin);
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
        var l = hc(e.as, e.crossOrigin);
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
    return $u.H.useFormState(t, e, l);
  };
  ee.useFormStatus = function() {
    return $u.H.useHostTransitionStatus();
  };
  ee.version = "19.3.1";
});

// node_modules/react-dom/index.js
var pc = ol((kT, Km) => {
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
var ah = ol((Et) => {
  "use strict";
  function Rs(t, e) {
    var l = t.length;
    t.push(e);
    t: for (; 0 < l; ) {
      var a = l - 1 >>> 1, n = t[a];
      if (0 < vc(n, e))
        t[a] = e, t[l] = n, l = a;
      else break t;
    }
  }
  function sl(t) {
    return t.length === 0 ? null : t[0];
  }
  function yc(t) {
    if (t.length === 0) return null;
    var e = t[0], l = t.pop();
    if (l !== e) {
      t[0] = l;
      t: for (var a = 0, n = t.length, u = n >>> 1; a < u; ) {
        var i = 2 * (a + 1) - 1, c = t[i], o = i + 1, s = t[o];
        if (0 > vc(c, l))
          o < n && 0 > vc(s, c) ? (t[a] = s, t[o] = l, a = o) : (t[a] = c, t[i] = l, a = i);
        else if (o < n && 0 > vc(s, l))
          t[a] = s, t[o] = l, a = o;
        else break t;
      }
    }
    return e;
  }
  function vc(t, e) {
    var l = t.sortIndex - e.sortIndex;
    return l !== 0 ? l : t.id - e.id;
  }
  Et.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? ($m = performance, Et.unstable_now = function() {
    return $m.now();
  }) : (Bs = Date, Jm = Bs.now(), Et.unstable_now = function() {
    return Bs.now() - Jm;
  });
  var $m, Bs, Jm, Bl = [], ia = [], Q1 = 1, Re = null, le = 3, Us = !1, Ju = !1, Wu = !1, Hs = !1, Im = typeof setTimeout == "function" ? setTimeout : null, Pm = typeof clearTimeout == "function" ? clearTimeout : null, Wm = typeof setImmediate < "u" ? setImmediate : null;
  function gc(t) {
    for (var e = sl(ia); e !== null; ) {
      if (e.callback === null) yc(ia);
      else if (e.startTime <= t)
        yc(ia), e.sortIndex = e.expirationTime, Rs(Bl, e);
      else break;
      e = sl(ia);
    }
  }
  function xs(t) {
    if (Wu = !1, gc(t), !Ju)
      if (sl(Bl) !== null)
        Ju = !0, qn || (qn = !0, Iu());
      else {
        var e = sl(ia);
        e !== null && qs(xs, e.startTime - t);
      }
  }
  var qn = !1, Fu = -1, th = 5, eh = -1;
  function lh() {
    return Hs ? !0 : !(Et.unstable_now() - eh < th);
  }
  function Fm() {
    if (Hs = !1, qn) {
      var t = Et.unstable_now();
      eh = t;
      var e = !0;
      try {
        t: {
          Ju = !1, Wu && (Wu = !1, Pm(Fu), Fu = -1), Us = !0;
          var l = le;
          try {
            e: {
              for (gc(t), Re = sl(Bl); Re !== null && !(Re.expirationTime > t && lh()); ) {
                var a = Re.callback;
                if (typeof a == "function") {
                  Re.callback = null, le = Re.priorityLevel;
                  var n = a(
                    Re.expirationTime <= t
                  );
                  if (t = Et.unstable_now(), typeof n == "function") {
                    Re.callback = n, gc(t), e = !0;
                    break e;
                  }
                  Re === sl(Bl) && yc(Bl), gc(t);
                } else yc(Bl);
                Re = sl(Bl);
              }
              if (Re !== null) e = !0;
              else {
                var u = sl(ia);
                u !== null && qs(
                  xs,
                  u.startTime - t
                ), e = !1;
              }
            }
            break t;
          } finally {
            Re = null, le = l, Us = !1;
          }
          e = void 0;
        }
      } finally {
        e ? Iu() : qn = !1;
      }
    }
  }
  var Iu;
  typeof Wm == "function" ? Iu = function() {
    Wm(Fm);
  } : Iu = function() {
    Im(Fm, 0);
  };
  var BT, RT;
  function qs(t, e) {
    Fu = Im(function() {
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
    }, l > a ? (t.sortIndex = l, Rs(ia, t), sl(Bl) === null && t === sl(ia) && (Wu ? (Pm(Fu), Fu = -1) : Wu = !0, qs(xs, l - a))) : (t.sortIndex = n, Rs(Bl, t), Ju || Us || (Ju = !0, qn || (qn = !0, Iu()))), t;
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
var uh = ol((HT, nh) => {
  "use strict";
  nh.exports = ah();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var V0 = ol((ts) => {
  "use strict";
  var Lt = uh(), Qp = Zt(), V1 = pc();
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
  function Li(t) {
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
    if (Li(t) !== t)
      throw Error(N(188));
  }
  function Z1(t) {
    var e = t.alternate;
    if (!e) {
      if (e = Li(t), e === null) throw Error(N(188));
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
        for (var i = !1, c = n.child; c; ) {
          if (c === l) {
            i = !0, l = n, a = u;
            break;
          }
          if (c === a) {
            i = !0, a = n, l = u;
            break;
          }
          c = c.sibling;
        }
        if (!i) {
          for (c = u.child; c; ) {
            if (c === l) {
              i = !0, l = u, a = n;
              break;
            }
            if (c === a) {
              i = !0, a = u, l = n;
              break;
            }
            c = c.sibling;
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
  function be(t, e, l, a, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && l(t, a, n, u) || (t.tag !== 22 || t.memoizedState === null) && (e || t.tag !== 5 && t.tag !== 27) && be(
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
  function gn(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function ch(t) {
    var e = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (e = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return e;
  }
  function Jp(t) {
    var e = [null, null], l = gn(t);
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
  var Vn = null, gf = null;
  function K1(t, e, l) {
    return t === l ? !0 : t === e ? (Vn = t, !0) : !1;
  }
  function $1(t, e, l) {
    return t === l ? (gf = t, !1) : t === e ? (gf !== null && (Vn = t), !0) : !1;
  }
  function oh(t) {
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
  var dt = Object.assign, J1 = /* @__PURE__ */ Symbol.for("react.element"), bc = /* @__PURE__ */ Symbol.for("react.transitional.element"), ui = /* @__PURE__ */ Symbol.for("react.portal"), Zn = /* @__PURE__ */ Symbol.for("react.fragment"), Fp = /* @__PURE__ */ Symbol.for("react.strict_mode"), bf = /* @__PURE__ */ Symbol.for("react.profiler"), Ip = /* @__PURE__ */ Symbol.for("react.consumer"), pl = /* @__PURE__ */ Symbol.for("react.context"), Cr = /* @__PURE__ */ Symbol.for("react.forward_ref"), Sf = /* @__PURE__ */ Symbol.for("react.suspense"), Nf = /* @__PURE__ */ Symbol.for("react.suspense_list"), Ar = /* @__PURE__ */ Symbol.for("react.memo"), fa = /* @__PURE__ */ Symbol.for("react.lazy"), wf = /* @__PURE__ */ Symbol.for("react.activity"), W1 = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), F1 = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Tf = /* @__PURE__ */ Symbol.for("react.view_transition"), I1 = /* @__PURE__ */ Symbol.for("react.recoverable"), sh = Symbol.iterator;
  function Pu(t) {
    return t === null || typeof t != "object" ? null : (t = sh && t[sh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var P1 = /* @__PURE__ */ Symbol.for("react.client.reference");
  function Ef(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === P1 ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case Zn:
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
        case ui:
          return "Portal";
        case pl:
          return t.displayName || "Context";
        case Ip:
          return (t._context.displayName || "Context") + ".Consumer";
        case Cr:
          var e = t.render;
          return t = t.displayName, t || (t = e.displayName || e.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case Ar:
          return e = t.displayName || null, e !== null ? e : Ef(t.type) || "Memo";
        case fa:
          e = t._payload, t = t._init;
          try {
            return Ef(t(e));
          } catch {
          }
      }
    return null;
  }
  var ii = Array.isArray, j = Qp.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, nt = V1.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, an = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, zf = [], Kn = -1;
  function wl(t) {
    return { current: t };
  }
  function Wt(t) {
    0 > Kn || (t.current = zf[Kn], zf[Kn] = null, Kn--);
  }
  function St(t, e) {
    Kn++, zf[Kn] = t.current, t.current = e;
  }
  var bl = wl(null), Ti = wl(null), ba = wl(null), uo = wl(null);
  function io(t, e) {
    switch (St(ba, e), St(Ti, t), St(bl, null), e.nodeType) {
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
    Wt(bl), St(bl, t);
  }
  function mu() {
    Wt(bl), Wt(Ti), Wt(ba);
  }
  function Of(t) {
    var e = t.memoizedState;
    e !== null && (Tu._currentValue = e.memoizedState, St(uo, t)), e = bl.current;
    var l = S0(e, t.type);
    e !== l && (St(Ti, t), St(bl, l));
  }
  function co(t) {
    Ti.current === t && (Wt(bl), Wt(Ti)), uo.current === t && (Wt(uo), Tu._currentValue = an);
  }
  var Ls, fh;
  function oa(t) {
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
              var v = function() {
                throw Error();
              };
              if (Object.defineProperty(v.prototype, "props", {
                set: function() {
                  throw Error();
                }
              }), typeof Reflect == "object" && Reflect.construct) {
                try {
                  Reflect.construct(v, []);
                } catch (b) {
                  var d = b;
                }
                Reflect.construct(t, [], v);
              } else {
                try {
                  v.call();
                } catch (b) {
                  d = b;
                }
                v = !1;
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
                  }), v = !0, new t();
                } finally {
                  v && (h !== void 0 ? Object.defineProperty(t.prototype, "props", h) : delete t.prototype.props);
                }
              }
            } else {
              try {
                throw Error();
              } catch (b) {
                d = b;
              }
              (v = t()) && typeof v.catch == "function" && v.catch(function() {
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
      var u = a.DetermineComponentFrameRoot(), i = u[0], c = u[1];
      if (i && c) {
        var o = i.split(`
`), s = c.split(`
`);
        for (n = a = 0; a < o.length && !o[a].includes("DetermineComponentFrameRoot"); )
          a++;
        for (; n < s.length && !s[n].includes(
          "DetermineComponentFrameRoot"
        ); )
          n++;
        if (a === o.length || n === s.length)
          for (a = o.length - 1, n = s.length - 1; 1 <= a && 0 <= n && o[a] !== s[n]; )
            n--;
        for (; 1 <= a && 0 <= n; a--, n--)
          if (o[a] !== s[n]) {
            if (a !== 1 || n !== 1)
              do
                if (a--, n--, 0 > n || o[a] !== s[n]) {
                  var f = `
` + o[a].replace(" at new ", " at ");
                  return t.displayName && f.includes("<anonymous>") && (f = f.replace("<anonymous>", t.displayName)), f;
                }
              while (1 <= a && 0 <= n);
            break;
          }
      }
    } finally {
      Ys = !1, Error.prepareStackTrace = l;
    }
    return (l = t ? t.displayName || t.name : "") ? oa(l) : "";
  }
  function tb(t, e) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return oa(t.type);
      case 16:
        return oa("Lazy");
      case 13:
        return t.child !== e && e !== null ? oa("Suspense Fallback") : oa("Suspense");
      case 19:
        return oa("SuspenseList");
      case 0:
      case 15:
        return js(t.type, !1);
      case 11:
        return js(t.type.render, !1);
      case 1:
        return js(t.type, !0);
      case 31:
        return oa("Activity");
      case 30:
        return oa("ViewTransition");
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
  var _f = Object.prototype.hasOwnProperty, Dr = Lt.unstable_scheduleCallback, Gs = Lt.unstable_cancelCallback, eb = Lt.unstable_shouldYield, lb = Lt.unstable_requestPaint, Oe = Lt.unstable_now, ab = Lt.unstable_getCurrentPriorityLevel, Pp = Lt.unstable_ImmediatePriority, tv = Lt.unstable_UserBlockingPriority, oo = Lt.unstable_NormalPriority, nb = Lt.unstable_LowPriority, ev = Lt.unstable_IdlePriority, ub = Lt.log, ib = Lt.unstable_setDisableYieldValue, Yi = null, _e = null;
  function ma(t) {
    if (typeof ub == "function" && ib(t), _e && typeof _e.setStrictMode == "function")
      try {
        _e.setStrictMode(Yi, t);
      } catch {
      }
  }
  var Ce = Math.clz32 ? Math.clz32 : sb, cb = Math.log, ob = Math.LN2;
  function sb(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (cb(t) / ob | 0) | 0;
  }
  var Sc = 256, Nc = 262144, wc = 4194304;
  function Ia(t) {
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
  function Uo(t, e, l) {
    var a = t.pendingLanes;
    if (a === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var c = a & 134217727;
    return c !== 0 ? (a = c & ~u, a !== 0 ? n = Ia(a) : (i &= c, i !== 0 ? n = Ia(i) : l || (l = c & ~t, l !== 0 && (n = Ia(l))))) : (c = a & ~u, c !== 0 ? n = Ia(c) : i !== 0 ? n = Ia(i) : l || (l = a & ~t, l !== 0 && (n = Ia(l)))), n === 0 ? 0 : e !== 0 && e !== n && (e & u) === 0 && (u = n & -n, l = e & -e, u >= l || u === 32 && (l & 4194048) !== 0) ? e : n;
  }
  function ji(t, e) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & e) === 0;
  }
  function lv(t, e) {
    (e & 8) !== 0 && (e |= e & 32);
    var l = t.entangledLanes;
    if (l !== 0)
      for (t = t.entanglements, l &= e; 0 < l; ) {
        var a = 31 - Ce(l), n = 1 << a;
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
    var t = wc;
    return wc <<= 1, (wc & 62914560) === 0 && (wc = 4194304), t;
  }
  function Xs(t) {
    for (var e = [], l = 0; 31 > l; l++) e.push(t);
    return e;
  }
  function Gi(t, e) {
    t.pendingLanes |= e, e !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function rb(t, e, l, a, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = l, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= l, t.entangledLanes &= l, t.errorRecoveryDisabledLanes &= l, t.shellSuspendCounter = 0;
    var c = t.entanglements, o = t.expirationTimes, s = t.hiddenUpdates;
    for (l = i & ~l; 0 < l; ) {
      var f = 31 - Ce(l), v = 1 << f;
      c[f] = 0, o[f] = -1;
      var d = s[f];
      if (d !== null)
        for (s[f] = null, f = 0; f < d.length; f++) {
          var h = d[f];
          h !== null && (h.lane &= -536870913);
        }
      l &= ~v;
    }
    a !== 0 && nv(t, a, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~e));
  }
  function nv(t, e, l) {
    t.pendingLanes |= e, t.suspendedLanes &= ~e;
    var a = 31 - Ce(e);
    t.entangledLanes |= e, t.entanglements[a] = t.entanglements[a] | 1073741824 | l & 261930;
  }
  function uv(t, e) {
    var l = t.entangledLanes |= e;
    for (t = t.entanglements; l; ) {
      var a = 31 - Ce(l), n = 1 << a;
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
  function cv() {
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
  var Zl = Math.random().toString(36).slice(2), $t = "__reactFiber$" + Zl, Se = "__reactProps$" + Zl, Ou = "__reactContainer$" + Zl, mh = "__reactEvents$" + Zl, db = "__reactListeners$" + Zl, mb = "__reactHandles$" + Zl, hh = "__reactResources$" + Zl, Xi = "__reactMarker$" + Zl, so = "__reactLoad$" + Zl;
  function Ho(t) {
    delete t[$t], delete t[Se], delete t[db], delete t[mb];
  }
  function en(t) {
    var e;
    if (e = t[$t]) return e;
    for (var l = t.parentNode; l; ) {
      if (e = l[Ou] || l[$t]) {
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
  function _u(t) {
    if (t = t[$t] || t[Ou]) {
      var e = t.tag;
      if (e === 5 || e === 6 || e === 13 || e === 31 || e === 26 || e === 27 || e === 3)
        return t;
    }
    return null;
  }
  function ci(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t.stateNode;
    throw Error(N(33));
  }
  function au(t) {
    var e = t[hh];
    return e || (e = t[hh] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), e;
  }
  function Qt(t) {
    t[Xi] = !0;
  }
  function ov(t) {
    t[so] = void 0;
  }
  var sv = /* @__PURE__ */ new Set(), fv = {};
  function yn(t, e) {
    hu(t, e), hu(t + "Capture", e);
  }
  function hu(t, e) {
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
  function Yc(t, e, l) {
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
  function Tc(t, e, l) {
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
  function Rl(t, e, l, a) {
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
  function we(t) {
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
  function Le(t) {
    return t.replace(
      gb,
      function(e) {
        return "\\" + e.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function Af(t, e, l, a, n, u, i, c) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), e != null ? i === "number" ? (e === 0 && t.value === "" || t.value != e) && (t.value = "" + we(e)) : t.value !== "" + we(e) && (t.value = "" + we(e)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), e != null ? i === "number" && t.value == e ? Qs(t, we(t.value)) : Qs(t, we(e)) : l != null ? Qs(t, we(l)) : a != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), c != null && typeof c != "function" && typeof c != "symbol" && typeof c != "boolean" ? t.name = "" + we(c) : t.removeAttribute("name");
  }
  function mv(t, e, l, a, n, u, i, c) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), e != null || l != null) {
      if (!(u !== "submit" && u !== "reset" || e != null)) {
        Cf(t);
        return;
      }
      l = l != null ? "" + we(l) : "", e = e != null ? "" + we(e) : l, c || e === t.value || (t.value = e), t.defaultValue = e;
    }
    a = a ?? n, a = typeof a != "function" && typeof a != "symbol" && !!a, t.checked = c ? t.checked : !!a, t.defaultChecked = !!a, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), Cf(t);
  }
  function Qs(t, e) {
    t.defaultValue !== "" + e && (t.defaultValue = "" + e);
  }
  function nu(t, e, l, a) {
    if (t = t.options, e) {
      e = {};
      for (var n = 0; n < l.length; n++)
        e["$" + l[n]] = !0;
      for (l = 0; l < t.length; l++)
        n = e.hasOwnProperty("$" + t[l].value), t[l].selected !== n && (t[l].selected = n), n && a && (t[l].defaultSelected = !0);
    } else {
      for (l = "" + we(l), e = null, n = 0; n < t.length; n++) {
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
    if (e != null && (e = "" + we(e), e !== t.value && (t.value = e), l == null)) {
      t.defaultValue !== e && (t.defaultValue = e);
      return;
    }
    t.defaultValue = l != null ? "" + we(l) : "";
  }
  function pv(t, e, l, a) {
    if (e == null) {
      if (a != null) {
        if (l != null) throw Error(N(92));
        if (ii(a)) {
          if (1 < a.length) throw Error(N(93));
          a = a[0];
        }
        l = a;
      }
      l == null && (l = ""), e = l;
    }
    l = we(e), t.defaultValue = l, a = t.textContent, a === l && a !== "" && a !== null && (t.value = a), Cf(t);
  }
  function pu(t, e) {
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
  function jc(t) {
    return Sb.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function vl() {
  }
  var Df = null;
  function Rr(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var $n = null, uu = null;
  function bh(t) {
    var e = _u(t);
    if (e && (t = e.stateNode)) {
      var l = t[Se] || null;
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
              'input[name="' + Le(
                "" + e
              ) + '"][type="radio"]'
            ), e = 0; e < l.length; e++) {
              var a = l[e];
              if (a !== t && a.form === t.form) {
                var n = a[Se] || null;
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
          e = l.value, e != null && nu(t, !!l.multiple, e, !1);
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
      if (Vs = !1, ($n !== null || uu !== null) && (Wo(), $n && (e = $n, t = uu, uu = $n = null, bh(e), t)))
        for (e = 0; e < t.length; e++) bh(t[e]);
    }
  }
  function Ei(t, e) {
    var l = t.stateNode;
    if (l === null) return null;
    var a = l[Se] || null;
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
  var Yl = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), Mf = !1;
  if (Yl)
    try {
      Ln = {}, Object.defineProperty(Ln, "passive", {
        get: function() {
          Mf = !0;
        }
      }), window.addEventListener("test", Ln, Ln), window.removeEventListener("test", Ln, Ln);
    } catch {
      Mf = !1;
    }
  var Ln, ha = null, Ur = null, Gc = null;
  function yv() {
    if (Gc) return Gc;
    var t, e = Ur, l = e.length, a, n = "value" in ha ? ha.value : ha.textContent, u = n.length;
    for (t = 0; t < l && e[t] === n[t]; t++) ;
    var i = l - t;
    for (a = 1; a <= i && e[l - a] === n[u - a]; a++) ;
    return Gc = n.slice(t, 1 < a ? 1 - a : void 0);
  }
  function Xc(t) {
    var e = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && e === 13 && (t = 13)) : t = e, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function Ec() {
    return !0;
  }
  function Sh() {
    return !1;
  }
  function de(t) {
    function e(l, a, n, u, i) {
      this._reactName = l, this._targetInst = n, this.type = a, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var c in t)
        t.hasOwnProperty(c) && (l = t[c], this[c] = l ? l(u) : u[c]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? Ec : Sh, this.isPropagationStopped = Sh, this;
    }
    return dt(e.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var l = this.nativeEvent;
        l && (l.preventDefault ? l.preventDefault() : typeof l.returnValue != "unknown" && (l.returnValue = !1), this.isDefaultPrevented = Ec);
      },
      stopPropagation: function() {
        var l = this.nativeEvent;
        l && (l.stopPropagation ? l.stopPropagation() : typeof l.cancelBubble != "unknown" && (l.cancelBubble = !0), this.isPropagationStopped = Ec);
      },
      persist: function() {
      },
      isPersistent: Ec
    }), e;
  }
  var Ra = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, xo = de(Ra), Qi = dt({}, Ra, { view: 0, detail: 0 }), Nb = de(Qi), Zs, Ks, ti, qo = dt({}, Qi, {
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
      return "movementX" in t ? t.movementX : (t !== ti && (ti && t.type === "mousemove" ? (Zs = t.screenX - ti.screenX, Ks = t.screenY - ti.screenY) : Ks = Zs = 0, ti = t), Zs);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : Ks;
    }
  }), Nh = de(qo), wb = dt({}, qo, { dataTransfer: 0 }), Tb = de(wb), Eb = dt({}, Qi, { relatedTarget: 0 }), $s = de(Eb), zb = dt({}, Ra, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), Ob = de(zb), _b = dt({}, Ra, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), Cb = de(_b), Ab = dt({}, Ra, { data: 0 }), wh = de(Ab), Db = {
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
  var Rb = dt({}, Qi, {
    key: function(t) {
      if (t.key) {
        var e = Db[t.key] || t.key;
        if (e !== "Unidentified") return e;
      }
      return t.type === "keypress" ? (t = Xc(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? Mb[t.keyCode] || "Unidentified" : "";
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
      return t.type === "keypress" ? Xc(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? Xc(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), Ub = de(Rb), Hb = dt({}, qo, {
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
  }), Th = de(Hb), xb = dt({}, Ra, { submitter: 0 }), qb = de(xb), Lb = dt({}, Qi, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: Hr
  }), Yb = de(Lb), jb = dt({}, Ra, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), Gb = de(jb), Xb = dt({}, qo, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), Qb = de(Xb), Vb = dt({}, Ra, {
    newState: 0,
    oldState: 0,
    source: 0
  }), Zb = de(Vb), Kb = [9, 13, 27, 32], xr = Yl && "CompositionEvent" in window, fi = null;
  Yl && "documentMode" in document && (fi = document.documentMode);
  var $b = Yl && "TextEvent" in window && !fi, bv = Yl && (!xr || fi && 8 < fi && 11 >= fi), Eh = " ", zh = !1;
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
  var Jn = !1;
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
    if (Jn)
      return t === "compositionend" || !xr && Sv(t, e) ? (t = yv(), Gc = Ur = ha = null, Jn = !1, t) : null;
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
    $n ? uu ? uu.push(a) : uu = [a] : $n = a, e = ko(e, "onChange"), 0 < e.length && (l = new xo(
      "onChange",
      "change",
      null,
      l,
      a
    ), t.push({ event: l, listeners: e }));
  }
  var ri = null, zi = null;
  function Ib(t) {
    g0(t, 0);
  }
  function Lo(t) {
    var e = ci(t);
    if (dv(e)) return t;
  }
  function _h(t, e) {
    if (t === "change") return e;
  }
  var Tv = !1;
  Yl && (Yl ? (Oc = "oninput" in document, Oc || (Js = document.createElement("div"), Js.setAttribute("oninput", "return;"), Oc = typeof Js.oninput == "function"), zc = Oc) : zc = !1, Tv = zc && (!document.documentMode || 9 < document.documentMode));
  var zc, Oc, Js;
  function Ch() {
    ri && (ri.detachEvent("onpropertychange", Ev), zi = ri = null);
  }
  function Ev(t) {
    if (t.propertyName === "value" && Lo(zi)) {
      var e = [];
      wv(
        e,
        zi,
        t,
        Rr(t)
      ), gv(Ib, e);
    }
  }
  function Pb(t, e, l) {
    t === "focusin" ? (Ch(), ri = e, zi = l, ri.attachEvent("onpropertychange", Ev)) : t === "focusout" && Ch();
  }
  function tS(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return Lo(zi);
  }
  function eS(t, e) {
    if (t === "click") return Lo(e);
  }
  function lS(t, e) {
    if (t === "input" || t === "change")
      return Lo(e);
  }
  function aS(t, e) {
    return t === e && (t !== 0 || 1 / t === 1 / e) || t !== t && e !== e;
  }
  var De = typeof Object.is == "function" ? Object.is : aS;
  function Oi(t, e) {
    if (De(t, e)) return !0;
    if (typeof t != "object" || t === null || typeof e != "object" || e === null)
      return !1;
    var l = Object.keys(t), a = Object.keys(e);
    if (l.length !== a.length) return !1;
    for (a = 0; a < l.length; a++) {
      var n = l[a];
      if (!_f.call(e, n) || !De(t[n], e[n]))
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
  var nS = Yl && "documentMode" in document && 11 >= document.documentMode, Wn = null, Bf = null, di = null, Rf = !1;
  function Mh(t, e, l) {
    var a = l.window === l ? l.document : l.nodeType === 9 ? l : l.ownerDocument;
    Rf || Wn == null || Wn !== kf(a) || (a = Wn, "selectionStart" in a && qr(a) ? a = { start: a.selectionStart, end: a.selectionEnd } : (a = (a.ownerDocument && a.ownerDocument.defaultView || window).getSelection(), a = {
      anchorNode: a.anchorNode,
      anchorOffset: a.anchorOffset,
      focusNode: a.focusNode,
      focusOffset: a.focusOffset
    }), di && Oi(di, a) || (di = a, a = ko(Bf, "onSelect"), 0 < a.length && (e = new xo(
      "onSelect",
      "select",
      null,
      e,
      l
    ), t.push({ event: e, listeners: a }), e.target = Wn)));
  }
  function Wa(t, e) {
    var l = {};
    return l[t.toLowerCase()] = e.toLowerCase(), l["Webkit" + t] = "webkit" + e, l["Moz" + t] = "moz" + e, l;
  }
  var Fn = {
    animationend: Wa("Animation", "AnimationEnd"),
    animationiteration: Wa("Animation", "AnimationIteration"),
    animationstart: Wa("Animation", "AnimationStart"),
    transitionrun: Wa("Transition", "TransitionRun"),
    transitionstart: Wa("Transition", "TransitionStart"),
    transitioncancel: Wa("Transition", "TransitionCancel"),
    transitionend: Wa("Transition", "TransitionEnd")
  }, Ws = {}, _v = {};
  Yl && (_v = document.createElement("div").style, "AnimationEvent" in window || (delete Fn.animationend.animation, delete Fn.animationiteration.animation, delete Fn.animationstart.animation), "TransitionEvent" in window || delete Fn.transitionend.transition);
  function bn(t) {
    if (Ws[t]) return Ws[t];
    if (!Fn[t]) return t;
    var e = Fn[t], l;
    for (l in e)
      if (e.hasOwnProperty(l) && l in _v)
        return Ws[t] = e[l];
    return t;
  }
  var Cv = bn("animationend"), Av = bn("animationiteration"), Dv = bn("animationstart"), uS = bn("transitionrun"), iS = bn("transitionstart"), cS = bn("transitioncancel"), Mv = bn("transitionend"), kv = /* @__PURE__ */ new Map(), Uf = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  Uf.push("scrollEnd");
  function el(t, e) {
    kv.set(t, e), yn(e, [t]);
  }
  var oS = 0;
  function jl(t, e) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (e.autoName !== null) return e.autoName;
    t = tl.identifierPrefix;
    var l = oS++;
    return t = "_" + t + "t_" + l.toString(32) + "_", e.autoName = t;
  }
  function kh(t) {
    if (t == null || typeof t == "string")
      return t;
    var e = null, l = du;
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
  function Kl(t, e) {
    return t = kh(t), e = kh(e), e == null ? t === "auto" ? null : t : e === "auto" ? null : e;
  }
  var fo = typeof reportError == "function" ? reportError : function(t) {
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
  }, He = [], In = 0, Lr = 0;
  function Yo() {
    for (var t = In, e = Lr = In = 0; e < t; ) {
      var l = He[e];
      He[e++] = null;
      var a = He[e];
      He[e++] = null;
      var n = He[e];
      He[e++] = null;
      var u = He[e];
      if (He[e++] = null, a !== null && n !== null) {
        var i = a.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), a.pending = n;
      }
      u !== 0 && Bv(l, n, u);
    }
  }
  function jo(t, e, l, a) {
    He[In++] = t, He[In++] = e, He[In++] = l, He[In++] = a, Lr |= a, t.lanes |= a, t = t.alternate, t !== null && (t.lanes |= a);
  }
  function Yr(t, e, l, a) {
    return jo(t, e, l, a), ro(t);
  }
  function Sn(t, e) {
    return jo(t, null, null, e), ro(t);
  }
  function Bv(t, e, l) {
    t.lanes |= l;
    var a = t.alternate;
    a !== null && (a.lanes |= l);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= l, a = u.alternate, a !== null && (a.childLanes |= l), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && e !== null && (n = 31 - Ce(l), t = u.hiddenUpdates, a = t[n], a === null ? t[n] = [e] : a.push(e), e.lane = l | 536870912), u) : null;
  }
  function ro(t) {
    if (50 < wi)
      throw wi = 0, Pc = null, Error(N(185));
    for (var e = t.return; e !== null; )
      t = e, e = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var Pn = {};
  function sS(t, e, l, a) {
    this.tag = t, this.key = l, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = e, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = a, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function ge(t, e, l, a) {
    return new sS(t, e, l, a);
  }
  function jr(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function ql(t, e) {
    var l = t.alternate;
    return l === null ? (l = ge(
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
  function Qc(t, e, l, a, n, u) {
    var i = 0;
    if (a = t, typeof a == "function") jr(a) && (i = 1);
    else if (typeof a == "string")
      i = UN(
        t,
        l,
        bl.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (a) {
        case wf:
          return t = ge(31, l, e, n), t.elementType = wf, t.lanes = u, t;
        case Zn:
          return nn(l.children, n, u, e);
        case Fp:
          i = 8, n |= 24;
          break;
        case bf:
          return t = ge(12, l, e, n | 2), t.elementType = bf, t.lanes = u, t;
        case Sf:
          return t = ge(13, l, e, n), t.elementType = Sf, t.lanes = u, t;
        case Nf:
          return t = ge(19, l, e, n), t.elementType = Nf, t.lanes = u, t;
        case W1:
        case Tf:
          return t = n | 32, t = ge(30, l, e, t), t.elementType = Tf, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof a == "object" && a !== null)
            switch (a.$$typeof) {
              case pl:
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
              case fa:
                i = 16, a = null;
                break t;
            }
          i = 29, l = Error(
            N(130, t === null ? "null" : typeof t, "")
          ), a = null;
      }
    return e = ge(i, l, e, n), e.elementType = t, e.type = a, e.lanes = u, e;
  }
  function nn(t, e, l, a) {
    return t = ge(7, t, a, e), t.lanes = l, t;
  }
  function Fs(t, e, l) {
    return t = ge(6, t, null, e), t.lanes = l, t;
  }
  function Uv(t) {
    var e = ge(18, null, null, 0);
    return e.stateNode = t, e;
  }
  function Is(t, e, l) {
    return e = ge(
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
  function Ye(t, e) {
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
  var tu = [], eu = 0, mo = null, _i = 0, xe = [], qe = 0, Aa = null, gl = 1, yl = "";
  function Hl(t, e) {
    tu[eu++] = _i, tu[eu++] = mo, mo = t, _i = e;
  }
  function Hv(t, e, l) {
    xe[qe++] = gl, xe[qe++] = yl, xe[qe++] = Aa, Aa = t;
    var a = gl;
    t = yl;
    var n = 32 - Ce(a) - 1;
    a &= ~(1 << n), l += 1;
    var u = 32 - Ce(e) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (a & (1 << i) - 1).toString(32), a >>= i, n -= i, gl = 1 << 32 - Ce(e) + n | l << n | a, yl = u + t;
    } else
      gl = 1 << u | l << n | a, yl = t;
  }
  function Go(t) {
    t.return !== null && (Hl(t, 1), Hv(t, 1, 0));
  }
  function Gr(t) {
    for (; t === mo; )
      mo = tu[--eu], tu[eu] = null, _i = tu[--eu], tu[eu] = null;
    for (; t === Aa; )
      Aa = xe[--qe], xe[qe] = null, yl = xe[--qe], xe[qe] = null, gl = xe[--qe], xe[qe] = null;
  }
  function xv(t, e) {
    xe[qe++] = gl, xe[qe++] = yl, xe[qe++] = Aa, gl = e.id, yl = e.overflow, Aa = t;
  }
  var Vt = null, bt = null, K = !1, Sa = null, je = !1, Hf = Error(N(519));
  function Da(t) {
    var e = Error(
      N(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw Ci(Ye(e, t)), Hf;
  }
  function Rh(t) {
    var e = t.stateNode, l = t.type, a = t.memoizedProps;
    switch (e[$t] = t, e[Se] = a, l) {
      case "dialog":
        W("cancel", e), W("close", e);
        break;
      case "iframe":
      case "object":
      case "embed":
        W("load", e);
        break;
      case "video":
      case "audio":
        for (l = 0; l < ki.length; l++)
          W(ki[l], e);
        break;
      case "source":
        W("error", e);
        break;
      case "img":
      case "image":
      case "link":
        W("error", e), W("load", e);
        break;
      case "details":
        W("toggle", e);
        break;
      case "input":
        W("invalid", e), mv(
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
        W("invalid", e);
        break;
      case "textarea":
        W("invalid", e), pv(e, a.value, a.defaultValue, a.children);
    }
    l = a.children, typeof l != "string" && typeof l != "number" && typeof l != "bigint" || e.textContent === "" + l || a.suppressHydrationWarning === !0 || b0(e.textContent, l) ? (a.popover != null && (W("beforetoggle", e), W("toggle", e)), a.onScroll != null && W("scroll", e), a.onScrollEnd != null && W("scrollend", e), a.onClick != null && (e.onclick = vl), e = !0) : e = !1, e || Da(t, !0);
  }
  function ho(t) {
    for (Vt = t.return; Vt; )
      switch (Vt.tag) {
        case 5:
        case 31:
        case 13:
          je = !1;
          return;
        case 27:
        case 3:
          je = !0;
          return;
        default:
          Vt = Vt.return;
      }
  }
  function Yn(t) {
    if (t !== Vt) return !1;
    if (!K) return ho(t), K = !0, !1;
    var e = t.tag, l;
    if ((l = e !== 3 && e !== 27) && ((l = e === 5) && (l = t.type, l = !(l !== "form" && l !== "button") || Sr(t.type, t.memoizedProps)), l = !l), l && bt && Da(t), ho(t), e === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      bt = Dp(t);
    } else if (e === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      bt = Dp(t);
    } else
      e === 27 ? (e = bt, Ua(t.type) ? (t = Er, Er = null, bt = t) : bt = e) : bt = Vt ? Ge(t.stateNode.nextSibling) : null;
    return !0;
  }
  function sn() {
    bt = Vt = null, K = !1;
  }
  function Ps() {
    var t = Sa;
    return t !== null && (pe === null ? pe = t : pe.push.apply(
      pe,
      t
    ), Sa = null), t;
  }
  function Ci(t) {
    Sa === null ? Sa = [t] : Sa.push(t);
  }
  var xf = wl(null), Nn = null, xl = null;
  function pa(t, e, l) {
    St(xf, e._currentValue), e._currentValue = l;
  }
  function Ll(t) {
    t._currentValue = xf.current, Wt(xf);
  }
  function Vc(t, e, l) {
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
          var c = u;
          u = n;
          for (var o = 0; o < e.length; o++)
            if (c.context === e[o]) {
              u.lanes |= l, c = u.alternate, c !== null && (c.lanes |= l), Vc(
                u.return,
                l,
                t
              ), a || (i = null);
              break t;
            }
          u = c.next;
        }
      } else if (n.tag === 18) {
        if (i = n.return, i === null) throw Error(N(341));
        i.lanes |= l, u = i.alternate, u !== null && (u.lanes |= l), Vc(i, l, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= l, i = n.alternate, i !== null && (i.lanes |= l), Vc(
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
  function fn(t, e, l, a) {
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
          var c = n.type;
          De(n.pendingProps.value, i.value) || (t !== null ? t.push(c) : t = [c]);
        }
      } else if (n === uo.current) {
        if (i = n.alternate, i === null) throw Error(N(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(Tu) : t = [Tu]);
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
  function po(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!De(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function rn(t) {
    Nn = t, xl = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function Jt(t) {
    return qv(Nn, t);
  }
  function _c(t, e) {
    return Nn === null && rn(t), qv(t, e);
  }
  function qv(t, e) {
    var l = e._currentValue;
    if (e = { context: e, memoizedValue: l, next: null }, xl === null) {
      if (t === null) throw Error(N(308));
      xl = e, t.dependencies = { lanes: 0, firstContext: e }, t.flags |= 524288;
    } else xl = xl.next = e;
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
    $$typeof: pl,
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
  function Vi(t) {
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
  var mi = null, Lf = 0, dn = 0, iu = null;
  function hS(t, e) {
    if (mi === null) {
      var l = mi = [];
      Lf = 0, dn = gd(), iu = {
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
    if (--Lf === 0 && (oi = null, mi !== null)) {
      iu !== null && (iu.status = "fulfilled");
      var t = mi;
      mi = null, dn = 0, iu = null;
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
  var xh = j.S;
  j.S = function(t, e) {
    if (l0 = Oe(), typeof e == "object" && e !== null && typeof e.then == "function" && hS(t, e), oi !== null)
      for (var l = Su; l !== null; )
        Uh(l, oi), l = l.next;
    if (l = t.types, l !== null) {
      for (var a = Su; a !== null; )
        Uh(a, l), a = a.next;
      if (dn !== 0) {
        a = oi, a === null && (a = oi = []);
        for (var n = 0; n < l.length; n++) {
          var u = l[n];
          a.indexOf(u) === -1 && a.push(u);
        }
      }
    }
    xh !== null && xh(t, e);
  };
  var un = wl(null);
  function Qr() {
    var t = un.current;
    return t !== null ? t : rt.pooledCache;
  }
  function Zc(t, e) {
    e === null ? St(un, un.current) : St(un, e.pool);
  }
  function Lv() {
    var t = Qr();
    return t === null ? null : { parent: Ut._currentValue, pool: t };
  }
  var Cu = Error(N(460)), Vr = Error(N(474)), Xo = Error(N(542)), vo = { then: function() {
  } };
  function qh(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function Yv(t, e, l) {
    switch (l = t[l], l === void 0 ? t.push(e) : l !== e && (e.then(vl, vl), e = l), e.status) {
      case "fulfilled":
        return e.value;
      case "rejected":
        throw t = e.reason, Yh(t), t === void 0 && !("reason" in e) ? Error(N(600)) : t;
      default:
        if (typeof e.status == "string") e.then(vl, vl);
        else {
          if (t = rt, t !== null && 100 < t.shellSuspendCounter)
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
        throw cn = e, Cu;
    }
  }
  function Pa(t) {
    try {
      var e = t._init;
      return e(t._payload);
    } catch (l) {
      throw l !== null && typeof l == "object" && typeof l.then == "function" ? (cn = l, Cu) : l;
    }
  }
  var cn = null;
  function Lh() {
    if (cn === null) throw Error(N(459));
    var t = cn;
    return cn = null, t;
  }
  function Yh(t) {
    if (t === Cu || t === Xo)
      throw Error(N(483));
  }
  var cu = null, Ai = 0;
  function Cc(t) {
    var e = Ai;
    return Ai += 1, cu === null && (cu = []), Yv(cu, t, e);
  }
  function ca(t, e) {
    e = e.props.ref, t.ref = e !== void 0 ? e : null;
  }
  function Ac(t, e) {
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
        var p = m.deletions;
        p === null ? (m.deletions = [r], m.flags |= 16) : p.push(r);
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
      return m = ql(m, r), m.index = 0, m.sibling = null, m;
    }
    function u(m, r, p) {
      return m.index = p, t ? (p = m.alternate, p !== null ? (p = p.index, p < r ? (m.flags |= 2, r) : p) : (m.flags |= 134217730, r)) : (m.flags |= 1048576, r);
    }
    function i(m) {
      return t && m.alternate === null && (m.flags |= 134217730), m;
    }
    function c(m, r, p, y) {
      return r === null || r.tag !== 6 ? (r = Fs(p, m.mode, y), r.return = m, r) : (r = n(r, p), r.return = m, r);
    }
    function o(m, r, p, y) {
      var z = p.type;
      return z === Zn ? (m = f(
        m,
        r,
        p.props.children,
        y,
        p.key
      ), ca(m, p), m) : r !== null && (r.elementType === z || typeof z == "object" && z !== null && z.$$typeof === fa && Pa(z) === r.type) ? (r = n(r, p.props), ca(r, p), r.return = m, r) : (r = Qc(
        p.type,
        p.key,
        p.props,
        null,
        m.mode,
        y
      ), ca(r, p), r.return = m, r);
    }
    function s(m, r, p, y) {
      return r === null || r.tag !== 4 || r.stateNode.containerInfo !== p.containerInfo || r.stateNode.implementation !== p.implementation ? (r = Is(p, m.mode, y), r.return = m, r) : (r = n(r, p.children || []), r.return = m, r);
    }
    function f(m, r, p, y, z) {
      return r === null || r.tag !== 7 ? (r = nn(
        p,
        m.mode,
        y,
        z
      ), r.return = m, r) : (r = n(r, p), r.return = m, r);
    }
    function v(m, r, p) {
      if (typeof r == "string" && r !== "" || typeof r == "number" || typeof r == "bigint")
        return r = Fs(
          "" + r,
          m.mode,
          p
        ), r.return = m, r;
      if (typeof r == "object" && r !== null) {
        switch (r.$$typeof) {
          case bc:
            return p = Qc(
              r.type,
              r.key,
              r.props,
              null,
              m.mode,
              p
            ), ca(p, r), p.return = m, p;
          case ui:
            return r = Is(
              r,
              m.mode,
              p
            ), r.return = m, r;
          case fa:
            return r = Pa(r), v(m, r, p);
        }
        if (ii(r) || Pu(r))
          return r = nn(
            r,
            m.mode,
            p,
            null
          ), r.return = m, r;
        if (typeof r.then == "function")
          return v(m, Cc(r), p);
        if (r.$$typeof === pl)
          return v(
            m,
            _c(m, r),
            p
          );
        Ac(m, r);
      }
      return null;
    }
    function d(m, r, p, y) {
      var z = r !== null ? r.key : null;
      if (typeof p == "string" && p !== "" || typeof p == "number" || typeof p == "bigint")
        return z !== null ? null : c(m, r, "" + p, y);
      if (typeof p == "object" && p !== null) {
        switch (p.$$typeof) {
          case bc:
            return p.key === z ? o(m, r, p, y) : null;
          case ui:
            return p.key === z ? s(m, r, p, y) : null;
          case fa:
            return p = Pa(p), d(m, r, p, y);
        }
        if (ii(p) || Pu(p))
          return z !== null ? null : f(m, r, p, y, null);
        if (typeof p.then == "function")
          return d(
            m,
            r,
            Cc(p),
            y
          );
        if (p.$$typeof === pl)
          return d(
            m,
            r,
            _c(m, p),
            y
          );
        Ac(m, p);
      }
      return null;
    }
    function h(m, r, p, y, z) {
      if (typeof y == "string" && y !== "" || typeof y == "number" || typeof y == "bigint")
        return m = m.get(p) || null, c(r, m, "" + y, z);
      if (typeof y == "object" && y !== null) {
        switch (y.$$typeof) {
          case bc:
            return m = m.get(
              y.key === null ? p : y.key
            ) || null, o(r, m, y, z);
          case ui:
            return m = m.get(
              y.key === null ? p : y.key
            ) || null, s(r, m, y, z);
          case fa:
            return y = Pa(y), h(
              m,
              r,
              p,
              y,
              z
            );
        }
        if (ii(y) || Pu(y))
          return m = m.get(p) || null, f(r, m, y, z, null);
        if (typeof y.then == "function")
          return h(
            m,
            r,
            p,
            Cc(y),
            z
          );
        if (y.$$typeof === pl)
          return h(
            m,
            r,
            p,
            _c(r, y),
            z
          );
        Ac(r, y);
      }
      return null;
    }
    function b(m, r, p, y) {
      for (var z = null, R = null, k = r, C = r = 0, it = null; k !== null && C < p.length; C++) {
        k.index > C ? (it = k, k = null) : it = k.sibling;
        var A = d(
          m,
          k,
          p[C],
          y
        );
        if (A === null) {
          k === null && (k = it);
          break;
        }
        t && k && A.alternate === null && e(m, k), r = u(A, r, C), R === null ? z = A : R.sibling = A, R = A, k = it;
      }
      if (C === p.length)
        return l(m, k), K && Hl(m, C), z;
      if (k === null) {
        for (; C < p.length; C++)
          k = v(m, p[C], y), k !== null && (r = u(
            k,
            r,
            C
          ), R === null ? z = k : R.sibling = k, R = k);
        return K && Hl(m, C), z;
      }
      for (k = a(k); C < p.length; C++)
        it = h(
          k,
          m,
          C,
          p[C],
          y
        ), it !== null && (t && (A = it.alternate, A !== null && k.delete(A.key === null ? C : A.key)), r = u(
          it,
          r,
          C
        ), R === null ? z = it : R.sibling = it, R = it);
      return t && k.forEach(function(P) {
        return e(m, P);
      }), K && Hl(m, C), z;
    }
    function T(m, r, p, y) {
      if (p == null) throw Error(N(151));
      for (var z = null, R = null, k = r, C = r = 0, it = null, A = p.next(); k !== null && !A.done; C++, A = p.next()) {
        k.index > C ? (it = k, k = null) : it = k.sibling;
        var P = d(m, k, A.value, y);
        if (P === null) {
          k === null && (k = it);
          break;
        }
        t && k && P.alternate === null && e(m, k), r = u(P, r, C), R === null ? z = P : R.sibling = P, R = P, k = it;
      }
      if (A.done)
        return l(m, k), K && Hl(m, C), z;
      if (k === null) {
        for (; !A.done; C++, A = p.next())
          A = v(m, A.value, y), A !== null && (r = u(A, r, C), R === null ? z = A : R.sibling = A, R = A);
        return K && Hl(m, C), z;
      }
      for (k = a(k); !A.done; C++, A = p.next())
        A = h(k, m, C, A.value, y), A !== null && (t && (it = A.alternate, it !== null && k.delete(
          it.key === null ? C : it.key
        )), r = u(A, r, C), R === null ? z = A : R.sibling = A, R = A);
      return t && k.forEach(function(ie) {
        return e(m, ie);
      }), K && Hl(m, C), z;
    }
    function B(m, r, p, y) {
      if (typeof p == "object" && p !== null && p.type === Zn && p.key === null && p.props.ref === void 0 && (p = p.props.children), typeof p == "object" && p !== null) {
        switch (p.$$typeof) {
          case bc:
            t: {
              for (var z = p.key; r !== null; ) {
                if (r.key === z) {
                  if (z = p.type, z === Zn) {
                    if (r.tag === 7) {
                      l(
                        m,
                        r.sibling
                      ), y = n(
                        r,
                        p.props.children
                      ), ca(y, p), y.return = m, m = y;
                      break t;
                    }
                  } else if (r.elementType === z || typeof z == "object" && z !== null && z.$$typeof === fa && Pa(z) === r.type) {
                    l(
                      m,
                      r.sibling
                    ), y = n(r, p.props), ca(y, p), y.return = m, m = y;
                    break t;
                  }
                  l(m, r);
                  break;
                } else e(m, r);
                r = r.sibling;
              }
              p.type === Zn ? (y = nn(
                p.props.children,
                m.mode,
                y,
                p.key
              ), ca(y, p), y.return = m, m = y) : (y = Qc(
                p.type,
                p.key,
                p.props,
                null,
                m.mode,
                y
              ), ca(y, p), y.return = m, m = y);
            }
            return i(m);
          case ui:
            t: {
              for (z = p.key; r !== null; ) {
                if (r.key === z)
                  if (r.tag === 4 && r.stateNode.containerInfo === p.containerInfo && r.stateNode.implementation === p.implementation) {
                    l(
                      m,
                      r.sibling
                    ), y = n(r, p.children || []), y.return = m, m = y;
                    break t;
                  } else {
                    l(m, r);
                    break;
                  }
                else e(m, r);
                r = r.sibling;
              }
              y = Is(p, m.mode, y), y.return = m, m = y;
            }
            return i(m);
          case fa:
            return p = Pa(p), B(
              m,
              r,
              p,
              y
            );
        }
        if (ii(p))
          return b(
            m,
            r,
            p,
            y
          );
        if (Pu(p)) {
          if (z = Pu(p), typeof z != "function") throw Error(N(150));
          return p = z.call(p), T(
            m,
            r,
            p,
            y
          );
        }
        if (typeof p.then == "function")
          return B(
            m,
            r,
            Cc(p),
            y
          );
        if (p.$$typeof === pl)
          return B(
            m,
            r,
            _c(m, p),
            y
          );
        Ac(m, p);
      }
      return typeof p == "string" && p !== "" || typeof p == "number" || typeof p == "bigint" ? (p = "" + p, r !== null && r.tag === 6 ? (l(m, r.sibling), y = n(r, p), y.return = m, m = y) : (l(m, r), y = Fs(p, m.mode, y), y.return = m, m = y), i(m)) : l(m, r);
    }
    return function(m, r, p, y) {
      try {
        Ai = 0;
        var z = B(
          m,
          r,
          p,
          y
        );
        return cu = null, z;
      } catch (k) {
        if (k === Cu || k === Xo) throw k;
        var R = ge(29, k, null, m.mode);
        return R.lanes = y, R.return = m, R;
      }
    };
  }
  var mn = jv(!0), Gv = jv(!1), ra = !1;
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
  function Na(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function wa(t, e, l) {
    var a = t.updateQueue;
    if (a === null) return null;
    if (a = a.shared, (at & 2) !== 0) {
      var n = a.pending;
      return n === null ? e.next = e : (e.next = n.next, n.next = e), a.pending = e, e = ro(t), Bv(t, null, l), e;
    }
    return jo(t, a, e, l), ro(t);
  }
  function hi(t, e, l) {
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
  function pi() {
    if (jf) {
      var t = iu;
      if (t !== null) throw t;
    }
  }
  function vi(t, e, l, a) {
    jf = !1;
    var n = t.updateQueue;
    ra = !1;
    var u = n.firstBaseUpdate, i = n.lastBaseUpdate, c = n.shared.pending;
    if (c !== null) {
      n.shared.pending = null;
      var o = c, s = o.next;
      o.next = null, i === null ? u = s : i.next = s, i = o;
      var f = t.alternate;
      f !== null && (f = f.updateQueue, c = f.lastBaseUpdate, c !== i && (c === null ? f.firstBaseUpdate = s : c.next = s, f.lastBaseUpdate = o));
    }
    if (u !== null) {
      var v = n.baseState;
      i = 0, f = s = o = null, c = u;
      do {
        var d = c.lane & -536870913, h = d !== c.lane;
        if (h ? (I & d) === d : (a & d) === d) {
          d !== 0 && d === dn && (jf = !0), f !== null && (f = f.next = {
            lane: 0,
            tag: c.tag,
            payload: c.payload,
            callback: null,
            next: null
          });
          t: {
            var b = t, T = c;
            d = e;
            var B = l;
            switch (T.tag) {
              case 1:
                if (b = T.payload, typeof b == "function") {
                  v = b.call(B, v, d);
                  break t;
                }
                v = b;
                break t;
              case 3:
                b.flags = b.flags & -65537 | 128;
              case 0:
                if (b = T.payload, d = typeof b == "function" ? b.call(B, v, d) : b, d == null) break t;
                v = dt({}, v, d);
                break t;
              case 2:
                ra = !0;
            }
          }
          d = c.callback, d !== null && (t.flags |= 64, h && (t.flags |= 8192), h = n.callbacks, h === null ? n.callbacks = [d] : h.push(d));
        } else
          h = {
            lane: d,
            tag: c.tag,
            payload: c.payload,
            callback: c.callback,
            next: null
          }, f === null ? (s = f = h, o = v) : f = f.next = h, i |= d;
        if (c = c.next, c === null) {
          if (c = n.shared.pending, c === null)
            break;
          h = c, c = h.next, h.next = null, n.lastBaseUpdate = h, n.shared.pending = null;
        }
      } while (!0);
      f === null && (o = v), n.baseState = o, n.firstBaseUpdate = s, n.lastBaseUpdate = f, u === null && (n.shared.lanes = 0), Ba |= i, t.lanes = i, t.memoizedState = v;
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
  var Ma = wl(null), go = wl(0);
  function jh(t, e) {
    t = Vl, St(go, t), St(Ma, e), Vl = t | e.baseLanes;
  }
  function Gf() {
    St(go, Vl), St(Ma, Ma.current);
  }
  function Kr() {
    Vl = go.current, Wt(Ma), Wt(go);
  }
  var Pt = wl(null), ae = null;
  function Ta(t) {
    var e = t.alternate;
    St(Ft, Ft.current & 1), St(Pt, t), ae === null && (e === null || Ma.current !== null || e.memoizedState !== null) && (ae = t);
  }
  function Xf(t) {
    St(Ft, Ft.current), St(Pt, t), ae === null && (ae = t);
  }
  function Vv(t) {
    t.tag === 22 ? (St(Ft, Ft.current), St(Pt, t), ae === null && (ae = t)) : Ea();
  }
  function Ea() {
    St(Ft, Ft.current), St(Pt, Pt.current);
  }
  function Te(t) {
    Wt(Pt), ae === t && (ae = null), Wt(Ft);
  }
  var Ft = wl(0);
  function Di(t, e) {
    St(Pt, Pt.current), St(Ft, e);
  }
  function $r(t) {
    Wt(Ft), Wt(Pt), ae === t && (ae = null);
  }
  function yo(t) {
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
  var Gl = 0, V = null, ft = null, Rt = null, bo = !1, ou = !1, hn = !1, So = 0, Mi = 0, su = null, vS = 0;
  function At() {
    throw Error(N(321));
  }
  function Jr(t, e) {
    if (e === null) return !1;
    for (var l = 0; l < e.length && l < t.length; l++)
      if (!De(t[l], e[l])) return !1;
    return !0;
  }
  function Wr(t, e, l, a, n, u) {
    return Gl = u, V = e, e.memoizedState = null, e.updateQueue = null, e.lanes = 0, j.H = t === null || t.memoizedState === null ? wg : Tg, hn = !1, u = l(a, n), hn = !1, ou && (u = Kv(
      e,
      l,
      a,
      n
    )), Zv(t), u;
  }
  function Zv(t) {
    j.H = No;
    var e = ft !== null && ft.next !== null;
    if (Gl = 0, Rt = ft = V = null, bo = !1, Mi = 0, su = null, e) throw Error(N(300));
    t === null || Ht || (t = t.dependencies, t !== null && po(t) && (Ht = !0));
  }
  function Kv(t, e, l, a) {
    V = t;
    var n = 0;
    do {
      if (ou && (su = null), Mi = 0, ou = !1, 25 <= n) throw Error(N(301));
      if (n += 1, Rt = ft = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      j.H = ES, u = e(l, a);
    } while (ou);
    return u;
  }
  function gS() {
    var t = j.H, e = t.useState()[0];
    return e = typeof e.then == "function" ? Zi(e) : e, t = t.useState()[0], (ft !== null ? ft.memoizedState : null) !== t && (V.flags |= 1024), e;
  }
  function Fr() {
    var t = So !== 0;
    return So = 0, t;
  }
  function Ir(t, e, l) {
    e.updateQueue = t.updateQueue, e.flags &= -2053, t.lanes &= ~l;
  }
  function Pr(t) {
    if (bo) {
      for (t = t.memoizedState; t !== null; ) {
        var e = t.queue;
        e !== null && (e.pending = null), t = t.next;
      }
      bo = !1;
    }
    Gl = 0, Rt = ft = V = null, ou = !1, Mi = So = 0, su = null;
  }
  function re() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Rt === null ? V.memoizedState = Rt = t : Rt = Rt.next = t, Rt;
  }
  function kt() {
    if (ft === null) {
      var t = V.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = ft.next;
    var e = Rt === null ? V.memoizedState : Rt.next;
    if (e !== null)
      Rt = e, ft = t;
    else {
      if (t === null)
        throw V.alternate === null ? Error(N(467)) : Error(N(310));
      ft = t, t = {
        memoizedState: ft.memoizedState,
        baseState: ft.baseState,
        baseQueue: ft.baseQueue,
        queue: ft.queue,
        next: null
      }, Rt === null ? V.memoizedState = Rt = t : Rt = Rt.next = t;
    }
    return Rt;
  }
  function Qo() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function Zi(t) {
    var e = Mi;
    return Mi += 1, su === null && (su = []), t = Yv(su, t, e), e = V, (Rt === null ? e.memoizedState : Rt.next) === null && (e = e.alternate, j.H = e === null || e.memoizedState === null ? wg : Tg), t;
  }
  function Vo(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return Zi(t);
      if (t.$$typeof === I1) return;
      if (t.$$typeof === pl) return Jt(t);
    }
    throw Error(N(438, String(t)));
  }
  function td(t) {
    var e = null, l = V.updateQueue;
    if (l !== null && (e = l.memoCache), e == null) {
      var a = V.alternate;
      a !== null && (a = a.updateQueue, a !== null && (a = a.memoCache, a != null && (e = {
        data: a.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (e == null && (e = { data: [], index: 0 }), l === null && (l = Qo(), V.updateQueue = l), l.memoCache = e, l = e.data[e.index], l === void 0)
      for (l = e.data[e.index] = Array(t), a = 0; a < t; a++)
        l[a] = F1;
    return e.index++, l;
  }
  function Xl(t, e) {
    return typeof e == "function" ? e(t) : e;
  }
  function Kc(t) {
    var e = kt();
    return ed(e, ft, t);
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
      var c = i = null, o = null, s = e, f = !1;
      do {
        var v = s.lane & -536870913;
        if (v !== s.lane ? (I & v) === v : (Gl & v) === v) {
          var d = s.revertLane;
          if (d === 0)
            o !== null && (o = o.next = {
              lane: 0,
              revertLane: 0,
              gesture: null,
              action: s.action,
              hasEagerState: s.hasEagerState,
              eagerState: s.eagerState,
              next: null
            }), v === dn && (f = !0);
          else if ((Gl & d) === d) {
            s = s.next, d === dn && (f = !0);
            continue;
          } else
            v = {
              lane: 0,
              revertLane: s.revertLane,
              gesture: null,
              action: s.action,
              hasEagerState: s.hasEagerState,
              eagerState: s.eagerState,
              next: null
            }, o === null ? (c = o = v, i = u) : o = o.next = v, V.lanes |= d, Ba |= d;
          v = s.action, hn && l(u, v), u = s.hasEagerState ? s.eagerState : l(u, v);
        } else
          d = {
            lane: v,
            revertLane: s.revertLane,
            gesture: s.gesture,
            action: s.action,
            hasEagerState: s.hasEagerState,
            eagerState: s.eagerState,
            next: null
          }, o === null ? (c = o = d, i = u) : o = o.next = d, V.lanes |= v, Ba |= v;
        s = s.next;
      } while (s !== null && s !== e);
      if (o === null ? i = u : o.next = c, !De(u, t.memoizedState) && (Ht = !0, f && (l = iu, l !== null)))
        throw l;
      t.memoizedState = u, t.baseState = i, t.baseQueue = o, a.lastRenderedState = u;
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
      De(u, e.memoizedState) || (Ht = !0), e.memoizedState = u, e.baseQueue === null && (e.baseState = u), l.lastRenderedState = u;
    }
    return [u, a];
  }
  function $v(t, e, l) {
    var a = V, n = kt(), u = K;
    if (u) {
      if (l === void 0) throw Error(N(407));
      l = l();
    } else l = e();
    var i = !De(
      (ft || n).memoizedState,
      l
    );
    if (i && (n.memoizedState = l, Ht = !0), n = n.queue, ld(Fv.bind(null, a, n, t), [
      t
    ]), t = n.getSnapshot !== e || i || Rt !== null && (Rt.memoizedState.tag & 1) !== 0, vu(
      t ? 9 : 8,
      { destroy: void 0 },
      Wv.bind(null, a, n, l, e),
      null
    ), t) {
      if (a.flags |= 2048, rt === null) throw Error(N(349));
      u || (Gl & 127) !== 0 || Jv(a, e, l);
    }
    return l;
  }
  function Jv(t, e, l) {
    t.flags |= 16384, t = { getSnapshot: e, value: l }, e = V.updateQueue, e === null ? (e = Qo(), V.updateQueue = e, e.stores = [t]) : (l = e.stores, l === null ? e.stores = [t] : l.push(t));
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
      return !De(t, l);
    } catch {
      return !0;
    }
  }
  function Pv(t) {
    var e = Sn(t, 2);
    e !== null && ye(e, t, 2);
  }
  function Qf(t) {
    var e = re();
    if (typeof t == "function") {
      var l = t;
      if (t = l(), hn) {
        ma(!0);
        try {
          l();
        } finally {
          ma(!1);
        }
      }
    }
    return e.memoizedState = e.baseState = t, e.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: Xl,
      lastRenderedState: t
    }, e;
  }
  function tg(t, e, l, a) {
    return t.baseState = l, ed(
      t,
      ft,
      typeof a == "function" ? a : Xl
    );
  }
  function yS(t, e, l, a, n) {
    if (Ko(t)) throw Error(N(485));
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
      j.T !== null ? l(!0) : u.isTransition = !1, a(u), l = e.pending, l === null ? (u.next = e.pending = u, eg(e, u)) : (u.next = l.next, e.pending = l.next = u);
    }
  }
  function eg(t, e) {
    var l = e.action, a = e.payload, n = t.state;
    if (e.isTransition) {
      var u = j.T, i = {};
      i.types = u !== null ? u.types : null, j.T = i;
      try {
        var c = l(n, a), o = j.S;
        o !== null && o(i, c), Gh(t, e, c);
      } catch (s) {
        Vf(t, e, s);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), j.T = u;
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
    if (K) {
      var l = rt.formState;
      if (l !== null) {
        t: {
          var a = V;
          if (K) {
            if (bt) {
              e: {
                for (var n = bt, u = je; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break e;
                  }
                  if (n = Ge(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break e;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                bt = Ge(
                  n.nextSibling
                ), a = n.data === "F!";
                break t;
              }
            }
            Da(a);
          }
          a = !1;
        }
        a && (e = l[0]);
      }
    }
    return l = re(), l.memoizedState = l.baseState = e, a = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: ag,
      lastRenderedState: e
    }, l.queue = a, l = bg.bind(
      null,
      V,
      a
    ), a.dispatch = l, a = Qf(!1), u = id.bind(
      null,
      V,
      !1,
      a.queue
    ), a = re(), n = {
      state: e,
      dispatch: null,
      action: t,
      pending: null
    }, a.queue = n, l = yS.bind(
      null,
      V,
      n,
      u,
      l
    ), n.dispatch = l, a.memoizedState = t, [e, l, !1];
  }
  function Vh(t) {
    var e = kt();
    return ng(e, ft, t);
  }
  function ng(t, e, l) {
    if (e = ed(
      t,
      e,
      ag
    )[0], t = Kc(Xl)[0], typeof e == "object" && e !== null && typeof e.then == "function")
      try {
        var a = Zi(e);
      } catch (i) {
        throw i === Cu ? Xo : i;
      }
    else a = e;
    e = kt();
    var n = e.queue, u = n.dispatch;
    return l !== e.memoizedState && (V.flags |= 2048, vu(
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
    var e = kt(), l = ft;
    if (l !== null)
      return ng(e, l, t);
    kt(), e = e.memoizedState, l = kt();
    var a = l.queue.dispatch;
    return l.memoizedState = t, [e, a, !1];
  }
  function vu(t, e, l, a) {
    return t = { tag: t, create: l, deps: a, inst: e, next: null }, e = V.updateQueue, e === null && (e = Qo(), V.updateQueue = e), l = e.lastEffect, l === null ? e.lastEffect = t.next = t : (a = l.next, l.next = t, t.next = a, e.lastEffect = t), t;
  }
  function ug() {
    return kt().memoizedState;
  }
  function $c(t, e, l, a) {
    var n = re();
    V.flags |= t, n.memoizedState = vu(
      1 | e,
      { destroy: void 0 },
      l,
      a === void 0 ? null : a
    );
  }
  function Zo(t, e, l, a) {
    var n = kt();
    a = a === void 0 ? null : a;
    var u = n.memoizedState.inst;
    ft !== null && a !== null && Jr(a, ft.memoizedState.deps) ? n.memoizedState = vu(e, u, l, a) : (V.flags |= t, n.memoizedState = vu(
      1 | e,
      u,
      l,
      a
    ));
  }
  function Kh(t, e) {
    $c(8390656, 8, t, e);
  }
  function ld(t, e) {
    Zo(2048, 8, t, e);
  }
  function SS(t) {
    V.flags |= 4;
    var e = V.updateQueue;
    if (e === null)
      e = Qo(), V.updateQueue = e, e.events = [t];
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
  function cg(t, e) {
    return Zo(4, 2, t, e);
  }
  function og(t, e) {
    return Zo(4, 4, t, e);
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
    l = l != null ? l.concat([t]) : null, Zo(4, 4, sg.bind(null, e, t), l);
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
    if (a = t(), hn) {
      ma(!0);
      try {
        t();
      } finally {
        ma(!1);
      }
    }
    return l.memoizedState = [a, e], a;
  }
  function nd(t, e, l) {
    return l === void 0 || (Gl & 1073741824) !== 0 && (I & 261930) === 0 ? t.memoizedState = e : (t.memoizedState = l, t = n0(), V.lanes |= t, Ba |= t, l);
  }
  function mg(t, e, l, a) {
    return De(l, e) ? l : Ma.current !== null ? (t = nd(t, l, a), De(t, e) || (Ht = !0), t) : (Gl & 106) === 0 || (Gl & 1073741824) !== 0 && (I & 261930) === 0 ? (Ht = !0, t.memoizedState = l) : (t = n0(), V.lanes |= t, Ba |= t, e);
  }
  function hg(t, e, l, a, n) {
    var u = nt.p;
    nt.p = u !== 0 && 8 > u ? u : 8;
    var i = j.T, c = {};
    c.types = i !== null ? i.types : null, j.T = c, id(t, !1, e, l);
    try {
      var o = n(), s = j.S;
      if (s !== null && s(c, o), o !== null && typeof o == "object" && typeof o.then == "function") {
        var f = pS(
          o,
          a
        );
        gi(
          t,
          e,
          f,
          Ae(t)
        );
      } else
        gi(
          t,
          e,
          a,
          Ae(t)
        );
    } catch (v) {
      gi(
        t,
        e,
        { then: function() {
        }, status: "rejected", reason: v },
        Ae()
      );
    } finally {
      nt.p = u, i !== null && c.types !== null && (i.types = c.types), j.T = i;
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
      an,
      l === null ? NS : function() {
        return vg(t), l(a);
      }
    );
  }
  function pg(t) {
    var e = t.memoizedState;
    if (e !== null) return e;
    e = {
      memoizedState: an,
      baseState: an,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: Xl,
        lastRenderedState: an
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
        lastRenderedReducer: Xl,
        lastRenderedState: l
      },
      next: null
    }, t.memoizedState = e, t = t.alternate, t !== null && (t.memoizedState = e), e;
  }
  function vg(t) {
    var e = pg(t);
    e.next === null && (e = t.alternate.memoizedState), gi(
      t,
      e.next.queue,
      {},
      Ae()
    );
  }
  function ud() {
    return Jt(Tu);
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
          var l = Ae();
          t = Na(l);
          var a = wa(e, t, l);
          a !== null && (ye(a, e, l), hi(a, e, l)), e = { cache: Xr() }, t.payload = e;
          return;
      }
      e = e.return;
    }
  }
  function TS(t, e, l) {
    var a = Ae();
    l = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, Ko(t) ? Sg(e, l) : (l = Yr(t, e, l, a), l !== null && (ye(l, t, a), Ng(l, e, a)));
  }
  function bg(t, e, l) {
    var a = Ae();
    gi(t, e, l, a);
  }
  function gi(t, e, l, a) {
    var n = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (Ko(t)) Sg(e, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = e.lastRenderedReducer, u !== null))
        try {
          var i = e.lastRenderedState, c = u(i, l);
          if (n.hasEagerState = !0, n.eagerState = c, De(c, i))
            return jo(t, e, n, 0), rt === null && Yo(), !1;
        } catch {
        }
      if (l = Yr(t, e, n, a), l !== null)
        return ye(l, t, a), Ng(l, e, a), !0;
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
    }, Ko(t)) {
      if (e) throw Error(N(479));
    } else
      e = Yr(
        t,
        l,
        a,
        2
      ), e !== null && ye(e, t, 2);
  }
  function Ko(t) {
    var e = t.alternate;
    return t === V || e !== null && e === V;
  }
  function Sg(t, e) {
    ou = bo = !0;
    var l = t.pending;
    l === null ? e.next = e : (e.next = l.next, l.next = e), t.pending = e;
  }
  function Ng(t, e, l) {
    if ((l & 4194048) !== 0) {
      var a = e.lanes;
      a &= t.pendingLanes, l |= a, e.lanes = l, uv(t, l);
    }
  }
  var No = {
    readContext: Jt,
    use: Vo,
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
    use: Vo,
    useCallback: function(t, e) {
      return re().memoizedState = [
        t,
        e === void 0 ? null : e
      ], t;
    },
    useContext: Jt,
    useEffect: Kh,
    useImperativeHandle: function(t, e, l) {
      l = l != null ? l.concat([t]) : null, $c(
        4194308,
        4,
        sg.bind(null, e, t),
        l
      );
    },
    useLayoutEffect: function(t, e) {
      return $c(4194308, 4, t, e);
    },
    useInsertionEffect: function(t, e) {
      $c(4, 2, t, e);
    },
    useMemo: function(t, e) {
      var l = re();
      e = e === void 0 ? null : e;
      var a = t();
      if (hn) {
        ma(!0);
        try {
          t();
        } finally {
          ma(!1);
        }
      }
      return l.memoizedState = [a, e], a;
    },
    useReducer: function(t, e, l) {
      var a = re();
      if (l !== void 0) {
        var n = l(e);
        if (hn) {
          ma(!0);
          try {
            l(e);
          } finally {
            ma(!1);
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
        V,
        t
      ), [a.memoizedState, t];
    },
    useRef: function(t) {
      var e = re();
      return t = { current: t }, e.memoizedState = t;
    },
    useState: function(t) {
      t = Qf(t);
      var e = t.queue, l = bg.bind(null, V, e);
      return e.dispatch = l, [t.memoizedState, l];
    },
    useDebugValue: ad,
    useDeferredValue: function(t, e) {
      var l = re();
      return nd(l, t, e);
    },
    useTransition: function() {
      var t = Qf(!1);
      return t = hg.bind(
        null,
        V,
        t.queue,
        !0,
        !1
      ), re().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, e, l) {
      var a = V, n = re();
      if (K) {
        if (l === void 0)
          throw Error(N(407));
        l = l();
      } else {
        if (l = e(), rt === null)
          throw Error(N(349));
        (I & 127) !== 0 || Jv(a, e, l);
      }
      n.memoizedState = l;
      var u = { value: l, getSnapshot: e };
      return n.queue = u, Kh(Fv.bind(null, a, u, t), [
        t
      ]), a.flags |= 2048, vu(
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
      var t = re(), e = rt.identifierPrefix;
      if (K) {
        var l = yl, a = gl;
        l = (a & ~(1 << 32 - Ce(a) - 1)).toString(32) + l, e = "_" + e + "R_" + l, l = So++, 0 < l && (e += "H" + l.toString(32)), e += "_";
      } else
        l = vS++, e = "_" + e + "r_" + l.toString(32) + "_";
      return t.memoizedState = e;
    },
    useHostTransitionStatus: ud,
    useFormState: Qh,
    useActionState: Qh,
    useOptimistic: function(t) {
      var e = re();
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
        V,
        !0,
        l
      ), l.dispatch = e, [t, e];
    },
    useMemoCache: td,
    useCacheRefresh: function() {
      return re().memoizedState = wS.bind(
        null,
        V
      );
    },
    useEffectEvent: function(t) {
      var e = re(), l = { impl: t };
      return e.memoizedState = l, function() {
        if ((at & 2) !== 0)
          throw Error(N(440));
        return l.impl.apply(void 0, arguments);
      };
    }
  }, Tg = {
    readContext: Jt,
    use: Vo,
    useCallback: rg,
    useContext: Jt,
    useEffect: ld,
    useImperativeHandle: fg,
    useInsertionEffect: cg,
    useLayoutEffect: og,
    useMemo: dg,
    useReducer: Kc,
    useRef: ug,
    useState: function() {
      return Kc(Xl);
    },
    useDebugValue: ad,
    useDeferredValue: function(t, e) {
      var l = kt();
      return mg(
        l,
        ft.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = Kc(Xl)[0], e = kt().memoizedState;
      return [
        typeof t == "boolean" ? t : Zi(t),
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
      return tg(l, ft, t, e);
    },
    useMemoCache: td,
    useCacheRefresh: yg,
    useEffectEvent: ig
  }, ES = {
    readContext: Jt,
    use: Vo,
    useCallback: rg,
    useContext: Jt,
    useEffect: ld,
    useImperativeHandle: fg,
    useInsertionEffect: cg,
    useLayoutEffect: og,
    useMemo: dg,
    useReducer: ef,
    useRef: ug,
    useState: function() {
      return ef(Xl);
    },
    useDebugValue: ad,
    useDeferredValue: function(t, e) {
      var l = kt();
      return ft === null ? nd(l, t, e) : mg(
        l,
        ft.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = ef(Xl)[0], e = kt().memoizedState;
      return [
        typeof t == "boolean" ? t : Zi(t),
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
      return ft !== null ? tg(l, ft, t, e) : (l.baseState = t, [t, l.queue.dispatch]);
    },
    useMemoCache: td,
    useCacheRefresh: yg,
    useEffectEvent: ig
  };
  function lf(t, e, l, a) {
    e = t.memoizedState, l = l(a, e), l = l == null ? e : dt({}, e, l), t.memoizedState = l, t.lanes === 0 && (t.updateQueue.baseState = l);
  }
  var Kf = {
    enqueueSetState: function(t, e, l) {
      t = t._reactInternals;
      var a = Ae(), n = Na(a);
      n.payload = e, l != null && (n.callback = l), e = wa(t, n, a), e !== null && (ye(e, t, a), hi(e, t, a));
    },
    enqueueReplaceState: function(t, e, l) {
      t = t._reactInternals;
      var a = Ae(), n = Na(a);
      n.tag = 1, n.payload = e, l != null && (n.callback = l), e = wa(t, n, a), e !== null && (ye(e, t, a), hi(e, t, a));
    },
    enqueueForceUpdate: function(t, e) {
      t = t._reactInternals;
      var l = Ae(), a = Na(l);
      a.tag = 2, e != null && (a.callback = e), e = wa(t, a, l), e !== null && (ye(e, t, l), hi(e, t, l));
    }
  };
  function $h(t, e, l, a, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(a, u, i) : e.prototype && e.prototype.isPureReactComponent ? !Oi(l, a) || !Oi(n, u) : !0;
  }
  function Jh(t, e, l, a) {
    t = e.state, typeof e.componentWillReceiveProps == "function" && e.componentWillReceiveProps(l, a), typeof e.UNSAFE_componentWillReceiveProps == "function" && e.UNSAFE_componentWillReceiveProps(l, a), e.state !== t && Kf.enqueueReplaceState(e, e.state, null);
  }
  function pn(t, e) {
    var l = e;
    if ("ref" in e) {
      l = {};
      for (var a in e)
        a !== "ref" && (l[a] = e[a]);
    }
    if (t = t.defaultProps) {
      l === e && (l = dt({}, l));
      for (var n in t)
        l[n] === void 0 && (l[n] = t[n]);
    }
    return l;
  }
  function Eg(t) {
    fo(t);
  }
  function zg(t) {
    console.error(t);
  }
  function Og(t) {
    fo(t);
  }
  function wo(t, e) {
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
    return l = Na(l), l.tag = 3, l.payload = { element: null }, l.callback = function() {
      wo(t, e);
    }, l;
  }
  function _g(t) {
    return t = Na(t), t.tag = 3, t;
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
      Wh(e, l, a), typeof n != "function" && (za === null ? za = /* @__PURE__ */ new Set([this]) : za.add(this));
      var c = a.stack;
      this.componentDidCatch(a.value, {
        componentStack: c !== null ? c : ""
      });
    });
  }
  function zS(t, e, l, a, n) {
    if (l.flags |= 32768, a !== null && typeof a == "object" && typeof a.then == "function") {
      if (e = l.alternate, e !== null && fn(
        e,
        l,
        n,
        !0
      ), l = Pt.current, l !== null) {
        switch (l.tag) {
          case 31:
          case 13:
          case 19:
            return ae === null ? Do() : l.alternate === null && Dt === 0 && (Dt = 3), l.flags &= -257, l.flags |= 65536, l.lanes = n, a === vo ? l.flags |= 16384 : (e = l.updateQueue, e === null ? l.updateQueue = /* @__PURE__ */ new Set([a]) : e.add(a), ff(t, a, n)), !1;
          case 22:
            return l.flags |= 65536, a === vo ? l.flags |= 16384 : (e = l.updateQueue, e === null ? (e = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([a])
            }, l.updateQueue = e) : (l = e.retryQueue, l === null ? e.retryQueue = /* @__PURE__ */ new Set([a]) : l.add(a)), ff(t, a, n)), !1;
        }
        throw Error(N(435, l.tag));
      }
      return ff(t, a, n), Do(), !1;
    }
    if (K)
      return e = Pt.current, e !== null ? ((e.flags & 65536) === 0 && (e.flags |= 256), e.flags |= 65536, e.lanes = n, a !== Hf && (t = Error(N(422), { cause: a }), Ci(Ye(t, l)))) : (a !== Hf && (e = Error(N(423), {
        cause: a
      }), Ci(
        Ye(e, l)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, a = Ye(a, l), n = $f(
        t.stateNode,
        a,
        n
      ), tf(t, n), Dt !== 4 && (Dt = 2)), !1;
    var u = Error(N(520), { cause: a });
    if (u = Ye(u, l), Ni === null ? Ni = [u] : Ni.push(u), Dt !== 4 && (Dt = 2), e === null) return !0;
    a = Ye(a, l), l = e;
    do {
      switch (l.tag) {
        case 3:
          return l.flags |= 65536, t = n & -n, l.lanes |= t, t = $f(l.stateNode, a, t), tf(l, t), !1;
        case 1:
          if (e = l.type, u = l.stateNode, (l.flags & 128) === 0 && (typeof e.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (za === null || !za.has(u))))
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
  var cd = Error(N(461)), Ht = !1;
  function xt(t, e, l, a) {
    e.child = t === null ? Gv(e, null, l, a) : mn(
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
      for (var c in a)
        c !== "ref" && (i[c] = a[c]);
    } else i = a;
    return rn(e), a = Wr(
      t,
      e,
      l,
      i,
      u,
      n
    ), c = Fr(), t !== null && !Ht ? (Ir(t, e, n), Ql(t, e, n)) : (K && c && Go(e), e.flags |= 1, xt(t, e, a, n), e.child);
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
      )) : (t = Qc(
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
      if (l = l.compare, l = l !== null ? l : Oi, l(i, a) && t.ref === e.ref)
        return Ql(t, e, n);
    }
    return e.flags |= 1, t = ql(u, a), t.ref = e.ref, t.return = e, e.child = t;
  }
  function Ag(t, e, l, a, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (Oi(u, a) && t.ref === e.ref)
        if (Ht = !1, e.pendingProps = a = u, sd(t, n))
          (t.flags & 131072) !== 0 && (Ht = !0);
        else
          return e.lanes = t.lanes, Ql(t, e, n);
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
        e.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && Zc(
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
      u !== null ? (Zc(e, u.cachePool), jh(e, u), Ea(), e.memoizedState = null) : (t !== null && Zc(e, null), Gf(), Ea());
    return xt(t, e, n, l), e.child;
  }
  function yi(t, e) {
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
    }, t !== null && Zc(e, null), Gf(), Vv(e), t !== null && fn(t, e, a, !0), e.childLanes = n, null;
  }
  function Jc(t, e) {
    return e = $o(
      { mode: e.mode, children: e.children },
      t.mode
    ), e.ref = t.ref, t.child = e, e.return = t, e;
  }
  function tp(t, e, l) {
    return mn(e, t.child, null, l), t = Jc(e, e.pendingProps), t.flags |= 2, Te(e), e.memoizedState = null, t;
  }
  function OS(t, e, l) {
    var a = e.pendingProps, n = (e.flags & 128) !== 0;
    if (e.flags &= -129, t === null) {
      if (K) {
        if (a.mode === "hidden")
          return t = Jc(e, a), e.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, yi(null, t);
        if (Xf(e), (t = bt) ? (t = D0(
          t,
          je
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Aa !== null ? { id: gl, overflow: yl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, l = Uv(t), l.return = e, e.child = l, Vt = e, bt = null)) : t = null, t === null) throw Da(e);
        return e.lanes = 536870912, null;
      }
      return Jc(e, a);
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
      else if (Ht || fn(t, e, l, !1), n = (l & t.childLanes) !== 0, Ht || n) {
        if (Ma.current === null) {
          if (a = rt, a !== null && (i = iv(a, l), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, Sn(t, i), ye(a, t, i), cd;
          Do();
        }
        e = tp(
          t,
          e,
          l
        );
      } else
        t = u.treeContext, bt = Ge(i.nextSibling), Vt = e, K = !0, Sa = null, je = !1, t !== null && xv(e, t), e = Jc(e, a), e.flags |= 134221824;
      return e;
    }
    return t = ql(t.child, {
      mode: a.mode,
      children: a.children
    }), t.ref = e.ref, e.child = t, t.return = e, t;
  }
  function Gn(t, e) {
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
    return rn(e), l = Wr(
      t,
      e,
      l,
      a,
      void 0,
      n
    ), a = Fr(), t !== null && !Ht ? (Ir(t, e, n), Ql(t, e, n)) : (K && a && Go(e), e.flags |= 1, xt(t, e, l, n), e.child);
  }
  function ep(t, e, l, a, n, u) {
    return rn(e), e.updateQueue = null, l = Kv(
      e,
      a,
      l,
      n
    ), Zv(t), a = Fr(), t !== null && !Ht ? (Ir(t, e, u), Ql(t, e, u)) : (K && a && Go(e), e.flags |= 1, xt(t, e, l, u), e.child);
  }
  function lp(t, e, l, a, n) {
    if (rn(e), e.stateNode === null) {
      var u = Pn, i = l.contextType;
      typeof i == "object" && i !== null && (u = Jt(i)), u = new l(a, u), e.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = Kf, e.stateNode = u, u._reactInternals = e, u = e.stateNode, u.props = a, u.state = e.memoizedState, u.refs = {}, Zr(e), i = l.contextType, u.context = typeof i == "object" && i !== null ? Jt(i) : Pn, u.state = e.memoizedState, i = l.getDerivedStateFromProps, typeof i == "function" && (lf(
        e,
        l,
        i,
        a
      ), u.state = e.memoizedState), typeof l.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && Kf.enqueueReplaceState(u, u.state, null), vi(e, a, u, n), pi(), u.state = e.memoizedState), typeof u.componentDidMount == "function" && (e.flags |= 4194308), a = !0;
    } else if (t === null) {
      u = e.stateNode;
      var c = e.memoizedProps, o = pn(l, c);
      u.props = o;
      var s = u.context, f = l.contextType;
      i = Pn, typeof f == "object" && f !== null && (i = Jt(f));
      var v = l.getDerivedStateFromProps;
      f = typeof v == "function" || typeof u.getSnapshotBeforeUpdate == "function", c = e.pendingProps !== c, f || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (c || s !== i) && Jh(
        e,
        u,
        a,
        i
      ), ra = !1;
      var d = e.memoizedState;
      u.state = d, vi(e, a, u, n), pi(), s = e.memoizedState, c || d !== s || ra ? (typeof v == "function" && (lf(
        e,
        l,
        v,
        a
      ), s = e.memoizedState), (o = ra || $h(
        e,
        l,
        o,
        a,
        d,
        s,
        i
      )) ? (f || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (e.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), e.memoizedProps = a, e.memoizedState = s), u.props = a, u.state = s, u.context = i, a = o) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), a = !1);
    } else {
      u = e.stateNode, Yf(t, e), i = e.memoizedProps, f = pn(l, i), u.props = f, v = e.pendingProps, d = u.context, s = l.contextType, o = Pn, typeof s == "object" && s !== null && (o = Jt(s)), c = l.getDerivedStateFromProps, (s = typeof c == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== v || d !== o) && Jh(
        e,
        u,
        a,
        o
      ), ra = !1, d = e.memoizedState, u.state = d, vi(e, a, u, n), pi();
      var h = e.memoizedState;
      i !== v || d !== h || ra || t !== null && t.dependencies !== null && po(t.dependencies) ? (typeof c == "function" && (lf(
        e,
        l,
        c,
        a
      ), h = e.memoizedState), (f = ra || $h(
        e,
        l,
        f,
        a,
        d,
        h,
        o
      ) || t !== null && t.dependencies !== null && po(t.dependencies)) ? (s || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(a, h, o), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        a,
        h,
        o
      )), typeof u.componentDidUpdate == "function" && (e.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (e.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), e.memoizedProps = a, e.memoizedState = h), u.props = a, u.state = h, u.context = o, a = f) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), a = !1);
    }
    return u = a, Gn(t, e), a = (e.flags & 128) !== 0, u || a ? (u = e.stateNode, l = a && typeof l.getDerivedStateFromError != "function" ? null : u.render(), e.flags |= 1, t !== null && a ? (e.child = mn(
      e,
      t.child,
      null,
      n
    ), e.child = mn(
      e,
      null,
      l,
      n
    )) : xt(t, e, l, n), e.memoizedState = u.state, t = e.child) : t = Ql(
      t,
      e,
      n
    ), t;
  }
  function ap(t, e, l, a) {
    return sn(), e.flags |= 256, xt(t, e, l, a), e.child;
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
    return t = t !== null ? t.childLanes & ~l : 0, e && (t |= ze), t;
  }
  function Mg(t, e, l) {
    var a = e.pendingProps, n = !1, u = (e.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (Ft.current & 2) !== 0), i && (n = !0, e.flags &= -129), i = (e.flags & 32) !== 0, e.flags &= -33, t === null) {
      if (K) {
        if (n ? Ta(e) : Ea(), (t = bt) ? (t = D0(
          t,
          je
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Aa !== null ? { id: gl, overflow: yl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, l = Uv(t), l.return = e, e.child = l, Vt = e, bt = null)) : t = null, t === null) throw Da(e);
        return Nd(t) ? e.lanes = 32 : e.lanes = 536870912, null;
      }
      return u = a.children, a = a.fallback, n ? (Ea(), n = e.mode, u = $o(
        { mode: "hidden", children: u },
        n
      ), a = nn(
        a,
        n,
        l,
        null
      ), u.return = e, a.return = e, u.sibling = a, e.child = u, a = e.child, a.memoizedState = Ff(l), a.childLanes = If(
        t,
        i,
        l
      ), e.memoizedState = Wf, yi(null, a)) : (Ta(e), od(e, u));
    }
    var c = t.memoizedState;
    if (c !== null) {
      var o = c.dehydrated;
      if (o !== null)
        return _S(
          t,
          e,
          u,
          i,
          a,
          o,
          c,
          l
        );
    }
    return n ? (Ea(), n = a.fallback, u = e.mode, c = t.child, o = c.sibling, a = ql(c, {
      mode: "hidden",
      children: a.children
    }), a.subtreeFlags = c.subtreeFlags & 1206910976, o !== null ? n = ql(o, n) : (n = nn(
      n,
      u,
      l,
      null
    ), n.flags |= 2), n.return = e, a.return = e, a.sibling = n, e.child = a, yi(null, a), a = e.child, n = t.child.memoizedState, n === null ? n = Ff(l) : (u = n.cachePool, u !== null ? (c = Ut._currentValue, u = u.parent !== c ? { parent: c, pool: c } : u) : u = Lv(), n = {
      baseLanes: n.baseLanes | l,
      cachePool: u
    }), a.memoizedState = n, a.childLanes = If(
      t,
      i,
      l
    ), e.memoizedState = Wf, yi(t.child, a)) : (Ta(e), l = t.child, t = l.sibling, l = ql(l, {
      mode: "visible",
      children: a.children
    }), l.return = e, l.sibling = null, t !== null && (i = e.deletions, i === null ? (e.deletions = [t], e.flags |= 16) : i.push(t)), e.child = l, e.memoizedState = null, l);
  }
  function od(t, e) {
    return e = $o(
      { mode: "visible", children: e },
      t.mode
    ), e.return = t, t.child = e;
  }
  function $o(t, e) {
    return t = ge(22, t, null, e), t.lanes = 0, t;
  }
  function Dc(t, e, l) {
    return mn(e, t.child, null, l), t = od(
      e,
      e.pendingProps.children
    ), t.flags |= 2, e.memoizedState = null, t;
  }
  function _S(t, e, l, a, n, u, i, c) {
    if (l)
      return e.flags & 256 ? (Ta(e), e.flags &= -257, Dc(
        t,
        e,
        c
      )) : e.memoizedState !== null ? (Ea(), e.child = t.child, e.flags |= 128, null) : (Ea(), u = n.fallback, i = e.mode, n = $o(
        { mode: "visible", children: n.children },
        i
      ), u = nn(
        u,
        i,
        c,
        null
      ), u.flags |= 2, n.return = e, u.return = e, n.sibling = u, e.child = n, mn(e, t.child, null, c), n = e.child, n.memoizedState = Ff(c), n.childLanes = If(
        t,
        a,
        c
      ), e.memoizedState = Wf, yi(null, n));
    if (Ta(e), Nd(u)) {
      if (a = u.nextSibling && u.nextSibling.dataset, a) var o = a.dgst;
      return a = o, a !== "" && (n = Error(N(419)), n.stack = "", n.digest = a, Ci({ value: n, source: null, stack: null })), Dc(
        t,
        e,
        c
      );
    }
    if (Ht || fn(t, e, c, !1), a = (c & t.childLanes) !== 0, Ht || a) {
      if (Ma.current !== null)
        return Dc(
          t,
          e,
          c
        );
      if (a = rt, a !== null && (n = iv(
        a,
        c
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, Sn(t, n), ye(a, t, n), cd;
      return Tr(u) || Do(), Dc(
        t,
        e,
        c
      );
    }
    return Tr(u) ? (e.flags |= 192, e.child = t.child, null) : (t = i.treeContext, bt = Ge(u.nextSibling), Vt = e, K = !0, Sa = null, je = !1, t !== null && xv(e, t), e = od(
      e,
      n.children
    ), e.flags |= 134221824, e);
  }
  function np(t, e, l) {
    t.lanes |= e;
    var a = t.alternate;
    a !== null && (a.lanes |= e), Vc(t.return, e, l);
  }
  function up(t) {
    for (var e = null; t !== null; ) {
      var l = t.alternate;
      l !== null && yo(l) === null && (e = t), t = t.sibling;
    }
    return e;
  }
  function Mc(t, e, l, a, n, u) {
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
      return Di(e, i), null;
    var c = (i & 2) !== 0;
    if (c ? (i = i & 1 | 2, e.flags |= 128) : i &= 1, Di(e, i), n === "backwards" && t !== null ? (af(t), xt(t, e, a, l), af(t)) : xt(t, e, a, l), a = K ? _i : 0, !c && t !== null && (t.flags & 128) !== 0)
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
        l = up(e.child), l === null ? (n = e.child, e.child = null) : (n = l.sibling, l.sibling = null, af(e)), Mc(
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
          if (t = n.alternate, t !== null && yo(t) === null) {
            e.child = n;
            break;
          }
          t = n.sibling, n.sibling = l, l = n, n = t;
        }
        Mc(
          e,
          !0,
          l,
          null,
          u,
          a
        );
        break;
      case "together":
        Mc(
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
        l = up(e.child), l === null ? (n = e.child, e.child = null) : (n = l.sibling, l.sibling = null), Mc(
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
    return pa(e, e.type, a.value), xt(t, e, a.children, l), e.child;
  }
  function Ql(t, e, l) {
    if (t !== null && (e.dependencies = t.dependencies), Ba |= e.lanes, (l & e.childLanes) === 0)
      if (t !== null) {
        if (fn(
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
      for (t = e.child, l = ql(t, t.pendingProps), e.child = l, l.return = e; t.sibling !== null; )
        t = t.sibling, l = l.sibling = ql(t, t.pendingProps), l.return = e;
      l.sibling = null;
    }
    return e.child;
  }
  function sd(t, e) {
    return (t.lanes & e) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && po(t)));
  }
  function CS(t, e, l) {
    switch (e.tag) {
      case 3:
        io(e, e.stateNode.containerInfo), pa(e, Ut, t.memoizedState.cache), sn();
        break;
      case 27:
      case 5:
        Of(e);
        break;
      case 4:
        io(e, e.stateNode.containerInfo);
        break;
      case 10:
        pa(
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
            return Ta(e), e.flags |= 128, null;
          a = fn(
            t,
            e,
            l,
            !1
          );
          var n = e.child.childLanes;
          return a || (l & n) !== 0 ? Mg(t, e, l) : (Ta(e), t = Ql(
            t,
            e,
            l
          ), t !== null ? t.sibling : null);
        }
        Ta(e);
        break;
      case 19:
        if (e.flags & 128)
          return Pf(
            t,
            e,
            l
          );
        if (n = (t.flags & 128) !== 0, a = (l & e.childLanes) !== 0, a || (fn(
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
        if (n = e.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), Di(e, Ft.current), a) break;
        return null;
      case 22:
        return e.lanes = 0, Dg(
          t,
          e,
          l,
          e.pendingProps
        );
      case 24:
        pa(e, Ut, t.memoizedState.cache);
    }
    return Ql(t, e, l);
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
      Ht = !1, K && (e.flags & 1048576) !== 0 && Hv(e, _i, e.index);
    switch (e.lanes = 0, e.tag) {
      case 16:
        t: {
          var a = e.pendingProps;
          if (t = Pa(e.elementType), e.type = t, typeof t == "function")
            jr(t) ? (a = pn(t, a), e.tag = 1, e = lp(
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
              } else if (n === pl) {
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
        return a = e.type, n = pn(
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
          if (io(
            e,
            e.stateNode.containerInfo
          ), t === null) throw Error(N(387));
          a = e.pendingProps;
          var u = e.memoizedState;
          n = u.element, Yf(t, e), vi(e, a, null, l);
          var i = e.memoizedState;
          if (a = i.cache, pa(e, Ut, a), a !== u.cache && qf(
            e,
            [Ut],
            l,
            !0
          ), pi(), a = i.element, u.isDehydrated)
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
              n = Ye(
                Error(N(424)),
                e
              ), Ci(n), e = ap(
                t,
                e,
                a,
                l
              );
              break t;
            } else
              for (t = e.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, bt = Ge(t.firstChild), Vt = e, K = !0, Sa = null, je = !0, l = Gv(
                e,
                null,
                a,
                l
              ), e.child = l; l; )
                l.flags = l.flags & -3 | 134221824, l = l.sibling;
          else {
            if (sn(), a === n) {
              e = Ql(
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
        return Gn(t, e), t === null ? (l = Bp(
          e.type,
          null,
          e.pendingProps,
          null
        )) ? e.memoizedState = l : K || (e.stateNode = N0(
          e.type,
          e.pendingProps,
          ba.current,
          e
        )) : e.memoizedState = Bp(
          e.type,
          t.memoizedProps,
          e.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return Of(e), t === null && K && (a = e.stateNode = M0(
          e.type,
          e.pendingProps,
          ba.current
        ), Vt = e, je = !0, n = bt, Ua(e.type) ? (Er = n, bt = Ge(a.firstChild)) : bt = n), xt(
          t,
          e,
          e.pendingProps.children,
          l
        ), Gn(t, e), t === null && (e.flags |= 4194304), e.child;
      case 5:
        return t === null && K && ((n = a = bt) && (a = SN(
          a,
          e.type,
          e.pendingProps,
          je
        ), a !== null ? (e.stateNode = a, Vt = e, bt = Ge(a.firstChild), je = !1, n = !0) : n = !1), n || Da(e)), Of(e), n = e.type, u = e.pendingProps, i = t !== null ? t.memoizedProps : null, a = u.children, Sr(n, u) ? a = null : i !== null && Sr(n, i) && (e.flags |= 32), e.memoizedState !== null && (n = Wr(
          t,
          e,
          gS,
          null,
          null,
          l
        ), Tu._currentValue = n), Gn(t, e), xt(t, e, a, l), e.child;
      case 6:
        return t === null && K && ((t = l = bt) && (l = NN(
          l,
          e.pendingProps,
          je
        ), l !== null ? (e.stateNode = l, Vt = e, bt = null, t = !0) : t = !1), t || Da(e)), null;
      case 13:
        return Mg(t, e, l);
      case 4:
        return io(
          e,
          e.stateNode.containerInfo
        ), a = e.pendingProps, t === null ? e.child = mn(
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
        return a = e.pendingProps, Gn(t, e), xt(t, e, a, l), e.child;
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
        return n = e.type._context, a = e.pendingProps.children, rn(e), n = Jt(n), a = a(n), e.flags |= 1, xt(t, e, a, l), e.child;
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
        return rn(e), a = Jt(Ut), t === null ? (n = Qr(), n === null && (n = rt, u = Xr(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= l), n = u), e.memoizedState = { parent: a, cache: n }, Zr(e), pa(e, Ut, n)) : ((t.lanes & l) !== 0 && (Yf(t, e), vi(e, null, null, l), pi()), n = t.memoizedState, u = e.memoizedState, n.parent !== a ? (n = { parent: a, cache: a }, e.memoizedState = n, e.lanes === 0 && (e.memoizedState = e.updateQueue.baseState = n), pa(e, Ut, a)) : (a = u.cache, pa(e, Ut, a), a !== n.cache && qf(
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
        }), a = e.pendingProps, a.name != null && a.name !== "auto" ? e.flags |= t === null ? 18882560 : 18874368 : K && Go(e), t !== null && t.memoizedProps.name !== a.name ? e.flags |= 4194816 : Gn(t, e), xt(t, e, a.children, l), e.child;
      case 29:
        throw e.pendingProps;
    }
    throw Error(N(156, e.tag));
  }
  function Ul(t) {
    t.flags |= 4;
  }
  function nf(t, e, l, a, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = l === null ? Hp(e, a) : Hp(e, a) && (a.src !== l.src || a.srcSet !== l.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (c0()) t.flags |= 8192;
        else
          throw cn = vo, Vr;
    } else t.flags &= -16777217;
  }
  function cp(t, e) {
    if (e.type !== "stylesheet" || (e.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !U0(e))
      if (c0()) t.flags |= 8192;
      else
        throw cn = vo, Vr;
  }
  function kc(t, e) {
    e !== null && (t.flags |= 4), t.flags & 16384 && (e = t.tag !== 22 ? av() : 536870912, t.lanes |= e, gu |= e);
  }
  function ei(t, e) {
    if (!K)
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
  function yt(t) {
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
        return yt(e), null;
      case 1:
        return yt(e), null;
      case 3:
        return l = e.stateNode, a = null, t !== null && (a = t.memoizedState.cache), e.memoizedState.cache !== a && (e.flags |= 2048), Ll(Ut), mu(), l.pendingContext && (l.context = l.pendingContext, l.pendingContext = null), (t === null || t.child === null) && (Yn(e) ? Ul(e) : t === null || t.memoizedState.isDehydrated && (e.flags & 256) === 0 || (e.flags |= 1024, Ps())), yt(e), null;
      case 26:
        var n = e.type, u = e.memoizedState;
        return t === null ? (Ul(e), u !== null ? (yt(e), cp(e, u)) : (yt(e), nf(
          e,
          n,
          null,
          a,
          l
        ))) : u ? u !== t.memoizedState ? (Ul(e), yt(e), cp(e, u)) : (yt(e), e.flags &= -16777217) : (t = t.memoizedProps, t !== a && Ul(e), yt(e), nf(
          e,
          n,
          t,
          a,
          l
        )), null;
      case 27:
        if (co(e), l = ba.current, n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== a && Ul(e);
        else {
          if (!a) {
            if (e.stateNode === null)
              throw Error(N(166));
            return yt(e), e.subtreeFlags &= -33554433, null;
          }
          t = bl.current, Yn(e) ? Rh(e, t) : (t = M0(n, a, l), e.stateNode = t, Ul(e));
        }
        return yt(e), e.subtreeFlags &= -33554433, null;
      case 5:
        if (co(e), n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== a && Ul(e);
        else {
          if (!a) {
            if (e.stateNode === null)
              throw Error(N(166));
            return yt(e), e.subtreeFlags &= -33554433, null;
          }
          if (u = bl.current, Yn(e))
            Rh(e, u);
          else {
            var i = Ri(
              ba.current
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
            u[$t] = e, u[Se] = a;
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
            a && Ul(e);
          }
        }
        return yt(e), e.subtreeFlags &= -33554433, nf(
          e,
          e.type,
          t === null ? null : t.memoizedProps,
          e.pendingProps,
          l
        ), null;
      case 6:
        if (t && e.stateNode != null)
          t.memoizedProps !== a && Ul(e);
        else {
          if (typeof a != "string" && e.stateNode === null)
            throw Error(N(166));
          if (t = ba.current, Yn(e)) {
            if (t = e.stateNode, l = e.memoizedProps, a = null, n = Vt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  a = n.memoizedProps;
              }
            t[$t] = e, t = !!(t.nodeValue === l || a !== null && a.suppressHydrationWarning === !0 || b0(t.nodeValue, l)), t || Da(e, !0);
          } else
            t = Ri(t).createTextNode(
              a
            ), t[$t] = e, e.stateNode = t;
        }
        return yt(e), null;
      case 31:
        if (l = e.memoizedState, t === null || t.memoizedState !== null) {
          if (a = Yn(e), l !== null) {
            if (t === null) {
              if (!a) throw Error(N(318));
              if (t = e.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(557));
              t[$t] = e;
            } else
              sn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            yt(e), t = !1;
          } else
            l = Ps(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = l), t = !0;
          if (!t)
            return e.flags & 256 ? (Te(e), e) : (Te(e), null);
          if ((e.flags & 128) !== 0)
            throw Error(N(558));
        }
        return yt(e), null;
      case 13:
        if (a = e.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = Yn(e), a !== null && a.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(N(318));
              if (n = e.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(N(317));
              n[$t] = e;
            } else
              sn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            yt(e), n = !1;
          } else
            n = Ps(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return e.flags & 256 ? (Te(e), e) : (Te(e), null);
        }
        return Te(e), (e.flags & 128) !== 0 ? (e.lanes = l, e) : (l = a !== null, t = t !== null && t.memoizedState !== null, l && (a = e.child, n = null, a.alternate !== null && a.alternate.memoizedState !== null && a.alternate.memoizedState.cachePool !== null && (n = a.alternate.memoizedState.cachePool.pool), u = null, a.memoizedState !== null && a.memoizedState.cachePool !== null && (u = a.memoizedState.cachePool.pool), u !== n && (a.flags |= 2048)), l !== t && l && (e.child.flags |= 8192), kc(e, e.updateQueue), yt(e), null);
      case 4:
        return mu(), t === null && yd(e.stateNode.containerInfo), e.flags |= 67108864, yt(e), null;
      case 10:
        return Ll(e.type), yt(e), null;
      case 19:
        if ($r(e), a = e.memoizedState, a === null) return yt(e), null;
        if (n = (e.flags & 128) !== 0, u = a.rendering, u === null)
          if (n) ei(a, !1);
          else {
            if (Dt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = e.child; t !== null; ) {
                if (u = yo(t), u !== null) {
                  for (e.flags |= 128, ei(a, !1), t = u.updateQueue, e.updateQueue = t, kc(e, t), e.subtreeFlags = 0, t = l, l = e.child; l !== null; )
                    Rv(l, t), l = l.sibling;
                  return Di(
                    e,
                    Ft.current & 1 | 2
                  ), K && Hl(e, a.treeForkCount), e.child;
                }
                t = t.sibling;
              }
            a.tail !== null && Oe() > Co && (e.flags |= 128, n = !0, ei(a, !1), e.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = yo(u), t !== null) {
              if (e.flags |= 128, n = !0, t = t.updateQueue, e.updateQueue = t, kc(e, t), ei(a, !0), a.tail === null && a.tailMode !== "collapsed" && a.tailMode !== "visible" && !u.alternate && !K)
                return yt(e), null;
            } else
              2 * Oe() - a.renderingStartTime > Co && l !== 536870912 && (e.flags |= 128, n = !0, ei(a, !1), e.lanes = 4194304);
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
          return a.rendering = t, a.tail = t.sibling, a.renderingStartTime = Oe(), t.sibling = null, u = Ft.current, u = n ? u & 1 | 2 : u & 1, a.tailMode === "visible" || a.tailMode === "collapsed" || !l || K ? Di(e, u) : (l = u, St(Pt, e), St(Ft, l), ae === null && (ae = e)), K && Hl(e, a.treeForkCount), t;
        }
        return yt(e), null;
      case 22:
      case 23:
        return Te(e), Kr(), a = e.memoizedState !== null, t !== null ? t.memoizedState !== null !== a && (e.flags |= 8192) : a && (e.flags |= 8192), a ? (l & 536870912) !== 0 && (e.flags & 128) === 0 && (yt(e), e.subtreeFlags & 6 && (e.flags |= 8192)) : yt(e), l = e.updateQueue, l !== null && kc(e, l.retryQueue), l = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (l = t.memoizedState.cachePool.pool), a = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (a = e.memoizedState.cachePool.pool), a !== l && (e.flags |= 2048), t !== null && Wt(un), null;
      case 24:
        return l = null, t !== null && (l = t.memoizedState.cache), e.memoizedState.cache !== l && (e.flags |= 2048), Ll(Ut), yt(e), null;
      case 25:
        return null;
      case 30:
        return e.flags |= 33554432, yt(e), null;
    }
    throw Error(N(156, e.tag));
  }
  function DS(t, e) {
    switch (Gr(e), e.tag) {
      case 1:
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 3:
        return Ll(Ut), mu(), t = e.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (e.flags = t & -65537 | 128, e) : null;
      case 26:
      case 27:
      case 5:
        return co(e), null;
      case 31:
        if (e.memoizedState !== null) {
          if (Te(e), e.alternate === null)
            throw Error(N(340));
          sn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 13:
        if (Te(e), t = e.memoizedState, t !== null && t.dehydrated !== null) {
          if (e.alternate === null)
            throw Error(N(340));
          sn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 19:
        return $r(e), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, t = e.memoizedState, t !== null && (t.rendering = null, t.tail = null), e.flags |= 4, e) : null;
      case 4:
        return mu(), null;
      case 10:
        return Ll(e.type), null;
      case 22:
      case 23:
        return Te(e), Kr(), t !== null && Wt(un), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 24:
        return Ll(Ut), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function Bg(t, e) {
    switch (Gr(e), e.tag) {
      case 3:
        Ll(Ut), mu();
        break;
      case 26:
      case 27:
      case 5:
        co(e);
        break;
      case 4:
        mu();
        break;
      case 31:
        e.memoizedState !== null && Te(e);
        break;
      case 13:
        Te(e);
        break;
      case 19:
        $r(e);
        break;
      case 10:
        Ll(e.type);
        break;
      case 22:
      case 23:
        Te(e), Kr(), t !== null && Wt(un);
        break;
      case 24:
        Ll(Ut);
    }
  }
  function Ki(t, e) {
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
    } catch (c) {
      st(e, e.return, c);
    }
  }
  function ka(t, e, l) {
    try {
      var a = e.updateQueue, n = a !== null ? a.lastEffect : null;
      if (n !== null) {
        var u = n.next;
        a = u;
        do {
          if ((a.tag & t) === t) {
            var i = a.inst, c = i.destroy;
            if (c !== void 0) {
              i.destroy = void 0, n = e;
              var o = l, s = c;
              try {
                s();
              } catch (f) {
                st(
                  n,
                  o,
                  f
                );
              }
            }
          }
          a = a.next;
        } while (a !== u);
      }
    } catch (f) {
      st(e, e.return, f);
    }
  }
  function Rg(t) {
    var e = t.updateQueue;
    if (e !== null) {
      var l = t.stateNode;
      try {
        Qv(e, l);
      } catch (a) {
        st(t, t.return, a);
      }
    }
  }
  function Ug(t, e, l) {
    l.props = pn(
      t.type,
      t.memoizedProps
    ), l.state = t.memoizedState;
    try {
      l.componentWillUnmount();
    } catch (a) {
      st(t, e, a);
    }
  }
  function ml(t, e) {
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
            var n = t.stateNode, u = jl(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = z0(u)), a = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new Me(t);
              be(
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
    } catch (c) {
      st(t, e, c);
    }
  }
  function Kt(t, e) {
    var l = t.ref, a = t.refCleanup;
    if (l !== null)
      if (typeof a == "function")
        try {
          a();
        } catch (n) {
          st(t, e, n);
        } finally {
          t.refCleanup = null, t = t.alternate, t != null && (t.refCleanup = null);
        }
      else if (typeof l == "function")
        try {
          l(null);
        } catch (n) {
          st(t, e, n);
        }
      else l.current = null;
  }
  function To(t, e) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && e !== null)
      for (var l = 0; l < e.length; l++)
        A0(
          t.stateNode,
          e[l]
        );
  }
  function op(t) {
    for (var e = t.return; e !== null && (rd(e) && A0(t.stateNode, e.stateNode), !fd(e)); )
      e = e.return;
  }
  function bi(t) {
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
      st(t, t.return, n);
    }
  }
  function uf(t, e, l) {
    try {
      var a = t.stateNode;
      tN(a, t.type, l, e), a[Se] = e;
    } catch (n) {
      st(t, t.return, n);
    }
  }
  function Hg(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && Ua(t.type) || t.tag === 4;
  }
  function cf(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || Hg(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && Ua(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function er(t, e, l, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? (l.nodeType === 9 ? l.body : l.nodeName === "HTML" ? l.ownerDocument.body : l).insertBefore(n, e) : (e = l.nodeType === 9 ? l.body : l.nodeName === "HTML" ? l.ownerDocument.body : l, e.appendChild(n), l = l._reactRootContainer, l != null || e.onclick !== null || (e.onclick = vl)), To(t, a), lt = !0;
    else if (n !== 4 && (n === 27 && (To(t, a), a = null, Ua(t.type) && (l = t.stateNode, e = null)), t = t.child, t !== null))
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
  function Eo(t, e, l, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? l.insertBefore(n, e) : l.appendChild(n), To(t, a), lt = !0;
    else if (n !== 4 && (n === 27 && (To(t, a), a = null, Ua(t.type) && (l = t.stateNode)), t = t.child, t !== null))
      for (Eo(
        t,
        e,
        l,
        a
      ), t = t.sibling; t !== null; )
        Eo(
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
      It(e, a, l), e[$t] = t, e[Se] = l;
    } catch (u) {
      st(t, t.return, u);
    }
  }
  var zo = !1, Ee = null;
  function sp(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (zo = !0);
  }
  var hl = null;
  function fp() {
    var t = hl;
    return hl = null, t;
  }
  var ve = 0;
  function Au(t, e, l, a, n) {
    return ve = 0, qg(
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
          var c = Nr(i);
          a.push(c), c.view && (u = !0);
        } else
          u || Nr(i).view && (u = !0);
        zo = !0, w0(
          i,
          ve === 0 ? e : e + "_" + ve,
          l
        ), ve++;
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
  function Nl(t, e) {
    for (; t !== null; )
      t.tag === 5 ? T0(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && e || Nl(
        t.child,
        e
      )), t = t.sibling;
  }
  function Wc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (Wc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var e = t.memoizedProps;
          if (e.name == null || e.name === "auto")
            throw Error(N(544));
          var l = e.name;
          e = Kl(e.default, e.share), e !== "none" && (Au(
            t,
            l,
            e,
            null,
            !1
          ) || Nl(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function lr(t, e) {
    if (t.tag === 30) {
      var l = t.stateNode, a = t.memoizedProps, n = jl(a, l), u = Kl(
        a.default,
        l.paired ? a.share : a.enter
      );
      u !== "none" ? Au(t, n, u, null, !1) ? (Wc(t), l.paired || e || yu(t, a.onEnter)) : Nl(t.child, !1) : Wc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        lr(t, e), t = t.sibling;
    else Wc(t);
  }
  function ar(t) {
    if (Ee !== null && Ee.size !== 0) {
      var e = Ee;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var l = t.memoizedProps, a = l.name;
              if (a != null && a !== "auto") {
                var n = e.get(a);
                if (n !== void 0) {
                  var u = Kl(
                    l.default,
                    l.share
                  );
                  if (u !== "none" && (Au(
                    t,
                    a,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, yu(t, l.onShare)) : Nl(t.child, !1)), e.delete(a), e.size === 0) break;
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
      var e = t.memoizedProps, l = jl(e, t.stateNode), a = Ee !== null ? Ee.get(l) : void 0, n = Kl(
        e.default,
        a !== void 0 ? e.share : e.exit
      );
      n !== "none" && (Au(t, l, n, null, !1) ? a !== void 0 ? (n = t.stateNode, a.paired = n, n.paired = a, Ee.delete(l), yu(t, e.onShare)) : yu(t, e.onExit) : Nl(t.child, !1)), Ee !== null && ar(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        nr(t), t = t.sibling;
    else
      Ee !== null && ar(t);
  }
  function Lg(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, l = jl(e, t.stateNode);
        e = Kl(e.default, e.update), t.flags &= -5, e !== "none" && Au(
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
            e.paired !== null && (e.paired = null, Nl(t.child, !1));
          }
          ur(t);
        }
        t = t.sibling;
      }
  }
  function Fc(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, Nl(t.child, !1), ur(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Fc(t), t = t.sibling;
    else ur(t);
  }
  function Yg(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? Nl(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && Yg(t), t = t.sibling;
  }
  function dd(t, e, l, a, n, u, i) {
    for (var c = !1; e !== null; ) {
      if (e.tag === 5) {
        var o = e.stateNode;
        if (u !== null && ve < u.length) {
          var s = u[ve], f = Nr(o);
          (s.view || f.view) && (c = !0);
          var v;
          if (v = (t.flags & 4) === 0)
            if (f.clip) v = !0;
            else {
              v = s.rect;
              var d = f.rect;
              v = v.y !== d.y || v.x !== d.x || v.height !== d.height || v.width !== d.width;
            }
          v && (t.flags |= 4), f.abs ? f = !s.abs : (s = s.rect, f = f.rect, f = s.height !== f.height || s.width !== f.width), f && (t.flags |= 32);
        } else t.flags |= 32;
        (t.flags & 4) !== 0 && w0(
          o,
          ve === 0 ? l : l + "_" + ve,
          n
        ), c && (t.flags & 4) !== 0 || (hl === null && (hl = []), hl.push(
          o,
          ve === 0 ? a : a + "_" + ve,
          e.memoizedProps
        )), ve++;
      } else (e.tag !== 22 || e.memoizedState === null) && (e.tag === 30 && i ? t.flags |= e.flags & 32 : dd(
        t,
        e.child,
        l,
        a,
        n,
        u,
        i
      ) && (c = !0));
      e = e.sibling;
    }
    return c;
  }
  function jg(t, e) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var l = t.memoizedProps, a = t.stateNode, n = jl(l, a), u = Kl(l.default, l.update);
        if (e) {
          a = a.clones;
          var i = a === null ? null : a.map(iN);
        } else
          i = t.memoizedState, t.memoizedState = null;
        a = t;
        var c = t.child;
        ve = 0, n = dd(
          a,
          c,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (e || yu(t, l.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && jg(t, e);
      t = t.sibling;
    }
  }
  var Gt = !1, ut = !1, fl = !1, of = !1, rp = typeof WeakSet == "function" ? WeakSet : Set, Xt = null, rl = !1, si = !1, Oo = !1, ir = !1;
  function MS(t, e, l) {
    if (t = t.containerInfo, yr = Eu, t = Ov(t), qr(t)) {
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
            var c = 0, o = -1, s = -1, f = 0, v = 0, d = t, h = null;
            e: for (; ; ) {
              for (var b; d !== a || u !== 0 && d.nodeType !== 3 || (o = c + u), d !== i || n !== 0 && d.nodeType !== 3 || (s = c + n), d.nodeType === 3 && (c += d.nodeValue.length), (b = d.firstChild) !== null; )
                h = d, d = b;
              for (; ; ) {
                if (d === t) break e;
                if (h === a && ++f === u && (o = c), h === i && ++v === n && (s = c), (b = d.nextSibling) !== null) break;
                d = h, h = d.parentNode;
              }
              d = b;
            }
            a = o === -1 || s === -1 ? null : { start: o, end: s };
          } else a = null;
        }
      a = a || { start: 0, end: 0 };
    } else a = null;
    for (br = { focusedElem: t, selectionRange: a }, Eu = !1, l = (l & 335544064) === l, Xt = e, e = l ? 9270 : 1024; Xt !== null; ) {
      if (t = Xt, l && (a = t.deletions, a !== null))
        for (u = 0; u < a.length; u++)
          l && nr(a[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        l && sp(t), Bc(l);
      else {
        if (t.tag === 22) {
          if (a = t.alternate, t.memoizedState !== null) {
            a !== null && a.memoizedState === null && l && nr(a), Bc(l);
            continue;
          } else if (a !== null && a.memoizedState !== null) {
            l && sp(t), Bc(l);
            continue;
          }
        }
        a = t.child, (t.subtreeFlags & e) !== 0 && a !== null ? (a.return = t, Xt = a) : (l && Lg(t), Bc(l));
      }
    }
    Ee = null;
  }
  function Bc(t) {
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
              var i = pn(
                e.type,
                n
              );
              l = u.getSnapshotBeforeUpdate(
                i,
                a
              ), u.__reactInternalSnapshotBeforeUpdate = l;
            } catch (c) {
              st(e, e.return, c);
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
          l && a !== null && (l = jl(
            a.memoizedProps,
            a.stateNode
          ), n = e.memoizedProps, n = Kl(n.default, n.update), n !== "none" && Au(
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
        dl(t, l), a & 4 && Ki(5, l);
        break;
      case 1:
        if (dl(t, l), a & 4)
          if (t = l.stateNode, e === null)
            try {
              t.componentDidMount();
            } catch (i) {
              st(l, l.return, i);
            }
          else {
            var n = pn(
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
              st(
                l,
                l.return,
                i
              );
            }
          }
        a & 64 && Rg(l), a & 512 && ml(l, l.return);
        break;
      case 3:
        if (dl(t, l), a & 64 && (t = l.updateQueue, t !== null)) {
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
            st(l, l.return, i);
          }
        }
        break;
      case 27:
        e === null && a & 4 && xg(l);
      case 26:
      case 5:
        dl(t, l), e === null && a & 4 && tr(l), a & 512 && ml(l, l.return);
        break;
      case 12:
        dl(t, l);
        break;
      case 31:
        dl(t, l), a & 4 && Zg(t, l);
        break;
      case 13:
        dl(t, l), a & 4 && Kg(t, l), a & 64 && (t = l.memoizedState, t !== null && (t = t.dehydrated, t !== null && (l = XS.bind(
          null,
          l
        ), wN(t, l))));
        break;
      case 22:
        if (a = l.memoizedState !== null || Gt, !a) {
          var u = e !== null && e.memoizedState !== null || ut;
          e = Gt, n = ut, Gt = a, (ut = u) && !n ? (a = 2, (l.subtreeFlags & 8772) !== 0 && (a |= 1), Fe(
            t,
            l,
            a
          )) : dl(t, l), Gt = e, ut = n;
        }
        break;
      case 30:
        dl(t, l), a & 512 && ml(l, l.return);
        break;
      case 7:
        a & 512 && ml(l, l.return);
      default:
        dl(t, l);
    }
  }
  function cr(t, e) {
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
        } catch (o) {
          st(t, t.return, o);
        }
        or(t, e);
        break;
      case 6:
        try {
          t.stateNode.nodeValue = e ? "" : t.memoizedProps, lt = !0;
        } catch (o) {
          st(t, t.return, o);
        }
        break;
      case 18:
        try {
          var c = t.stateNode;
          e ? _p(c, !0) : _p(t.stateNode, !1);
        } catch (o) {
          st(t, t.return, o);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && cr(t, e);
        break;
      default:
        cr(t, e);
    }
  }
  function or(t, e) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var l = t, a = e;
          switch (l.tag) {
            case 4:
              Xg(l, a);
              break t;
            case 22:
              l.memoizedState === null && or(l, a);
              break t;
            default:
              or(l, a);
          }
        }
        t = t.sibling;
      }
  }
  function Qg(t) {
    var e = t.alternate;
    e !== null && (t.alternate = null, Qg(e)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (e = t.stateNode, e !== null && Ho(e)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var zt = null, he = !1;
  function We(t, e, l) {
    for (l = l.child; l !== null; )
      Vg(t, e, l), l = l.sibling;
  }
  function Vg(t, e, l) {
    if (_e && typeof _e.onCommitFiberUnmount == "function")
      try {
        _e.onCommitFiberUnmount(Yi, l);
      } catch {
      }
    switch (l.tag) {
      case 26:
        ut || Kt(l, e), We(
          t,
          e,
          l
        ), l.memoizedState ? l.memoizedState.count-- : l.stateNode && !ut && (l = l.stateNode, l.parentNode.removeChild(l));
        break;
      case 27:
        ut || Kt(l, e), bi(l);
        var a = zt, n = he;
        Ua(l.type) && (zt = l.stateNode, he = !1), We(
          t,
          e,
          l
        ), k0(
          l.stateNode,
          l.type,
          l.memoizedProps
        ), zt = a, he = n;
        break;
      case 5:
        ut || Kt(l, e), bi(l);
      case 6:
        if (l.tag === 6 && bi(l), a = zt, n = he, zt = null, We(
          t,
          e,
          l
        ), zt = a, he = n, zt !== null)
          if (he)
            try {
              (zt.nodeType === 9 ? zt.body : zt.nodeName === "HTML" ? zt.ownerDocument.body : zt).removeChild(l.stateNode), lt = !0;
            } catch (u) {
              st(
                l,
                e,
                u
              );
            }
          else
            try {
              zt.removeChild(l.stateNode), lt = !0;
            } catch (u) {
              st(
                l,
                e,
                u
              );
            }
        break;
      case 18:
        zt !== null && (he ? (t = zt, Op(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          l.stateNode
        ), zu(t)) : Op(zt, l.stateNode));
        break;
      case 4:
        a = zt, n = he, zt = l.stateNode.containerInfo, he = !0, We(
          t,
          e,
          l
        ), zt = a, he = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        ka(2, l, e), ut || ka(4, l, e), We(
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
        )), We(
          t,
          e,
          l
        );
        break;
      case 21:
        We(
          t,
          e,
          l
        );
        break;
      case 22:
        ut = (a = ut) || l.memoizedState !== null, We(
          t,
          e,
          l
        ), ut = a;
        break;
      case 30:
        Kt(l, e), We(
          t,
          e,
          l
        );
        break;
      case 7:
        ut || Kt(l, e), We(
          t,
          e,
          l
        );
        break;
      default:
        We(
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
        zu(t);
      } catch (l) {
        st(e, e.return, l);
      }
    }
  }
  function Kg(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        zu(t);
      } catch (l) {
        st(e, e.return, l);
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
  function Rc(t, e) {
    var l = kS(t);
    e.forEach(function(a) {
      if (!l.has(a)) {
        l.add(a);
        var n = QS.bind(null, t, a);
        a.then(n, n);
      }
    });
  }
  function se(t, e, l) {
    var a = e.deletions;
    if (a !== null)
      for (var n = 0; n < a.length; n++) {
        var u = a[n], i = t, c = e, o = c;
        t: for (; o !== null; ) {
          switch (o.tag) {
            case 27:
              if (Ua(o.type)) {
                zt = o.stateNode, he = !1;
                break t;
              }
              break;
            case 5:
              zt = o.stateNode, he = !1;
              break t;
            case 3:
            case 4:
              zt = o.stateNode.containerInfo, he = !0;
              break t;
          }
          o = o.return;
        }
        if (zt === null) throw Error(N(160));
        Vg(i, c, u), zt = null, he = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (e.subtreeFlags & 13886)
      for (e = e.child; e !== null; )
        $g(e, t, l), e = e.sibling;
  }
  var Ie = null;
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
        se(e, t, l), fe(t), n & 4 && (ka(3, t, t.return), Ki(3, t), ka(5, t, t.return));
        break;
      case 1:
        se(e, t, l), fe(t), n & 512 && (ut || a === null || Kt(a, a.return)), n & 64 && Gt && (t = t.updateQueue, t !== null && (e = t.callbacks, e !== null && (l = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = l === null ? e : l.concat(e))));
        break;
      case 26:
        if (u = Ie, se(e, t, l), fe(t), n & 512 && (ut || a === null || Kt(a, a.return)), n & 4)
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
                        a = n.getElementsByTagName("title")[0], (!a || a[Xi] || a[$t] || a.namespaceURI === "http://www.w3.org/2000/svg" || a.hasAttribute("itemprop")) && (a = n.createElement(e), n.head.insertBefore(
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
        se(e, t, l), fe(t), n & 512 && (ut || a === null || Kt(a, a.return)), a !== null && n & 4 && uf(
          t,
          t.memoizedProps,
          a.memoizedProps
        );
        break;
      case 5:
        if (u = fl, fl = !1, se(e, t, l), fl = u, fe(t), n & 512 && (ut || a === null || Kt(a, a.return)), t.flags & 32) {
          e = t.stateNode;
          try {
            pu(e, ""), lt = !0;
          } catch (f) {
            st(t, t.return, f);
          }
        }
        n & 4 && t.stateNode != null && (e = t.memoizedProps, uf(
          t,
          e,
          a !== null ? a.memoizedProps : e
        )), n & 1024 && (of = !0);
        break;
      case 6:
        if (se(e, t, l), fe(t), n & 4) {
          if (t.stateNode === null)
            throw Error(N(162));
          e = t.memoizedProps, l = t.stateNode;
          try {
            l.nodeValue = e, lt = !0;
          } catch (f) {
            st(t, t.return, f);
          }
        }
        break;
      case 3:
        if (lt = !1, eo = null, u = Ie, Ie = Ui(e.containerInfo), se(e, t, l), Ie = u, fe(t), n & 4 && a !== null && a.memoizedState.isDehydrated)
          try {
            zu(e.containerInfo);
          } catch (f) {
            st(t, t.return, f);
          }
        of && (of = !1, Jg(t)), lt = !1;
        break;
      case 4:
        n = fl, fl = Gt, a = gh(), u = Ie, Ie = Ui(
          t.stateNode.containerInfo
        ), se(e, t, l), fe(t), Ie = u, lt && si && (Oo = !0), lt = a, fl = n;
        break;
      case 12:
        se(e, t, l), fe(t);
        break;
      case 31:
        se(e, t, l), fe(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Rc(t, e)));
        break;
      case 13:
        se(e, t, l), fe(t), t.child.flags & 8192 && t.memoizedState !== null != (a !== null && a.memoizedState !== null) && (Jo = Oe()), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Rc(t, e)));
        break;
      case 22:
        u = t.memoizedState !== null, i = a !== null && a.memoizedState !== null;
        var c = Gt, o = ut, s = fl;
        Gt = c || u, fl = s || u, ut = o || i, se(e, t, l), ut = o, fl = s, Gt = c, fe(t), n & 8192 && (e = t.stateNode, e._visibility = u ? e._visibility & -2 : e._visibility | 1, !u || a === null || i || Gt || ut || (e = i || ut, l = Gt, a = ut, Gt = u || Gt, ut = e, sa(t, 2), Gt = l, ut = a), !u && fl || cr(t, u)), n & 4 && (e = t.updateQueue, e !== null && (l = e.retryQueue, l !== null && (e.retryQueue = null, Rc(t, l))));
        break;
      case 19:
        se(e, t, l), fe(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Rc(t, e)));
        break;
      case 30:
        n & 512 && (ut || a === null || Kt(a, a.return)), n = gh(), u = si, i = (l & 335544064) === l, c = t.memoizedProps, si = i && Kl(
          c.default,
          c.update
        ) !== "none", se(e, t, l), fe(t), i && a !== null && lt && (t.flags |= 4), si = u, lt = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (ut || a === null || Kt(a, a.return)), a && a.stateNode !== null && (a.stateNode._fragmentFiber = t);
      default:
        se(e, t, l), fe(t);
    }
  }
  function fe(t) {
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
            var c = l.stateNode, o = cf(t);
            Eo(
              t,
              o,
              c,
              i
            );
            break;
          case 5:
            var s = l.stateNode;
            l.flags & 32 && (pu(s, ""), l.flags &= -33);
            var f = cf(t);
            Eo(
              t,
              f,
              s,
              i
            );
            break;
          case 3:
          case 4:
            var v = l.stateNode.containerInfo, d = cf(t);
            er(
              t,
              d,
              v,
              i
            );
            break;
          default:
            throw Error(N(161));
        }
      } catch (h) {
        st(t, t.return, h);
      }
      t.flags &= -3;
    }
    e & 4096 && (t.flags &= -4097);
  }
  function Jg(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var e = t;
        Jg(e), e.tag === 5 && e.flags & 1024 && (e = e.stateNode, Eu = !0, e.reset(), Eu = !1), t = t.sibling;
      }
  }
  function jn(t, e) {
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
          if (ir = rl = !1, fp(), jn(e, t), !rl && !Oo) {
            if (t = hl, t !== null)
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
          hl = null;
          break;
        case 5:
          jn(e, t);
          break;
        case 4:
          a = rl, rl = !1, jn(e, t), rl && (Oo = !0), rl = a;
          break;
        case 22:
          t.memoizedState === null && (l.memoizedState !== null ? lr(t, !1) : jn(e, t));
          break;
        case 30:
          a = rl, n = fp(), rl = !1, jn(e, t), rl && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          e = jl(u, i), i = jl(l.memoizedProps, i);
          var c = Kl(u.default, u.update);
          c === "none" ? e = !1 : (u = l.memoizedState, l.memoizedState = null, l = t.child, ve = 0, e = dd(
            t,
            l,
            e,
            i,
            c,
            u,
            !0
          ), ve !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && e ? (yu(
            t,
            t.memoizedProps.onUpdate
          ), hl = n) : n !== null && (n.push.apply(n, hl), hl = n), rl = (t.flags & 32) !== 0 ? !0 : a;
          break;
        default:
          jn(e, t);
      }
  }
  function dl(t, e) {
    if (e.subtreeFlags & 8772)
      for (e = e.child; e !== null; )
        Gg(t, e.alternate, e), e = e.sibling;
  }
  function sa(t, e) {
    for (t = t.child; t !== null; ) {
      var l = t, a = e;
      switch (l.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          ka(4, l, l.return), sa(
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
          ), sa(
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
          Kt(l, l.return), l.tag !== 5 && l.tag !== 27 || bi(l), sa(
            l,
            a
          );
          break;
        case 6:
          bi(l);
          break;
        case 26:
          Kt(l, l.return), n = l.stateNode, l.memoizedState !== null || n === null || ut || n.parentNode.removeChild(n), sa(
            l,
            a
          );
          break;
        case 22:
          l.memoizedState === null && sa(
            l,
            a
          );
          break;
        case 30:
          Kt(l, l.return), sa(
            l,
            a
          );
          break;
        case 7:
          Kt(l, l.return);
        default:
          sa(
            l,
            a
          );
      }
      t = t.sibling;
    }
  }
  function Fe(t, e, l) {
    for (l = (e.subtreeFlags & 8772) !== 0 ? l : l & -2, e = e.child; e !== null; ) {
      var a = e.alternate, n = t, u = e, i = u.flags, c = (l & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          Fe(
            n,
            u,
            l
          ), Ki(4, u);
          break;
        case 1:
          if (Fe(
            n,
            u,
            l
          ), a = u, n = a.stateNode, typeof n.componentDidMount == "function")
            try {
              n.componentDidMount();
            } catch (f) {
              st(a, a.return, f);
            }
          if (a = u, n = a.updateQueue, n !== null) {
            var o = a.stateNode;
            try {
              var s = n.shared.hiddenCallbacks;
              if (s !== null)
                for (n.shared.hiddenCallbacks = null, n = 0; n < s.length; n++)
                  Xv(s[n], o);
            } catch (f) {
              st(a, a.return, f);
            }
          }
          c && i & 64 && Rg(u), ml(u, u.return);
          break;
        case 27:
          (l & 2) !== 0 && xg(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || op(u), Fe(
            n,
            u,
            l
          ), c && a === null && i & 4 && tr(u), ml(u, u.return);
          break;
        case 6:
          op(u);
          break;
        case 26:
          o = u.stateNode, u.memoizedState !== null || o === null || Gt || zr(
            Ui(o.ownerDocument),
            u.type,
            o
          ), Fe(
            n,
            u,
            l
          ), c && a === null && i & 4 && tr(u), ml(u, u.return);
          break;
        case 12:
          Fe(
            n,
            u,
            l
          );
          break;
        case 31:
          Fe(
            n,
            u,
            l
          ), c && i & 4 && Zg(n, u);
          break;
        case 13:
          Fe(
            n,
            u,
            l
          ), c && i & 4 && Kg(n, u);
          break;
        case 22:
          u.memoizedState === null && Fe(
            n,
            u,
            l
          ), ml(u, u.return);
          break;
        case 30:
          Fe(
            n,
            u,
            l
          ), ml(u, u.return);
          break;
        case 7:
          ml(u, u.return);
        default:
          Fe(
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
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (l = t.memoizedState.cachePool.pool), t = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (t = e.memoizedState.cachePool.pool), t !== l && (t != null && t.refCount++, l != null && Vi(l));
  }
  function hd(t, e) {
    t = null, e.alternate !== null && (t = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== t && (e.refCount++, t != null && Vi(t));
  }
  function Ue(t, e, l, a) {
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
    n && e.alternate === null && e.return !== null && e.return.alternate !== null && Fc(e);
    var u = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        Ue(
          t,
          e,
          l,
          a
        ), u & 2048 && Ki(9, e);
        break;
      case 1:
        Ue(
          t,
          e,
          l,
          a
        );
        break;
      case 3:
        Ue(
          t,
          e,
          l,
          a
        ), n && ir && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, e.alternate !== null && (u = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== u && (e.refCount++, u != null && Vi(u)));
        break;
      case 12:
        if (u & 2048) {
          Ue(
            t,
            e,
            l,
            a
          ), u = e.stateNode;
          try {
            var i = e.memoizedProps, c = i.id, o = i.onPostCommit;
            typeof o == "function" && o(
              c,
              e.alternate === null ? "mount" : "update",
              u.passiveEffectDuration,
              -0
            );
          } catch (s) {
            st(e, e.return, s);
          }
        } else
          Ue(
            t,
            e,
            l,
            a
          );
        break;
      case 31:
        Ue(
          t,
          e,
          l,
          a
        );
        break;
      case 13:
        Ue(
          t,
          e,
          l,
          a
        );
        break;
      case 23:
        break;
      case 22:
        i = e.stateNode, c = e.alternate, e.memoizedState !== null ? (n && c !== null && c.memoizedState === null && Fc(c), i._visibility & 2 ? Ue(
          t,
          e,
          l,
          a
        ) : Si(
          t,
          e
        )) : (n && c !== null && c.memoizedState !== null && Fc(e), i._visibility & 2 ? Ue(
          t,
          e,
          l,
          a
        ) : (i._visibility |= 2, Xn(
          t,
          e,
          l,
          a,
          (e.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && md(c, e);
        break;
      case 24:
        Ue(
          t,
          e,
          l,
          a
        ), u & 2048 && hd(e.alternate, e);
        break;
      case 30:
        n && (u = e.alternate, u !== null && (Nl(u.child, !0), Nl(e.child, !0))), Ue(
          t,
          e,
          l,
          a
        );
        break;
      default:
        Ue(
          t,
          e,
          l,
          a
        );
    }
  }
  function Xn(t, e, l, a, n) {
    for (n = n && ((e.subtreeFlags & 10256) !== 0 || !1), e = e.child; e !== null; ) {
      var u = t, i = e, c = l, o = a, s = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          Xn(
            u,
            i,
            c,
            o,
            n
          ), Ki(8, i);
          break;
        case 23:
          break;
        case 22:
          var f = i.stateNode;
          i.memoizedState !== null ? f._visibility & 2 ? Xn(
            u,
            i,
            c,
            o,
            n
          ) : Si(
            u,
            i
          ) : (f._visibility |= 2, Xn(
            u,
            i,
            c,
            o,
            n
          )), n && s & 2048 && md(
            i.alternate,
            i
          );
          break;
        case 24:
          Xn(
            u,
            i,
            c,
            o,
            n
          ), n && s & 2048 && hd(i.alternate, i);
          break;
        default:
          Xn(
            u,
            i,
            c,
            o,
            n
          );
      }
      e = e.sibling;
    }
  }
  function Si(t, e) {
    if (e.subtreeFlags & 10256)
      for (e = e.child; e !== null; ) {
        var l = t, a = e, n = a.flags;
        switch (a.tag) {
          case 22:
            Si(l, a), n & 2048 && md(
              a.alternate,
              a
            );
            break;
          case 24:
            Si(l, a), n & 2048 && hd(a.alternate, a);
            break;
          default:
            Si(l, a);
        }
        e = e.sibling;
      }
  }
  var tn = 8192;
  function Fa(t, e, l) {
    if (t.subtreeFlags & tn)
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
        Fa(
          t,
          e,
          l
        ), t.flags & tn && (t.memoizedState !== null ? HN(
          l,
          Ie,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (e & 335544128) === e && xp(l, t)));
        break;
      case 5:
        Fa(
          t,
          e,
          l
        ), t.flags & tn && (t = t.stateNode, (e & 335544128) === e && xp(l, t));
        break;
      case 3:
      case 4:
        var a = Ie;
        Ie = Ui(t.stateNode.containerInfo), Fa(
          t,
          e,
          l
        ), Ie = a;
        break;
      case 22:
        t.memoizedState === null && (a = t.alternate, a !== null && a.memoizedState !== null ? (a = tn, tn = 16777216, Fa(
          t,
          e,
          l
        ), tn = a) : Fa(
          t,
          e,
          l
        ));
        break;
      case 30:
        if ((t.flags & tn) !== 0 && (a = t.memoizedProps.name, a != null && a !== "auto")) {
          var n = t.stateNode;
          n.paired = null, Ee === null && (Ee = /* @__PURE__ */ new Map()), Ee.set(a, n);
        }
        Fa(
          t,
          e,
          l
        );
        break;
      default:
        Fa(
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
  function li(t) {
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
        li(t), t.flags & 2048 && ka(9, t, t.return);
        break;
      case 3:
        li(t);
        break;
      case 12:
        li(t);
        break;
      case 22:
        var e = t.stateNode;
        t.memoizedState !== null && e._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (e._visibility &= -3, Ic(t)) : li(t);
        break;
      default:
        li(t);
    }
  }
  function Ic(t) {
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
          ka(8, e, e.return), Ic(e);
          break;
        case 22:
          l = e.stateNode, l._visibility & 2 && (l._visibility &= -3, Ic(e));
          break;
        default:
          Ic(e);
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
          ka(8, l, e);
          break;
        case 23:
        case 22:
          if (l.memoizedState !== null && l.memoizedState.cachePool !== null) {
            var a = l.memoizedState.cachePool.pool;
            a != null && a.refCount++;
          }
          break;
        case 24:
          Vi(l.memoizedState.cache);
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
  }, RS = typeof WeakMap == "function" ? WeakMap : Map, at = 0, rt = null, F = null, I = 0, ct = 0, Ne = null, va = !1, Du = !1, pd = !1, Vl = 0, Dt = 0, Ba = 0, on = 0, _o = 0, ze = 0, gu = 0, Ni = null, pe = null, sr = !1, Jo = 0, l0 = 0, Co = 1 / 0, Ao = null, za = null, _t = 0, tl = null, vn = null, Sl = 0, fr = 0, rr = null, a0 = null, fu = null, ru = null, du = null, wi = 0, Pc = null;
  function Ae() {
    return (at & 2) !== 0 && I !== 0 ? I & -I : j.T !== null ? gd() : cv();
  }
  function n0() {
    if (ze === 0)
      if ((I & 536870912) === 0 || K) {
        var t = Nc;
        Nc <<= 1, (Nc & 3932160) === 0 && (Nc = 262144), ze = t;
      } else ze = 536870912;
    return t = Pt.current, t !== null && (t.flags |= 32), ze;
  }
  function yu(t, e) {
    if (e != null) {
      var l = t.stateNode, a = l.ref;
      a === null && (a = l.ref = z0(
        jl(t.memoizedProps, l)
      )), ru === null && (ru = []), ru.push(e.bind(null, a));
    }
  }
  function ye(t, e, l) {
    (t === rt && (ct === 2 || ct === 9) || t.cancelPendingCommit !== null) && (bu(t, 0), ga(
      t,
      I,
      ze,
      !1
    )), Gi(t, l), ((at & 2) === 0 || t !== rt) && (t === rt && ((at & 2) === 0 && (on |= l), Dt === 4 && ga(
      t,
      I,
      ze,
      !1
    )), Tl(t));
  }
  function u0(t, e, l) {
    if ((at & 6) !== 0) throw Error(N(327));
    var a = !l && (e & 127) === 0 && (e & t.expiredLanes) === 0 || ji(t, e), n = a ? xS(t, e) : sf(t, e, !0), u = a;
    do {
      if (n === 0) {
        Du && !a && ga(t, e, 0, !1);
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
              var c = t;
              n = Ni;
              var o = c.current.memoizedState.isDehydrated;
              if (o && (bu(c, i).flags |= 256), i = sf(
                c,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (pd && !o) {
                  c.errorRecoveryDisabledLanes |= u, on |= u, n = 4;
                  break t;
                }
                u = pe, pe = n, u !== null && (pe === null ? pe = u : pe.push.apply(
                  pe,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          bu(t, 0), ga(t, e, 0, !0);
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
              ga(
                a,
                e,
                ze,
                !va
              );
              break t;
            case 2:
              pe = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(N(329));
          }
          if ((e & 62914560) === e && (n = Jo + 300 - Oe(), 10 < n)) {
            if (ga(
              a,
              e,
              ze,
              !va
            ), Uo(a, 0, !0) !== 0) break t;
            Sl = e, a.timeoutHandle = bd(
              dp.bind(
                null,
                a,
                l,
                pe,
                Ao,
                sr,
                e,
                ze,
                on,
                gu,
                va,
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
            pe,
            Ao,
            sr,
            e,
            ze,
            on,
            gu,
            va,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    Tl(t);
  }
  function dp(t, e, l, a, n, u, i, c, o, s, f, v, d, h) {
    t.timeoutHandle = -1;
    var b = e.subtreeFlags, T = (u & 335544064) === u;
    if (v = null, (T || b & 8192 || (b & 16785408) === 16785408) && (v = {
      stylesheets: null,
      count: 0,
      imgCount: 0,
      imgBytes: 0,
      suspenseyImages: [],
      waitingForImages: !0,
      waitingForViewTransition: !1,
      unsuspend: vl
    }, Ee = null, Ig(
      e,
      u,
      v
    ), T && (b = v, T = t.containerInfo, T = (T.nodeType === 9 ? T : T.ownerDocument).__reactViewTransition, T != null && (b.count++, b.waitingForViewTransition = !0, b = Hi.bind(b), T.finished.then(b, b))), b = (u & 62914560) === u ? Jo - Oe() : (u & 4194048) === u ? l0 - Oe() : 0, b = xN(
      v,
      b
    ), b !== null)) {
      Sl = u, t.cancelPendingCommit = b(
        hp.bind(
          null,
          t,
          e,
          u,
          l,
          a,
          n,
          i,
          c,
          o,
          s,
          f,
          v,
          null,
          d,
          h
        )
      ), ga(t, u, i, !s);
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
      c,
      o,
      s,
      f,
      v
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
            if (!De(u(), n)) return !1;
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
  function ga(t, e, l, a) {
    e = lv(t, e), e &= ~_o, e &= ~on, t.suspendedLanes |= e, t.pingedLanes &= ~e, a && (t.warmLanes |= e), a = t.expirationTimes;
    for (var n = e; 0 < n; ) {
      var u = 31 - Ce(n), i = 1 << u;
      a[u] = -1, n &= ~i;
    }
    l !== 0 && nv(t, l, e);
  }
  function Wo() {
    return (at & 6) === 0 ? ($i(0, !1), !1) : !0;
  }
  function vd() {
    if (F !== null) {
      if (ct === 0)
        var t = F.return;
      else
        t = F, xl = Nn = null, Pr(t), cu = null, Ai = 0, t = F;
      for (; t !== null; )
        Bg(t.alternate, t), t = t.return;
      F = null;
    }
  }
  function bu(t, e) {
    var l = t.timeoutHandle;
    return l !== -1 && (t.timeoutHandle = -1, aN(l)), l = t.cancelPendingCommit, l !== null && (t.cancelPendingCommit = null, l()), Sl = 0, vd(), rt = t, F = l = ql(t.current, null), I = e, ct = 0, Ne = null, va = !1, Du = ji(t, e), pd = !1, gu = ze = _o = on = Ba = Dt = 0, pe = Ni = null, sr = !1, Vl = lv(t, e), Yo(), l;
  }
  function i0(t, e) {
    V = null, j.H = No, e === Cu || e === Xo ? (e = Lh(), ct = 3) : e === Vr ? (e = Lh(), ct = 4) : ct = e === cd ? 8 : e !== null && typeof e == "object" && typeof e.then == "function" ? 6 : 1, Ne = e, F === null && (Dt = 1, wo(
      t,
      Ye(e, t.current)
    ));
  }
  function c0() {
    var t = Pt.current;
    return t === null ? !0 : (I & 4194048) === I ? ae === null : (I & 62914560) === I || (I & 536870912) !== 0 ? t === ae : !1;
  }
  function o0() {
    var t = j.H;
    return j.H = No, t === null ? No : t;
  }
  function s0() {
    var t = j.A;
    return j.A = BS, t;
  }
  function Do() {
    Dt = 4, va || (I & 4194048) !== I && Pt.current !== null || (Du = !0), (Ba & 134217727) === 0 && (on & 134217727) === 0 || rt === null || ga(
      rt,
      I,
      ze,
      !1
    );
  }
  function sf(t, e, l) {
    var a = at;
    at |= 2;
    var n = o0(), u = s0();
    (rt !== t || I !== e) && (Ao = null, bu(t, e)), e = !1;
    var i = Dt;
    t: do
      try {
        if (ct !== 0 && F !== null) {
          var c = F, o = Ne;
          switch (ct) {
            case 8:
              vd(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              Pt.current === null && (e = !0);
              var s = ct;
              if (ct = 0, Ne = null, lu(t, c, o, s), l && Du) {
                i = 0;
                break t;
              }
              break;
            default:
              s = ct, ct = 0, Ne = null, lu(t, c, o, s);
          }
        }
        HS(), i = Dt;
        break;
      } catch (f) {
        i0(t, f);
      }
    while (!0);
    return e && t.shellSuspendCounter++, xl = Nn = null, at = a, j.H = n, j.A = u, F === null && (rt = null, I = 0, Yo()), i;
  }
  function HS() {
    for (; F !== null; ) f0(F);
  }
  function xS(t, e) {
    var l = at;
    at |= 2;
    var a = o0(), n = s0();
    rt !== t || I !== e ? (Ao = null, Co = Oe() + 500, bu(t, e)) : Du = ji(
      t,
      e
    );
    t: do
      try {
        if (ct !== 0 && F !== null) {
          e = F;
          var u = Ne;
          e: switch (ct) {
            case 1:
              ct = 0, Ne = null, lu(t, e, u, 1);
              break;
            case 2:
            case 9:
              if (qh(u)) {
                ct = 0, Ne = null, mp(e);
                break;
              }
              e = function() {
                ct !== 2 && ct !== 9 || rt !== t || (ct = 7), Tl(t);
              }, u.then(e, e);
              break t;
            case 3:
              ct = 7;
              break t;
            case 4:
              ct = 5;
              break t;
            case 7:
              qh(u) ? (ct = 0, Ne = null, mp(e)) : (ct = 0, Ne = null, lu(t, e, u, 7));
              break;
            case 5:
              var i = null;
              switch (F.tag) {
                case 26:
                  i = F.memoizedState;
                case 5:
                case 27:
                  var c = F;
                  if (i ? U0(i) : c.stateNode.complete) {
                    ct = 0, Ne = null;
                    var o = c.sibling;
                    if (o !== null) F = o;
                    else {
                      var s = c.return;
                      s !== null ? (F = s, Fo(s)) : F = null;
                    }
                    break e;
                  }
              }
              ct = 0, Ne = null, lu(t, e, u, 5);
              break;
            case 6:
              ct = 0, Ne = null, lu(t, e, u, 6);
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
    return xl = Nn = null, j.H = a, j.A = n, at = l, F !== null ? 0 : (rt = null, I = 0, Yo(), Dt);
  }
  function qS() {
    for (; F !== null && !eb(); )
      f0(F);
  }
  function f0(t) {
    var e = kg(t.alternate, t, Vl);
    t.memoizedProps = t.pendingProps, e === null ? Fo(t) : F = e;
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
          I
        );
        break;
      case 11:
        e = ep(
          l,
          e,
          e.pendingProps,
          e.type.render,
          e.ref,
          I
        );
        break;
      case 5:
        Pr(e);
        var a = e;
        a === Vt && (K ? (ho(a), a.tag === 5 && a.stateNode != null && (bt = a.stateNode)) : (ho(a), K = !0));
      default:
        Bg(l, e), e = F = Rv(e, Vl), e = kg(l, e, Vl);
    }
    t.memoizedProps = t.pendingProps, e === null ? Fo(t) : F = e;
  }
  function lu(t, e, l, a) {
    xl = Nn = null, Pr(e), cu = null, Ai = 0;
    var n = e.return;
    try {
      if (zS(
        t,
        n,
        e,
        l,
        I
      )) {
        Dt = 1, wo(
          t,
          Ye(l, t.current)
        ), F = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw F = n, u;
      Dt = 1, wo(
        t,
        Ye(l, t.current)
      ), F = null;
      return;
    }
    e.flags & 32768 ? (K || a === 1 ? t = !0 : Du || (I & 536870912) !== 0 ? t = !1 : (va = t = !0, (a === 2 || a === 9 || a === 3 || a === 6) && (a = Pt.current, a !== null && a.tag === 13 && (a.flags |= 16384))), r0(e, t)) : Fo(e);
  }
  function Fo(t) {
    var e = t;
    do {
      if ((e.flags & 32768) !== 0) {
        r0(
          e,
          va
        );
        return;
      }
      t = e.return;
      var l = AS(
        e.alternate,
        e,
        Vl
      );
      if (l !== null) {
        F = l;
        return;
      }
      if (e = e.sibling, e !== null) {
        F = e;
        return;
      }
      F = e = t;
    } while (e !== null);
    Dt === 0 && (Dt = 5);
  }
  function r0(t, e) {
    do {
      var l = DS(t.alternate, t);
      if (l !== null) {
        l.flags &= 32767, F = l;
        return;
      }
      if (l = t.return, l !== null && (l.flags |= 32768, l.subtreeFlags = 0, l.deletions = null), !e && (t = t.sibling, t !== null)) {
        F = t;
        return;
      }
      F = t = l;
    } while (t !== null);
    Dt = 6, F = null;
  }
  function hp(t, e, l, a, n, u, i, c, o, s, f, v) {
    t.cancelPendingCommit = null;
    do
      Io();
    while (_t !== 0);
    if ((at & 6) !== 0) throw Error(N(327));
    if (e !== null) {
      if (e === t.current) throw Error(N(177));
      t === rt && (F = rt = null, I = 0), vn = e, tl = t, Sl = l, rr = n, a0 = a, LS(
        t,
        e,
        l,
        i,
        c,
        o,
        v
      );
    }
  }
  function LS(t, e, l, a, n, u, i) {
    var c = e.lanes | e.childLanes;
    if (fr = c, c |= Lr, rb(
      t,
      l,
      c,
      a,
      n,
      u
    ), ru = null, (l & 335544064) === l ? (du = mS(t), a = 10262) : (du = null, a = 10256), (e.subtreeFlags & a) !== 0 || (e.flags & a) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, VS(oo, function() {
      return pr(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), zo = !1, a = (e.flags & 13878) !== 0, (e.subtreeFlags & 13878) !== 0 || a) {
      a = j.T, j.T = null, n = nt.p, nt.p = 2, u = at, at |= 4;
      try {
        MS(t, e, l);
      } finally {
        at = u, nt.p = n, j.T = a;
      }
    }
    _t = 1, zo ? fu = sN(
      i,
      t.containerInfo,
      du,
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
      var e = tl.onRecoverableError;
      e(t, { componentStack: null });
    }
  }
  function jS() {
    _t === 3 && (_t = 0, Wg(vn, tl), _t = 4);
  }
  function dr() {
    if (_t === 1) {
      _t = 0;
      var t = tl, e = vn, l = Sl, a = (e.flags & 13878) !== 0;
      if ((e.subtreeFlags & 13878) !== 0 || a) {
        a = j.T, j.T = null;
        var n = nt.p;
        nt.p = 2;
        var u = at;
        at |= 4;
        try {
          si = Oo = !1, $g(e, t, l), l = br;
          var i = Ov(t.containerInfo), c = l.focusedElem, o = l.selectionRange;
          if (i !== c && c && c.ownerDocument && zv(
            c.ownerDocument.documentElement,
            c
          )) {
            if (o !== null && qr(c)) {
              var s = o.start, f = o.end;
              if (f === void 0 && (f = s), "selectionStart" in c)
                c.selectionStart = s, c.selectionEnd = Math.min(
                  f,
                  c.value.length
                );
              else {
                var v = c.ownerDocument || document, d = v && v.defaultView || window;
                if (d.getSelection) {
                  var h = d.getSelection(), b = c.textContent.length, T = Math.min(o.start, b), B = o.end === void 0 ? T : Math.min(o.end, b);
                  !h.extend && T > B && (i = B, B = T, T = i);
                  var m = Dh(
                    c,
                    T
                  ), r = Dh(
                    c,
                    B
                  );
                  if (m && r && (h.rangeCount !== 1 || h.anchorNode !== m.node || h.anchorOffset !== m.offset || h.focusNode !== r.node || h.focusOffset !== r.offset)) {
                    var p = v.createRange();
                    p.setStart(m.node, m.offset), h.removeAllRanges(), T > B ? (h.addRange(p), h.extend(r.node, r.offset)) : (p.setEnd(r.node, r.offset), h.addRange(p));
                  }
                }
              }
            }
            for (v = [], h = c; h = h.parentNode; )
              h.nodeType === 1 && v.push({
                element: h,
                left: h.scrollLeft,
                top: h.scrollTop
              });
            for (typeof c.focus == "function" && c.focus(), c = 0; c < v.length; c++) {
              var y = v[c];
              y.element.scrollLeft = y.left, y.element.scrollTop = y.top;
            }
          }
          Eu = !!yr, br = yr = null;
        } finally {
          at = u, nt.p = n, j.T = a;
        }
      }
      t.current = e, _t = 2;
    }
  }
  function mr() {
    if (_t === 2) {
      _t = 0;
      var t = tl, e = vn, l = (e.flags & 8772) !== 0;
      if ((e.subtreeFlags & 8772) !== 0 || l) {
        l = j.T, j.T = null;
        var a = nt.p;
        nt.p = 2;
        var n = at;
        at |= 4;
        try {
          Gg(t, e.alternate, e);
        } finally {
          at = n, nt.p = a, j.T = l;
        }
      }
      _t = 3;
    }
  }
  function hr() {
    if (_t === 4 || _t === 3) {
      _t = 0;
      var t = fu;
      fu = null, lb();
      var e = tl, l = vn, a = Sl, n = a0, u = (a & 335544064) === a ? 10262 : 10256;
      if ((l.subtreeFlags & u) !== 0 || (l.flags & u) !== 0 ? _t = 5 : (_t = 0, vn = tl = null, d0(e, e.pendingLanes)), u = e.pendingLanes, u === 0 && (za = null), kr(a), l = l.stateNode, _e && typeof _e.onCommitFiberRoot == "function")
        try {
          _e.onCommitFiberRoot(
            Yi,
            l,
            void 0,
            (l.current.flags & 128) === 128
          );
        } catch {
        }
      if (n !== null) {
        l = j.T, u = nt.p, nt.p = 2, j.T = null;
        try {
          for (var i = e.onRecoverableError, c = 0; c < n.length; c++) {
            var o = n[c];
            i(o.value, {
              componentStack: o.stack
            });
          }
        } finally {
          j.T = l, nt.p = u;
        }
      }
      if (n = ru, i = du, du = null, n !== null && (ru = null, i === null && (i = []), t !== null))
        for (o = 0; o < n.length; o++)
          l = (0, n[o])(
            i
          ), l !== void 0 && t.finished.finally(l);
      (Sl & 3) !== 0 && Io(), Tl(e), u = e.pendingLanes, (a & 261930) !== 0 && (u & 42) !== 0 ? e === Pc ? wi++ : (wi = 0, Pc = e) : (wi = 0, Pc = null), $i(0, !1);
    }
  }
  function d0(t, e) {
    (t.pooledCacheLanes &= e) === 0 && (e = t.pooledCache, e != null && (t.pooledCache = null, Vi(e)));
  }
  function Io() {
    return fu !== null && (fu.skipTransition(), fu = null), dr(), mr(), hr(), pr();
  }
  function pr() {
    if (_t !== 5) return !1;
    var t = tl, e = fr;
    fr = 0;
    var l = kr(Sl), a = j.T, n = nt.p;
    try {
      nt.p = 32 > l ? 32 : l, j.T = null, l = rr, rr = null;
      var u = tl, i = Sl;
      if (_t = 0, vn = tl = null, Sl = 0, (at & 6) !== 0) throw Error(N(331));
      var c = at;
      if (at |= 4, t0(u.current), Fg(
        u,
        u.current,
        i,
        l
      ), at = c, $i(0, !1), _e && typeof _e.onPostCommitFiberRoot == "function")
        try {
          _e.onPostCommitFiberRoot(Yi, u);
        } catch {
        }
      return !0;
    } finally {
      nt.p = n, j.T = a, d0(t, e);
    }
  }
  function pp(t, e, l) {
    e = Ye(l, e), e = $f(t.stateNode, e, 2), t = wa(t, e, 2), t !== null && (Gi(t, 2), Tl(t));
  }
  function st(t, e, l) {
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
          if (typeof e.type.getDerivedStateFromError == "function" || typeof a.componentDidCatch == "function" && (za === null || !za.has(a))) {
            t = Ye(l, t), l = _g(2), a = wa(e, l, 2), a !== null && (Cg(
              l,
              a,
              e,
              t
            ), Gi(a, 2), Tl(a));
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
    a !== null && a.delete(e), t.pingedLanes |= t.suspendedLanes & l, t.warmLanes &= ~l, rt === t && (I & l) === l && ((Dt === 4 || Dt === 3 && (I & 62914560) === I && 300 > Oe() - Jo) && (at & 2) === 0 ? bu(t, 0) : _o |= l, gu === I && (gu = 0)), Tl(t);
  }
  function m0(t, e) {
    e === 0 && (e = av()), t = Sn(t, e), t !== null && (Gi(t, e), Tl(t));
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
  var Su = null, Qn = null, vr = !1, Mo = !1, rf = !1, ya = 0;
  function Tl(t) {
    t !== Qn && t.next === null && (Qn === null ? Su = Qn = t : Qn = Qn.next = t), Mo = !0, vr || (vr = !0, KS());
  }
  function $i(t, e) {
    if (!rf && Mo) {
      rf = !0;
      do
        for (var l = !1, a = Su; a !== null; ) {
          if (!e)
            if (t !== 0) {
              var n = a.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = a.suspendedLanes, c = a.pingedLanes;
                u = (1 << 31 - Ce(42 | t) + 1) - 1, u &= n & ~(i & ~c), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (l = !0, vp(a, u));
            } else
              u = I, u = Uo(
                a,
                a === rt ? u : 0,
                a.cancelPendingCommit !== null || a.timeoutHandle !== -1
              ), (u & 3) === 0 || ji(a, u) || (l = !0, vp(a, u));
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
    Mo = vr = !1;
    var t = 0;
    ya !== 0 && lN() && (t = ya);
    for (var e = Oe(), l = null, a = Su; a !== null; ) {
      var n = a.next, u = p0(a, e);
      u === 0 ? (a.next = null, l === null ? Su = n : l.next = n, n === null && (Qn = l)) : (l = a, (t !== 0 || (u & 3) !== 0) && (Mo = !0)), a = n;
    }
    _t !== 0 && _t !== 5 || $i(t, !1), ya !== 0 && (ya = 0);
  }
  function p0(t, e) {
    for (var l = t.suspendedLanes, a = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - Ce(u), c = 1 << i, o = n[i];
      o === -1 ? ((c & l) === 0 || (c & a) !== 0) && (n[i] = fb(c, e)) : o <= e && (t.expiredLanes |= c), u &= ~c;
    }
    if (e = rt, l = I, l = Uo(
      t,
      t === e ? l : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a = t.callbackNode, l === 0 || t === e && (ct === 2 || ct === 9) || t.cancelPendingCommit !== null)
      return a !== null && a !== null && Gs(a), t.callbackNode = null, t.callbackPriority = 0;
    if ((l & 3) === 0 || ji(t, l)) {
      if (e = l & -l, e === t.callbackPriority) return e;
      switch (a !== null && Gs(a), kr(l)) {
        case 2:
        case 8:
          l = tv;
          break;
        case 32:
          l = oo;
          break;
        case 268435456:
          l = ev;
          break;
        default:
          l = oo;
      }
      return a = v0.bind(null, t), l = Dr(l, a), t.callbackPriority = e, t.callbackNode = l, e;
    }
    return a !== null && a !== null && Gs(a), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function v0(t, e) {
    if (_t !== 0 && _t !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var l = t.callbackNode;
    if (Io() && t.callbackNode !== l)
      return null;
    var a = I;
    return a = Uo(
      t,
      t === rt ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a === 0 ? null : (u0(t, a, e), p0(t, Oe()), t.callbackNode != null && t.callbackNode === l ? v0.bind(null, t) : null);
  }
  function vp(t, e) {
    if (Io()) return null;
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
    if (ya === 0) {
      var t = dn;
      t === 0 && (t = Sc, Sc <<= 1, (Sc & 261888) === 0 && (Sc = 256)), ya = t;
    }
    return ya;
  }
  function gp(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : jc(t);
  }
  function $S(t, e, l, a, n) {
    if (e === "submit" && l && l.stateNode === n) {
      var u = gp(
        (n[Se] || null).action
      ), i = a.submitter;
      i && (e = (e = i[Se] || null) ? gp(e.formAction) : i.getAttribute("formAction"), e !== null && (u = e, i = null));
      var c = new xo(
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
                if (ya !== 0) {
                  var o = new FormData(n, i);
                  Zf(
                    l,
                    {
                      pending: !0,
                      data: o,
                      method: n.method,
                      action: u
                    },
                    null,
                    o
                  );
                }
              } else
                typeof u == "function" && (c.preventDefault(), o = new FormData(n, i), Zf(
                  l,
                  {
                    pending: !0,
                    data: o,
                    method: n.method,
                    action: u
                  },
                  u,
                  o
                ));
            },
            currentTarget: n
          }
        ]
      });
    }
  }
  for (Uc = 0; Uc < Uf.length; Uc++)
    Hc = Uf[Uc], yp = Hc.toLowerCase(), bp = Hc[0].toUpperCase() + Hc.slice(1), el(
      yp,
      "on" + bp
    );
  var Hc, yp, bp, Uc;
  el(Cv, "onAnimationEnd");
  el(Av, "onAnimationIteration");
  el(Dv, "onAnimationStart");
  el("dblclick", "onDoubleClick");
  el("focusin", "onFocus");
  el("focusout", "onBlur");
  el(uS, "onTransitionRun");
  el(iS, "onTransitionStart");
  el(cS, "onTransitionCancel");
  el(Mv, "onTransitionEnd");
  hu("onMouseEnter", ["mouseout", "mouseover"]);
  hu("onMouseLeave", ["mouseout", "mouseover"]);
  hu("onPointerEnter", ["pointerout", "pointerover"]);
  hu("onPointerLeave", ["pointerout", "pointerover"]);
  yn(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  yn(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  yn("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  yn(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  yn(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  yn(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var ki = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), JS = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(ki)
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
            var c = a[i], o = c.instance, s = c.currentTarget;
            if (c = c.listener, o !== u && n.isPropagationStopped())
              break t;
            u = c, n.currentTarget = s;
            try {
              u(n);
            } catch (f) {
              fo(f);
            }
            n.currentTarget = null, u = o;
          }
        else
          for (i = 0; i < a.length; i++) {
            if (c = a[i], o = c.instance, s = c.currentTarget, c = c.listener, o !== u && n.isPropagationStopped())
              break t;
            u = c, n.currentTarget = s;
            try {
              u(n);
            } catch (f) {
              fo(f);
            }
            n.currentTarget = null, u = o;
          }
      }
    }
  }
  function W(t, e) {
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
  var xc = "_reactListening" + Math.random().toString(36).slice(2);
  function yd(t) {
    if (!t[xc]) {
      t[xc] = !0, sv.forEach(function(l) {
        l !== "selectionchange" && (JS.has(l) || df(l, !1, t), df(l, !0, t));
      });
      var e = t.nodeType === 9 ? t : t.ownerDocument;
      e === null || e[xc] || (e[xc] = !0, df("selectionchange", !1, e));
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
          var c = a.stateNode.containerInfo;
          if (c === n) break;
          if (i === 4)
            for (i = a.return; i !== null; ) {
              var o = i.tag;
              if ((o === 3 || o === 4) && i.stateNode.containerInfo === n)
                return;
              i = i.return;
            }
          for (; c !== null; ) {
            if (i = en(c), i === null) return;
            if (o = i.tag, o === 5 || o === 6 || o === 26 || o === 27) {
              a = u = i;
              continue t;
            }
            c = c.parentNode;
          }
        }
        a = a.return;
      }
    gv(function() {
      var s = u, f = Rr(l), v = [];
      t: {
        var d = kv.get(t);
        if (d !== void 0) {
          var h = xo, b = t;
          switch (t) {
            case "keypress":
              if (Xc(l) === 0) break t;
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
          var T = (e & 4) !== 0, B = !T && (t === "scroll" || t === "scrollend"), m = T ? d !== null ? d + "Capture" : null : d;
          T = [];
          for (var r = s, p; r !== null; ) {
            var y = r;
            if (p = y.stateNode, y = y.tag, y !== 5 && y !== 26 && y !== 27 || p === null || m === null || (y = Ei(r, m), y != null && T.push(
              Bi(r, y, p)
            )), B) break;
            r = r.return;
          }
          0 < T.length && (d = new h(
            d,
            b,
            null,
            l,
            f
          ), v.push({ event: d, listeners: T }));
        }
      }
      if ((e & 7) === 0) {
        t: {
          if (h = t === "mouseover" || t === "pointerover", d = t === "mouseout" || t === "pointerout", h && l !== Df && (b = l.relatedTarget || l.fromElement) && (en(b) || b[Ou]))
            break t;
          (d || h) && (b = f.window === f ? f : (h = f.ownerDocument) ? h.defaultView || h.parentWindow : window, d ? (h = l.relatedTarget || l.toElement, d = s, h = h ? en(h) : null, h !== null && (B = Li(h), T = h.tag, h !== B || T !== 5 && T !== 27 && T !== 6) && (h = null)) : (d = null, h = s), d !== h && (T = Nh, y = "onMouseLeave", m = "onMouseEnter", r = "mouse", (t === "pointerout" || t === "pointerover") && (T = Th, y = "onPointerLeave", m = "onPointerEnter", r = "pointer"), B = d == null ? b : ci(d), p = h == null ? b : ci(h), b = new T(
            y,
            r + "leave",
            d,
            l,
            f
          ), b.target = B, b.relatedTarget = p, y = null, en(f) === s && (T = new T(
            m,
            r + "enter",
            h,
            l,
            f
          ), T.target = p, T.relatedTarget = B, y = T), B = y, T = d && h ? yf(
            d,
            h,
            WS
          ) : null, d !== null && Sp(
            v,
            b,
            d,
            T,
            !1
          ), h !== null && B !== null && Sp(
            v,
            B,
            h,
            T,
            !0
          )));
        }
        t: {
          if (d = s ? ci(s) : window, h = d.nodeName && d.nodeName.toLowerCase(), h === "select" || h === "input" && d.type === "file")
            var z = _h;
          else if (Oh(d))
            if (Tv)
              z = lS;
            else {
              z = tS;
              var R = Pb;
            }
          else
            h = d.nodeName, !h || h.toLowerCase() !== "input" || d.type !== "checkbox" && d.type !== "radio" ? s && Br(s.elementType) && (z = _h) : z = eS;
          if (z && (z = z(t, s))) {
            wv(
              v,
              z,
              l,
              f
            );
            break t;
          }
          R && R(t, d, s);
        }
        switch (R = s ? ci(s) : window, t) {
          case "focusin":
            (Oh(R) || R.contentEditable === "true") && (Wn = R, Bf = s, di = null);
            break;
          case "focusout":
            di = Bf = Wn = null;
            break;
          case "mousedown":
            Rf = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            Rf = !1, Mh(v, l, f);
            break;
          case "selectionchange":
            if (nS) break;
          case "keydown":
          case "keyup":
            Mh(v, l, f);
        }
        var k;
        if (xr)
          t: {
            switch (t) {
              case "compositionstart":
                var C = "onCompositionStart";
                break t;
              case "compositionend":
                C = "onCompositionEnd";
                break t;
              case "compositionupdate":
                C = "onCompositionUpdate";
                break t;
            }
            C = void 0;
          }
        else
          Jn ? Sv(t, l) && (C = "onCompositionEnd") : t === "keydown" && l.keyCode === 229 && (C = "onCompositionStart");
        C && (bv && l.locale !== "ko" && (Jn || C !== "onCompositionStart" ? C === "onCompositionEnd" && Jn && (k = yv()) : (ha = f, Ur = "value" in ha ? ha.value : ha.textContent, Jn = !0)), R = ko(s, C), 0 < R.length && (C = new wh(
          C,
          t,
          null,
          l,
          f
        ), v.push({ event: C, listeners: R }), k ? C.data = k : (k = Nv(l), k !== null && (C.data = k)))), (k = $b ? Jb(t, l) : Wb(t, l)) && (C = ko(s, "onBeforeInput"), 0 < C.length && (R = new wh(
          "onBeforeInput",
          "beforeinput",
          null,
          l,
          f
        ), v.push({
          event: R,
          listeners: C
        }), R.data = k)), $S(
          v,
          t,
          s,
          l,
          f
        );
      }
      g0(v, e);
    });
  }
  function Bi(t, e, l) {
    return {
      instance: t,
      listener: e,
      currentTarget: l
    };
  }
  function ko(t, e) {
    for (var l = e + "Capture", a = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = Ei(t, l), n != null && a.unshift(
        Bi(t, n, u)
      ), n = Ei(t, e), n != null && a.push(
        Bi(t, n, u)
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
      var c = l, o = c.alternate, s = c.stateNode;
      if (c = c.tag, o !== null && o === a) break;
      c !== 5 && c !== 26 && c !== 27 || s === null || (o = s, n ? (s = Ei(l, u), s != null && i.unshift(
        Bi(l, s, o)
      )) : n || (s = Ei(l, u), s != null && i.push(
        Bi(l, s, o)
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
          e === "body" || e === "textarea" && a === "" || pu(t, a);
        else if (typeof a == "number" || typeof a == "bigint")
          e !== "body" && pu(t, "" + a);
        else return;
        break;
      case "className":
        Tc(t, "class", a);
        break;
      case "tabIndex":
        Tc(t, "tabindex", a);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        Tc(t, l, a);
        break;
      case "style":
        vv(t, a, u);
        return;
      case "data":
        if (e !== "object") {
          Tc(t, "data", a);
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
        a = jc(a), t.setAttribute(l, a);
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
        a = jc(a), t.setAttribute(l, a);
        break;
      case "onClick":
        a != null && (t.onclick = vl);
        return;
      case "onScroll":
        a != null && W("scroll", t);
        return;
      case "onScrollEnd":
        a != null && W("scrollend", t);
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
        l = jc(a), t.setAttributeNS(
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
        W("beforetoggle", t), W("toggle", t), Yc(t, "popover", a);
        break;
      case "xlinkActuate":
        Rl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          a
        );
        break;
      case "xlinkArcrole":
        Rl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          a
        );
        break;
      case "xlinkRole":
        Rl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          a
        );
        break;
      case "xlinkShow":
        Rl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          a
        );
        break;
      case "xlinkTitle":
        Rl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          a
        );
        break;
      case "xlinkType":
        Rl(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          a
        );
        break;
      case "xmlBase":
        Rl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          a
        );
        break;
      case "xmlLang":
        Rl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          a
        );
        break;
      case "xmlSpace":
        Rl(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          a
        );
        break;
      case "is":
        Yc(t, "is", a);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < l.length) || l[0] !== "o" && l[0] !== "O" || l[1] !== "n" && l[1] !== "N")
          l = bb.get(l) || l, Yc(t, l, a);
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
        if (typeof a == "string") pu(t, a);
        else if (typeof a == "number" || typeof a == "bigint")
          pu(t, "" + a);
        else return;
        break;
      case "onScroll":
        a != null && W("scroll", t);
        return;
      case "onScrollEnd":
        a != null && W("scrollend", t);
        return;
      case "onClick":
        a != null && (t.onclick = vl);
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
            if (l[0] === "o" && l[1] === "n" && (n = l.endsWith("Capture"), u = l.slice(2, n ? l.length - 7 : void 0), e = t[Se] || null, e = e != null ? e[l] : null, typeof e == "function" && t.removeEventListener(u, e, n), typeof a == "function")) {
              typeof e != "function" && e !== null && (l in t ? t[l] = null : t.hasAttribute(l) && t.removeAttribute(l)), t.addEventListener(u, a, n);
              break t;
            }
            lt = !0, l in t ? t[l] = a : a === !0 ? t.setAttribute(l, "") : Yc(t, l, a);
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
        W("error", t), W("load", t);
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
        W("invalid", t);
        var c = u = i = n = null, o = null, s = null;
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
                  o = f;
                  break;
                case "defaultChecked":
                  s = f;
                  break;
                case "value":
                  u = f;
                  break;
                case "defaultValue":
                  c = f;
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
          c,
          o,
          s,
          i,
          n,
          !1
        );
        return;
      case "select":
        W("invalid", t), a = i = u = null;
        for (n in l)
          if (l.hasOwnProperty(n) && (c = l[n], c != null))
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
                ot(t, e, n, c, l, null);
            }
        e = u, l = i, t.multiple = !!a, e != null ? nu(t, !!a, e, !1) : l != null && nu(t, !!a, l, !0);
        return;
      case "textarea":
        W("invalid", t), u = n = a = null;
        for (i in l)
          if (l.hasOwnProperty(i) && (c = l[i], c != null))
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
                if (c != null) throw Error(N(91));
                break;
              default:
                ot(t, e, i, c, l, null);
            }
        pv(t, a, n, u);
        return;
      case "option":
        for (o in l)
          l.hasOwnProperty(o) && (a = l[o], a != null) && (o === "selected" ? t.selected = a && typeof a != "function" && typeof a != "symbol" : ot(t, e, o, a, l, null));
        return;
      case "dialog":
        W("beforetoggle", t), W("toggle", t), W("cancel", t), W("close", t);
        break;
      case "iframe":
      case "object":
        W("load", t);
        break;
      case "video":
      case "audio":
        for (a = 0; a < ki.length; a++)
          W(ki[a], t);
        break;
      case "image":
        W("error", t), W("load", t);
        break;
      case "details":
        W("toggle", t);
        break;
      case "embed":
      case "source":
      case "link":
        W("error", t), W("load", t);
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
    for (c in l)
      l.hasOwnProperty(c) && (a = l[c], a != null && ot(t, e, c, a, l, null));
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
        var n = null, u = null, i = null, c = null, o = null, s = null, f = null;
        for (h in l) {
          var v = l[h];
          if (l.hasOwnProperty(h) && v != null)
            switch (h) {
              case "checked":
                break;
              case "value":
                break;
              case "defaultValue":
                o = v;
              default:
                a.hasOwnProperty(h) || ot(t, e, h, null, a, v);
            }
        }
        for (var d in a) {
          var h = a[d];
          if (v = l[d], a.hasOwnProperty(d) && (h != null || v != null))
            switch (d) {
              case "type":
                h !== v && (lt = !0), u = h;
                break;
              case "name":
                h !== v && (lt = !0), n = h;
                break;
              case "checked":
                h !== v && (lt = !0), s = h;
                break;
              case "defaultChecked":
                h !== v && (lt = !0), f = h;
                break;
              case "value":
                h !== v && (lt = !0), i = h;
                break;
              case "defaultValue":
                h !== v && (lt = !0), c = h;
                break;
              case "children":
              case "dangerouslySetInnerHTML":
                if (h != null)
                  throw Error(N(137, e));
                break;
              default:
                h !== v && ot(
                  t,
                  e,
                  d,
                  h,
                  a,
                  v
                );
            }
        }
        Af(
          t,
          i,
          c,
          o,
          s,
          f,
          u,
          n
        );
        return;
      case "select":
        h = i = c = d = null;
        for (u in l)
          if (o = l[u], l.hasOwnProperty(u) && o != null)
            switch (u) {
              case "value":
                break;
              case "multiple":
                h = o;
              default:
                a.hasOwnProperty(u) || ot(
                  t,
                  e,
                  u,
                  null,
                  a,
                  o
                );
            }
        for (n in a)
          if (u = a[n], o = l[n], a.hasOwnProperty(n) && (u != null || o != null))
            switch (n) {
              case "value":
                u !== o && (lt = !0), d = u;
                break;
              case "defaultValue":
                u !== o && (lt = !0), c = u;
                break;
              case "multiple":
                u !== o && (lt = !0), i = u;
              default:
                u !== o && ot(
                  t,
                  e,
                  n,
                  u,
                  a,
                  o
                );
            }
        e = c, l = i, a = h, d != null ? nu(t, !!l, d, !1) : !!a != !!l && (e != null ? nu(t, !!l, e, !0) : nu(t, !!l, l ? [] : "", !1));
        return;
      case "textarea":
        h = d = null;
        for (c in l)
          if (n = l[c], l.hasOwnProperty(c) && n != null && !a.hasOwnProperty(c))
            switch (c) {
              case "value":
                break;
              case "children":
                break;
              default:
                ot(t, e, c, null, a, n);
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
        for (o in a)
          d = a[o], h = l[o], a.hasOwnProperty(o) && d !== h && (d != null || h != null) && (o === "selected" ? (d !== h && (lt = !0), t.selected = d && typeof d != "function" && typeof d != "symbol") : ot(
            t,
            e,
            o,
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
        for (var T in l)
          d = l[T], l.hasOwnProperty(T) && d != null && !a.hasOwnProperty(T) && ot(t, e, T, null, a, d);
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
          for (var B in l)
            d = l[B], l.hasOwnProperty(B) && d !== void 0 && !a.hasOwnProperty(B) && gr(
              t,
              e,
              B,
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
    for (v in a)
      d = a[v], h = l[v], !a.hasOwnProperty(v) || d === h || d == null && h == null || ot(t, e, v, d, a, h);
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
        var n = l[a], u = n.transferSize, i = n.initiatorType, c = n.duration;
        if (u && c && wp(i)) {
          for (i = 0, c = n.responseEnd, a += 1; a < l.length; a++) {
            var o = l[a], s = o.startTime;
            if (s > c) break;
            var f = o.transferSize, v = o.initiatorType;
            f && wp(v) && (o = o.responseEnd, i += f * (o < c ? 1 : (c - s) / (o - s)));
          }
          if (--a, e += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return e / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var yr = null, br = null;
  function Ri(t) {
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
    return l = Ri(
      l
    ).createElement(t), l[$t] = a, l[Se] = e, It(l, t, e), Qt(l), l;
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
  function Ua(t) {
    return t === "head";
  }
  function Op(t, e) {
    var l = e, a = 0;
    do {
      var n = l.nextSibling;
      if (t.removeChild(l), n && n.nodeType === 8)
        if (l = n.data, l === "/$" || l === "/&") {
          if (a === 0) {
            t.removeChild(n), zu(e);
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
            var i = u.nextSibling, c = u.nodeName;
            u[Xi] || c === "SCRIPT" || c === "STYLE" || c === "LINK" && u.rel.toLowerCase() === "stylesheet" || l.removeChild(u), u = i;
          }
        } else
          l === "body" && vf(t.ownerDocument.body);
      l = n;
    } while (l);
    zu(e);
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
  function cN(t) {
    return t.documentElement.clientHeight;
  }
  function oN(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function sN(t, e, l, a, n, u, i, c, o) {
    var s = e.nodeType === 9 ? e : e.ownerDocument;
    try {
      var f = s.startViewTransition({
        update: function() {
          var d = s.defaultView, h = d.navigation && d.navigation.transition, b = s.fonts.status;
          a();
          var T = [];
          if (b === "loaded" && (cN(s), s.fonts.status === "loading" && T.push(s.fonts.ready)), b = T.length, t !== null)
            for (var B = t.suspenseyImages, m = 0, r = 0; r < B.length; r++) {
              var p = B[r];
              if (!p.complete) {
                var y = p.getBoundingClientRect();
                if (0 < y.bottom && 0 < y.right && y.top < d.innerHeight && y.left < d.innerWidth) {
                  if (m += H0(p), m > lo) {
                    T.length = b;
                    break;
                  }
                  p = new Promise(
                    oN.bind(p)
                  ), T.push(p);
                }
              }
            }
          if (0 < T.length)
            return d = Promise.race([
              Promise.all(T),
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
      var v = [];
      return f.ready.then(
        function() {
          for (var d = s.documentElement.getAnimations({
            subtree: !0
          }), h = 0; h < d.length; h++) {
            var b = d[h], T = b.effect, B = T.pseudoElement;
            if (B != null && B.startsWith("::view-transition")) {
              v.push(b), b = T.getKeyframes();
              for (var m = B = void 0, r = !0, p = 0; p < b.length; p++) {
                var y = b[p], z = y.width;
                if (B === void 0) B = z;
                else if (B !== z) {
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
              r && B !== void 0 && m !== void 0 && (T.setKeyframes(b), r = getComputedStyle(
                T.target,
                T.pseudoElement
              ), r.width !== B || r.height !== m) && (r = b[0], r.width = B, r.height = m, r = b[b.length - 1], r.width = B, r.height = m, T.setKeyframes(b));
            }
          }
          i();
        },
        function(d) {
          s.__reactViewTransition === f && (s.__reactViewTransition = null);
          try {
            typeof d == "object" && d !== null && d.name === "InvalidStateError" && (d.message === "View transition was skipped because document visibility state is hidden." || d.message === "Skipping view transition because document visibility state has become hidden." || d.message === "Skipping view transition because viewport size changed." || d.message === "Transition was aborted because of invalid state") && (d = null), d !== null && o(d);
          } finally {
            a(), n(), i();
          }
        }
      ), f.finished.finally(function() {
        for (var d = 0; d < v.length; d++)
          v[d].cancel();
        s.__reactViewTransition === f && (s.__reactViewTransition = null), c();
      }), f;
    } catch {
      return a(), n(), i(), null;
    }
  }
  function ln(t, e) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + e + ")";
  }
  ln.prototype.animate = function(t, e) {
    return e = typeof e == "number" ? { duration: e } : dt({}, e), e.pseudoElement = this._selector, this._scope.animate(t, e);
  };
  ln.prototype.getAnimations = function() {
    for (var t = this._scope, e = this._selector, l = t.getAnimations({ subtree: !0 }), a = [], n = 0; n < l.length; n++) {
      var u = l[n].effect;
      u !== null && u.target === t && u.pseudoElement === e && a.push(l[n]);
    }
    return a;
  };
  ln.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function z0(t) {
    return {
      name: t,
      group: new ln("group", t),
      imagePair: new ln("image-pair", t),
      old: new ln("old", t),
      new: new ln("new", t)
    };
  }
  function Me(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  Me.prototype.addEventListener = function(t, e, l) {
    var a = null, n = null;
    if (!(l != null && typeof l != "boolean" && (a = l.signal || null, a !== null && a.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (O0(u, t, e, l) === -1) {
        var i = this, c = e;
        l != null && typeof l != "boolean" && l.once === !0 && (c = function(o) {
          i.removeEventListener(
            t,
            e,
            l
          ), typeof e == "function" ? e.call(this, o) : e.handleEvent(o);
        }), a !== null && (n = i.removeEventListener.bind(
          i,
          t,
          e,
          l
        ), a.addEventListener("abort", n, { once: !0 }), n = a.removeEventListener.bind(a, "abort", n)), a = Nu(l), u.push({
          type: t,
          listener: e,
          optionsOrUseCapture: l,
          attachedListener: c,
          cleanup: n
        }), be(
          this._fragmentFiber.child,
          !1,
          fN,
          t,
          c,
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
  Me.prototype.removeEventListener = function(t, e, l) {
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
      n = Nu(n.optionsOrUseCapture), be(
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
  function Nu(t) {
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
  Me.prototype.dispatchEvent = function(t) {
    var e = gn(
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
            Nu(u.optionsOrUseCapture)
          );
        }
      if (e.appendChild(a), t = a.dispatchEvent(t), l)
        for (n = 0; n < l.length; n++)
          u = l[n], a.removeEventListener(
            u.type,
            u.attachedListener,
            Nu(u.optionsOrUseCapture)
          );
      return e.removeChild(a), t;
    }
    return e.dispatchEvent(t);
  };
  Me.prototype.focus = function(t) {
    be(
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
  Me.prototype.focusLast = function(t) {
    var e = [];
    be(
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
  Me.prototype.blur = function() {
    var t = gn(
      this._fragmentFiber
    );
    t !== null && (t = qt(t), t = Ri(t).activeElement, t !== null && be(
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
  Me.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), be(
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
  Me.prototype.unobserveUsing = function(t) {
    var e = this._observers;
    if (e !== null && e.has(t)) {
      e.delete(t), be(
        this._fragmentFiber.child,
        !1,
        hN,
        t,
        void 0,
        void 0
      );
      for (var l = e = 0; l < Pe.length; l++) {
        var a = Pe[l];
        a.fragmentInstance === this && a.observer === t ? t.unobserve(a.instance) : Pe[e++] = a;
      }
      Pe.length = e;
    }
  };
  function hN(t, e) {
    return t.tag === 6 || (t = qt(t), e.unobserve(t)), !1;
  }
  var Pe = [], pf = !1;
  function pN(t, e, l) {
    Pe.push({
      fragmentInstance: t,
      observer: e,
      instance: l
    }), pf || (pf = !0, EN(function() {
      pf = !1;
      var a = Pe;
      Pe = [];
      for (var n = 0; n < a.length; n++) {
        var u = a[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  Me.prototype.getClientRects = function() {
    var t = [];
    return be(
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
  Me.prototype.getRootNode = function(t) {
    var e = gn(
      this._fragmentFiber
    );
    return e === null ? this : qt(e).getRootNode(t);
  };
  Me.prototype.compareDocumentPosition = function(t) {
    var e = gn(
      this._fragmentFiber
    );
    if (e === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var l = [];
    be(
      this._fragmentFiber.child,
      !1,
      Sd,
      l,
      void 0,
      void 0
    );
    var a = qt(e);
    if (l.length === 0) {
      if (l = a, ch(this._fragmentFiber)) {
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
    var u = ch(this._fragmentFiber) ? e.parentElement : a;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    a = u.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = e.compareDocumentPosition(t), c = n.compareDocumentPosition(t), o = i & Node.DOCUMENT_POSITION_CONTAINED_BY || c & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return c = a && u && i & Node.DOCUMENT_POSITION_FOLLOWING && c & Node.DOCUMENT_POSITION_PRECEDING, e = a && e === t || u && n === t || o || c ? Node.DOCUMENT_POSITION_CONTAINED_BY : !a && e === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, e & Node.DOCUMENT_POSITION_DISCONNECTED || e & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || gN(
      e,
      this._fragmentFiber,
      l[0],
      l[l.length - 1],
      t
    ) ? e : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function gN(t, e, l, a, n) {
    var u = en(n);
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
        for (u = e, e = gn(e); u !== null; ) {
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
      oh
    ), e === null ? e = !1 : (be(
      e,
      !0,
      K1,
      u,
      l
    ), u = Vn, Vn = null, e = u !== null)), e) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((e = !!u) && !(e = u === a) && (e = yf(
      a,
      u,
      oh
    ), e === null ? e = !1 : (be(
      e,
      !0,
      $1,
      u,
      a
    ), u = Vn, gf = Vn = null, e = u !== null)), e) : !1;
  }
  function Ap(t, e) {
    var l = t.ownerDocument.createRange();
    l.selectNodeContents(t), t = l.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      e ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  Me.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(N(566));
    var e = [];
    be(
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
      if (a = l ? a[1] || a[0] || gn(this._fragmentFiber) : a[0] || a[1], a === null) return;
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
          Nu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (l = e._observers, l !== null && l.forEach(function(u) {
      for (var i = 0, c = 0; c < Pe.length; c++) {
        var o = Pe[c];
        (o.fragmentInstance !== e || o.observer !== u || o.instance !== t) && (Pe[i++] = o);
      }
      Pe.length = i, u.observe(t);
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
          Nu(n.optionsOrUseCapture)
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
          wr(l), Ho(l);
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
        if (!t[Xi])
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
      if (t = Ge(t.nextSibling), t === null) break;
    }
    return null;
  }
  function NN(t, e, l) {
    if (e === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !l || (t = Ge(t.nextSibling), t === null)) return null;
    return t;
  }
  function D0(t, e) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = Ge(t.nextSibling), t === null)) return null;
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
  function Ge(t) {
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
            return Ge(t.nextSibling);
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
    switch (e = Ri(l), t) {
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
    l.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === vl && (t.onclick = null), Ho(t);
  }
  function vf(t) {
    for (var e = t.attributes; e.length; )
      t.removeAttributeNode(e[0]);
    Ho(t);
  }
  var Xe = /* @__PURE__ */ new Map(), kp = /* @__PURE__ */ new Set();
  function Ui(t) {
    if (typeof t.getRootNode == "function") {
      var e = t.getRootNode();
      if (e.nodeType === 9 || e.nodeType === 11) return e;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var $l = nt.d;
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
    var t = $l.f(), e = Wo();
    return t || e;
  }
  function ON(t) {
    var e = _u(t);
    e !== null && e.tag === 5 && e.type === "form" ? vg(e) : $l.r(t);
  }
  var Mu = typeof document > "u" ? null : document;
  function B0(t, e, l) {
    var a = Mu;
    if (a && typeof e == "string" && e) {
      var n = Le(e);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof l == "string" && (n += '[crossorigin="' + l + '"]'), kp.has(n) || (kp.add(n), t = { rel: t, crossOrigin: l, href: e }, a.querySelector(n) === null && (e = a.createElement("link"), It(e, "link", t), Qt(e), a.head.appendChild(e)));
    }
  }
  function _N(t) {
    $l.D(t), B0("dns-prefetch", t, null);
  }
  function CN(t, e) {
    $l.C(t, e), B0("preconnect", t, e);
  }
  function AN(t, e, l) {
    $l.L(t, e, l);
    var a = Mu;
    if (a && t && e) {
      var n = 'link[rel="preload"][as="' + Le(e) + '"]';
      e === "image" && l && l.imageSrcSet ? (n += '[imagesrcset="' + Le(
        l.imageSrcSet
      ) + '"]', typeof l.imageSizes == "string" && (n += '[imagesizes="' + Le(
        l.imageSizes
      ) + '"]')) : n += '[href="' + Le(t) + '"]';
      var u = n;
      switch (e) {
        case "style":
          u = wu(t);
          break;
        case "script":
          u = ku(t);
      }
      if (!(Xe.has(u) || (t = dt(
        {
          rel: "preload",
          href: e === "image" && l && l.imageSrcSet ? void 0 : t,
          as: e
        },
        l
      ), Xe.set(u, t), a.querySelector(n) !== null || e === "style" && a.querySelector(Ji(u)) || e === "script" && a.querySelector(Wi(u))))) {
        var i = a.createElement("link");
        It(i, "link", t), e === "style" && (i[so] = !0, i.onload = i.onerror = function() {
          ov(i);
        }), Qt(i), a.head.appendChild(i);
      }
    }
  }
  function DN(t, e) {
    $l.m(t, e);
    var l = Mu;
    if (l && t) {
      var a = e && typeof e.as == "string" ? e.as : "script", n = 'link[rel="modulepreload"][as="' + Le(a) + '"][href="' + Le(t) + '"]', u = n;
      switch (a) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = ku(t);
      }
      if (!Xe.has(u) && (t = dt({ rel: "modulepreload", href: t }, e), Xe.set(u, t), l.querySelector(n) === null)) {
        switch (a) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (l.querySelector(Wi(u)))
              return;
        }
        a = l.createElement("link"), It(a, "link", t), Qt(a), l.head.appendChild(a);
      }
    }
  }
  function MN(t, e, l) {
    $l.S(t, e, l);
    var a = Mu;
    if (a && t) {
      var n = au(a).hoistableStyles, u = wu(t);
      e = e || "default";
      var i = n.get(u);
      if (!i) {
        var c = { loading: 0, preload: null };
        if (i = a.querySelector(
          Ji(u)
        ))
          c.loading = 5;
        else {
          t = dt(
            { rel: "stylesheet", href: t, "data-precedence": e },
            l
          ), (l = Xe.get(u)) && wd(t, l);
          var o = i = a.createElement("link");
          Qt(o), It(o, "link", t), o._p = new Promise(function(s, f) {
            o.onload = s, o.onerror = f;
          }), o.addEventListener("load", function() {
            c.loading |= 1;
          }), o.addEventListener("error", function() {
            c.loading |= 2;
          }), c.loading |= 4, to(i, e, a);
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
  function kN(t, e) {
    $l.X(t, e);
    var l = Mu;
    if (l && t) {
      var a = au(l).hoistableScripts, n = ku(t), u = a.get(n);
      u || (u = l.querySelector(Wi(n)), u || (t = dt({ src: t, async: !0 }, e), (e = Xe.get(n)) && Td(t, e), u = l.createElement("script"), Qt(u), It(u, "link", t), l.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function BN(t, e) {
    $l.M(t, e);
    var l = Mu;
    if (l && t) {
      var a = au(l).hoistableScripts, n = ku(t), u = a.get(n);
      u || (u = l.querySelector(Wi(n)), u || (t = dt({ src: t, async: !0, type: "module" }, e), (e = Xe.get(n)) && Td(t, e), u = l.createElement("script"), Qt(u), It(u, "link", t), l.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function Bp(t, e, l, a) {
    var n = (n = ba.current) ? Ui(n) : null;
    if (!n) throw Error(N(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof l.precedence == "string" && typeof l.href == "string" ? (l = wu(l.href), e = au(
          n
        ).hoistableStyles, a = e.get(l), a || (a = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, e.set(l, a)), a) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (l.rel === "stylesheet" && typeof l.href == "string" && typeof l.precedence == "string") {
          t = wu(l.href);
          var u = au(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            Ji(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = Xe.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: l.href,
            crossOrigin: l.crossOrigin,
            integrity: l.integrity,
            media: l.media,
            hrefLang: l.hrefLang,
            referrerPolicy: l.referrerPolicy
          }, Xe.set(t, u)), RN(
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
        return e = l.async, l = l.src, typeof l == "string" && e && typeof e != "function" && typeof e != "symbol" ? (l = ku(l), e = au(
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
  function wu(t) {
    return 'href="' + Le(t) + '"';
  }
  function Ji(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function R0(t) {
    return dt({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function RN(t, e, l, a) {
    if (e = t.querySelector(
      'link[rel="preload"][as="style"][' + e + "]"
    )) {
      if (e[so] !== !0) {
        a.loading = 1;
        return;
      }
    } else
      e = t.createElement("link"), e[so] = !0, e.onload = e.onerror = ov.bind(null, e), It(e, "link", l), Qt(e), t.head.appendChild(e);
    a.preload = e, e.addEventListener("load", function() {
      return a.loading |= 1;
    }), e.addEventListener("error", function() {
      return a.loading |= 2;
    });
  }
  function ku(t) {
    return '[src="' + Le(t) + '"]';
  }
  function Wi(t) {
    return "script[async]" + t;
  }
  function Rp(t, e, l) {
    if (e.count++, e.instance === null)
      switch (e.type) {
        case "style":
          var a = t.querySelector(
            'style[data-href~="' + Le(l.href) + '"]'
          );
          if (a)
            return e.instance = a, Qt(a), a;
          var n = dt({}, l, {
            "data-href": l.href,
            "data-precedence": l.precedence,
            href: null,
            precedence: null
          });
          return a = (t.ownerDocument || t).createElement(
            "style"
          ), Qt(a), It(a, "style", n), to(a, l.precedence, t), e.instance = a;
        case "stylesheet":
          n = wu(l.href);
          var u = t.querySelector(
            Ji(n)
          );
          if (u)
            return e.state.loading |= 4, e.instance = u, Qt(u), u;
          a = R0(l), (n = Xe.get(n)) && wd(a, n), u = (t.ownerDocument || t).createElement("link"), Qt(u);
          var i = u;
          return i._p = new Promise(function(c, o) {
            i.onload = c, i.onerror = o;
          }), It(u, "link", a), e.state.loading |= 4, to(u, l.precedence, t), e.instance = u;
        case "script":
          return u = ku(l.src), (n = t.querySelector(
            Wi(u)
          )) ? (e.instance = n, Qt(n), n) : (a = l, (n = Xe.get(u)) && (a = dt({}, l), Td(a, n)), t = t.ownerDocument || t, n = t.createElement("script"), Qt(n), It(n, "link", a), t.head.appendChild(n), e.instance = n);
        case "void":
          return null;
        default:
          throw Error(N(443, e.type));
      }
    else
      e.type === "stylesheet" && (e.state.loading & 4) === 0 && (a = e.instance, e.state.loading |= 4, to(a, l.precedence, t));
    return e.instance;
  }
  function to(t, e, l) {
    for (var a = l.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = a.length ? a[a.length - 1] : null, u = n, i = 0; i < a.length; i++) {
      var c = a[i];
      if (c.dataset.precedence === e) u = c;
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
  var eo = null;
  function Up(t, e, l) {
    if (eo === null) {
      var a = /* @__PURE__ */ new Map(), n = eo = /* @__PURE__ */ new Map();
      n.set(l, a);
    } else
      n = eo, a = n.get(l), a || (a = /* @__PURE__ */ new Map(), n.set(l, a));
    if (a.has(t)) return a;
    for (a.set(t, null), l = l.getElementsByTagName(t), n = 0; n < l.length; n++) {
      var u = l[n];
      if (!(u[Xi] || u[$t] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(e) || "";
        i = t + i;
        var c = a.get(i);
        c ? c.push(u) : a.set(i, [u]);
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
        var n = wu(a.href), u = e.querySelector(
          Ji(n)
        );
        if (u) {
          e = u._p, e !== null && typeof e == "object" && typeof e.then == "function" && (t.count++, t = Hi.bind(t), e.then(t, t)), l.state.loading |= 4, l.instance = u, Qt(u);
          return;
        }
        u = e.ownerDocument || e, a = R0(a), (n = Xe.get(n)) && wd(a, n), u = u.createElement("link"), Qt(u);
        var i = u;
        i._p = new Promise(function(c, o) {
          i.onload = c, i.onerror = o;
        }), It(u, "link", a), l.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(l, e), (e = l.state.preload) && (l.state.loading & 3) === 0 && (t.count++, l = Hi.bind(t), e.addEventListener("load", l), e.addEventListener("error", l));
    }
  }
  var lo = 0;
  function xN(t, e) {
    return t.stylesheets && t.count === 0 && ao(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(l) {
      var a = setTimeout(function() {
        if (t.stylesheets && ao(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + e);
      0 < t.imgBytes && lo === 0 && (lo = 62500 * eN());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && ao(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > lo ? 50 : 800) + e
      );
      return t.unsuspend = l, function() {
        t.unsuspend = null, clearTimeout(a), clearTimeout(n);
      };
    } : null;
  }
  function x0(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) ao(t, t.stylesheets);
      else if (t.unsuspend) {
        var e = t.unsuspend;
        t.unsuspend = null, e();
      }
    }
  }
  function Hi() {
    this.count--, x0(this);
  }
  function qN() {
    this.imgCount--, x0(this);
  }
  var Bo = null;
  function ao(t, e) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, Bo = /* @__PURE__ */ new Map(), e.forEach(LN, t), Bo = null, Hi.call(t));
  }
  function LN(t, e) {
    if (!(e.state.loading & 4)) {
      var l = Bo.get(t);
      if (l) var a = l.get(null);
      else {
        l = /* @__PURE__ */ new Map(), Bo.set(t, l);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (l.set(i.dataset.precedence, i), a = i);
        }
        a && l.set(null, a);
      }
      n = e.instance, i = n.getAttribute("data-precedence"), u = l.get(i) || a, u === a && l.set(null, n), l.set(i, n), this.count++, a = Hi.bind(this), n.addEventListener("load", a), n.addEventListener("error", a), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), e.state.loading |= 4;
    }
  }
  var Tu = {
    $$typeof: pl,
    Provider: null,
    Consumer: null,
    _currentValue: an,
    _currentValue2: an,
    _threadCount: 0
  };
  function YN(t, e, l, a, n, u, i, c, o) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = Xs(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = Xs(0), this.hiddenUpdates = Xs(null), this.identifierPrefix = a, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = o, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function q0(t, e, l, a, n, u, i, c, o, s, f, v) {
    return t = new YN(
      t,
      e,
      l,
      i,
      o,
      s,
      f,
      v,
      c
    ), e = 1, u === !0 && (e |= 24), u = ge(3, null, null, e), t.current = u, u.stateNode = t, e = Xr(), e.refCount++, t.pooledCache = e, e.refCount++, u.memoizedState = {
      element: a,
      isDehydrated: l,
      cache: e
    }, Zr(u), t;
  }
  function L0(t) {
    return t ? (t = Pn, t) : Pn;
  }
  function Y0(t, e, l, a, n, u) {
    n = L0(n), a.context === null ? a.context = n : a.pendingContext = n, a = Na(e), a.payload = { element: l }, u = u === void 0 ? null : u, u !== null && (a.callback = u), l = wa(t, a, e), l !== null && (ye(l, t, e), hi(l, t, e));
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
      var e = Sn(t, 67108864);
      e !== null && ye(e, t, 67108864), Ed(t, 67108864);
    }
  }
  function Lp(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Ae();
      e = Mr(e);
      var l = Sn(t, e);
      l !== null && ye(l, t, e), Ed(t, e);
    }
  }
  var Eu = !0;
  function jN(t, e, l, a) {
    var n = j.T;
    j.T = null;
    var u = nt.p;
    try {
      nt.p = 2, zd(t, e, l, a);
    } finally {
      nt.p = u, j.T = n;
    }
  }
  function GN(t, e, l, a) {
    var n = j.T;
    j.T = null;
    var u = nt.p;
    try {
      nt.p = 8, zd(t, e, l, a);
    } finally {
      nt.p = u, j.T = n;
    }
  }
  function zd(t, e, l, a) {
    if (Eu) {
      var n = Or(a);
      if (n === null)
        mf(
          t,
          e,
          a,
          Ro,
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
          var u = _u(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = Ia(u.pendingLanes);
                  if (i !== 0) {
                    var c = u;
                    for (c.pendingLanes |= 2, c.entangledLanes |= 2; i; ) {
                      var o = 1 << 31 - Ce(i);
                      c.entanglements[1] |= o, i &= ~o;
                    }
                    Tl(u), (at & 6) === 0 && (Co = Oe() + 500, $i(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                c = Sn(u, 2), c !== null && ye(c, u, 2), Wo(), Ed(u, 2);
            }
          if (u = Or(a), u === null && mf(
            t,
            e,
            a,
            Ro,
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
  var Ro = null;
  function Od(t) {
    if (Ro = null, t = en(t), t !== null) {
      var e = Li(t);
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
    return Ro = t, null;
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
          case oo:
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
  var _r = !1, Oa = null, _a = null, Ca = null, xi = /* @__PURE__ */ new Map(), qi = /* @__PURE__ */ new Map(), da = [], XN = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function Yp(t, e) {
    switch (t) {
      case "focusin":
      case "focusout":
        Oa = null;
        break;
      case "dragenter":
      case "dragleave":
        _a = null;
        break;
      case "mouseover":
      case "mouseout":
        Ca = null;
        break;
      case "pointerover":
      case "pointerout":
        xi.delete(e.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        qi.delete(e.pointerId);
    }
  }
  function ai(t, e, l, a, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: e,
      domEventName: l,
      eventSystemFlags: a,
      nativeEvent: u,
      targetContainers: [n]
    }, e !== null && (e = _u(e), e !== null && j0(e)), t) : (t.eventSystemFlags |= a, e = t.targetContainers, n !== null && e.indexOf(n) === -1 && e.push(n), t);
  }
  function QN(t, e, l, a, n) {
    switch (e) {
      case "focusin":
        return Oa = ai(
          Oa,
          t,
          e,
          l,
          a,
          n
        ), !0;
      case "dragenter":
        return _a = ai(
          _a,
          t,
          e,
          l,
          a,
          n
        ), !0;
      case "mouseover":
        return Ca = ai(
          Ca,
          t,
          e,
          l,
          a,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return xi.set(
          u,
          ai(
            xi.get(u) || null,
            t,
            e,
            l,
            a,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, qi.set(
          u,
          ai(
            qi.get(u) || null,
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
    var e = en(t.target);
    if (e !== null) {
      var l = Li(e);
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
  function no(t) {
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
        return e = _u(l), e !== null && j0(e), t.blockedOn = l, !1;
      e.shift();
    }
    return !0;
  }
  function jp(t, e, l) {
    no(t) && l.delete(e);
  }
  function VN() {
    _r = !1, Oa !== null && no(Oa) && (Oa = null), _a !== null && no(_a) && (_a = null), Ca !== null && no(Ca) && (Ca = null), xi.forEach(jp), qi.forEach(jp);
  }
  function qc(t, e) {
    t.blockedOn === e && (t.blockedOn = null, _r || (_r = !0, Lt.unstable_scheduleCallback(
      Lt.unstable_NormalPriority,
      VN
    )));
  }
  var Lc = null;
  function Gp(t) {
    Lc !== t && (Lc = t, Lt.unstable_scheduleCallback(
      Lt.unstable_NormalPriority,
      function() {
        Lc === t && (Lc = null);
        for (var e = 0; e < t.length; e += 3) {
          var l = t[e], a = t[e + 1], n = t[e + 2];
          if (typeof a != "function") {
            if (Od(a || l) === null)
              continue;
            break;
          }
          var u = _u(l);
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
  function zu(t) {
    function e(o) {
      return qc(o, t);
    }
    Oa !== null && qc(Oa, t), _a !== null && qc(_a, t), Ca !== null && qc(Ca, t), xi.forEach(e), qi.forEach(e);
    for (var l = 0; l < da.length; l++) {
      var a = da[l];
      a.blockedOn === t && (a.blockedOn = null);
    }
    for (; 0 < da.length && (l = da[0], l.blockedOn === null); )
      X0(l), l.blockedOn === null && da.shift();
    if (l = (t.ownerDocument || t).$$reactFormReplay, l != null)
      for (a = 0; a < l.length; a += 3) {
        var n = l[a], u = l[a + 1], i = n[Se] || null;
        if (typeof u == "function")
          i || Gp(l);
        else if (i) {
          var c = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[Se] || null)
              c = i.formAction;
            else if (Od(n) !== null) continue;
          } else c = i.action;
          typeof c == "function" ? l[a + 1] = c : (l.splice(a, 3), a -= 3), Gp(l);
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
  Po.prototype.render = _d.prototype.render = function(t) {
    var e = this._internalRoot;
    if (e === null) throw Error(N(409));
    var l = e.current, a = Ae();
    Y0(l, a, t, e, null, null);
  };
  Po.prototype.unmount = _d.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var e = t.containerInfo;
      Y0(t.current, 2, null, t, null, null), Wo(), e[Ou] = null;
    }
  };
  function Po(t) {
    this._internalRoot = t;
  }
  Po.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var e = cv();
      t = { blockedOn: null, target: t, priority: e };
      for (var l = 0; l < da.length && e !== 0 && e < da[l].priority; l++) ;
      da.splice(l, 0, t), l === 0 && X0(t);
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
    currentDispatcherRef: j,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (ni = __REACT_DEVTOOLS_GLOBAL_HOOK__, !ni.isDisabled && ni.supportsFiber))
    try {
      Yi = ni.inject(
        ZN
      ), _e = ni;
    } catch {
    }
  var ni;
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
    ), t[Ou] = e.current, yd(t), new _d(e);
  };
  ts.hydrateRoot = function(t, e, l) {
    if (!Vp(t)) throw Error(N(299));
    var a = !1, n = "", u = Eg, i = zg, c = Og, o = null;
    return l != null && (l.unstable_strictMode === !0 && (a = !0), l.identifierPrefix !== void 0 && (n = l.identifierPrefix), l.onUncaughtError !== void 0 && (u = l.onUncaughtError), l.onCaughtError !== void 0 && (i = l.onCaughtError), l.onRecoverableError !== void 0 && (c = l.onRecoverableError), l.formState !== void 0 && (o = l.formState)), e = q0(
      t,
      1,
      !0,
      e,
      l ?? null,
      a,
      n,
      o,
      u,
      i,
      c,
      Q0
    ), e.context = L0(null), l = e.current, a = Ae(), a = Mr(a), n = Na(a), n.callback = null, wa(l, n, a), l = a, e.current.lanes = l, Gi(e, l), Tl(e), t[Ou] = e.current, yd(t), new Po(e);
  };
  ts.version = "19.3.1";
});

// node_modules/react-dom/client.js
var $0 = ol((qT, K0) => {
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
var W0 = ol((es) => {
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
var H = ol((jT, F0) => {
  "use strict";
  F0.exports = W0();
});

// screens/index.jsx
var r1 = D(pc(), 1), d1 = D($0(), 1);

// screens/decided.jsx
import * as Wd from "../../api.js";
import { draft as aw, drafts as nw } from "../../kit.js";
import * as Pl from "../now-rules.js";

// design/react/kit/build.jsx
var us = D(Zt(), 1);

// design/react/kit/pane.jsx
var Bd = D(Zt(), 1);

// design/react/kit/names.js
var mt = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var El = D(H(), 1);
function Ha({ small: t, children: e }) {
  return /* @__PURE__ */ (0, El.jsx)("svg", { className: mt("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: e });
}
var I0 = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function xa({ state: t, label: e }) {
  return /* @__PURE__ */ (0, El.jsx)("svg", { className: mt("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...e ? { role: "img", "aria-label": e } : { "aria-hidden": !0 }, children: I0[t] ? /* @__PURE__ */ (0, El.jsx)("path", { d: I0[t] }) : /* @__PURE__ */ (0, El.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var wn = ({ label: t }) => /* @__PURE__ */ (0, El.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function ll() {
  return /* @__PURE__ */ (0, El.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, El.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var Jl = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, El.jsx)("span", { className: "dot", role: "img", "aria-label": t }), Tn = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, El.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var P0 = D(Zt(), 1), ls = (0, P0.createContext)(null);

// design/react/kit/sizes.jsx
var ne = D(Zt(), 1), Cd = D(pc(), 1);
var al = D(H(), 1), as = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, JN = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, WN = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, FN = 1100, Wl = (0, ne.createContext)(null), Ad = /* @__PURE__ */ new Map(), IN = (t) => {
  try {
    return Ad.get(t) || localStorage.getItem(`design-size:${t}`);
  } catch {
    return Ad.get(t);
  }
}, ty = (t, e) => {
  Ad.set(t, e);
  try {
    localStorage.setItem(`design-size:${t}`, e);
  } catch {
  }
};
function Dd(t, e, l) {
  let [a, n] = (0, ne.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [u, i] = (0, ne.useState)(null), [, c] = (0, ne.useState)(0), o = (0, ne.useRef)(0), s = (0, ne.useRef)(null), f = () => {
    let A = e.current, P = A?.closest(".app");
    if (!P) return;
    let ie = A.querySelector(".zone"), ce = ie?.querySelector(":scope > .below");
    ce?.offsetHeight && (o.current = ce.offsetHeight);
    let Be = { width: P.clientWidth, zone: ie?.clientHeight || 0, below: o.current };
    n((cl) => cl.width === Be.width && cl.zone === Be.zone && cl.below === Be.below ? cl : Be);
  };
  (0, ne.useLayoutEffect)(f), (0, ne.useLayoutEffect)(() => {
    let A = e.current?.closest(".app");
    if (!A) return;
    let P = 0, ie = new ResizeObserver(() => {
      cancelAnimationFrame(P), P = requestAnimationFrame(() => v(f));
    });
    return ie.observe(A), () => {
      cancelAnimationFrame(P), ie.disconnect();
    };
  }, []), (0, ne.useLayoutEffect)(() => () => {
    s.current && (s.current(), i(null));
  }, [t]);
  function v(A) {
    let P = e.current?.closest(".app");
    P && globalThis.redraw ? globalThis.redraw.around(P, () => (0, Cd.flushSync)(A)) : (0, Cd.flushSync)(A);
  }
  let d = a.width < 900, h = !!t && !d, b = t === "build", T = b ? ["contracted", "standard", "expanded"] : a.width >= FN ? ["narrow", "half", "full"] : ["narrow", "full"], B = (A) => T.includes(A) ? A : T[0], m = JN[t] || l, r = h ? u?.size || B(IN(t) || m) : null, p = (A) => {
    if (b) return A === "contracted" ? 45 : A === "standard" ? Math.max(264, Math.round(a.zone / 2)) : a.zone - a.below;
    let P = a.width - (e.current.querySelector(".side")?.offsetWidth || 0);
    return A === "narrow" ? a.width < 1200 ? 300 : 372 : A === "half" ? Math.round(P / 2) : P;
  }, y = (A) => e.current.matches(A) ? e.current : e.current.querySelector(A), z = () => y(b ? ".buildpart" : ".sized"), R = (A) => b ? { height: `${A.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(A).gridTemplateColumns }, k = (A) => {
    let P = z(), ie = matchMedia("(prefers-reduced-motion: reduce)").matches, ce = P && !ie && R(P);
    if (v(A), !ce) return;
    let Be = getComputedStyle(P);
    P.animate([ce, R(P)], { duration: parseFloat(Be.getPropertyValue("--t-regular")) || 0, easing: Be.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, C = (A) => {
    !T.includes(A) || A === r || k(() => {
      ty(t, A), c((P) => P + 1);
    });
  };
  return {
    active: h,
    phone: d,
    build: b,
    size: r,
    ladder: T,
    drag: u,
    extent: p,
    set: C,
    start: (A) => {
      if (A.button || s.current) return;
      A.preventDefault(), A.currentTarget.focus({ preventScroll: !0 });
      let P = y(b ? ".zone" : ".sized").getBoundingClientRect(), ie = { x: A.clientX, y: A.clientY }, ce = null, Be = (Ja) => {
        if (!ce && Math.abs(Ja.clientX - ie.x) + Math.abs(Ja.clientY - ie.y) < 3) return;
        let h1 = b ? Ja.clientY - P.top : P.right - Ja.clientX, Es = Math.round(Math.min(Math.max(h1, p(T[0])), p(T.at(-1)))), p1 = T.reduce((_m, Cm) => Math.abs(p(Cm) - Es) < Math.abs(p(_m) - Es) ? Cm : _m);
        ce = { px: Es, size: p1 }, v(() => i(ce));
      }, cl = () => {
        removeEventListener("pointermove", Be), removeEventListener("pointerup", Un), removeEventListener("pointercancel", Ts), removeEventListener("keydown", Om, !0), s.current = null;
      }, Un = () => {
        cl(), ce && k(() => {
          ty(t, ce.size), i(null);
        });
      }, Ts = () => {
        cl(), ce && k(() => i(null));
      }, Om = (Ja) => {
        Ja.key === "Escape" && (Ja.preventDefault(), Ts());
      };
      addEventListener("pointermove", Be), addEventListener("pointerup", Un), addEventListener("pointercancel", Ts), addEventListener("keydown", Om, !0), s.current = cl;
    },
    usual: () => C(B(m)),
    step: (A) => C(T[T.indexOf(r) + A]),
    /* Where a build is low, a question takes one line in Standard. */
    short: b && r === "standard" && a.zone > 0 && a.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => C(T.at(-2)),
    talk: () => {
      r === T.at(-1) && (b || r === "full") && C(T.at(-2)), e.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function Md() {
  let { size: t, ladder: e, build: l, step: a } = (0, ne.useContext)(Wl), n = e.indexOf(t), u = (o, s) => {
    let f = e[n + o], v = f ? `${o > 0 ? "Expand" : "Contract"} to ${as[f]}` : `Already the ${o > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, al.jsx)("button", { type: "button", className: "icon-btn", "data-f": o > 0 ? "bigger" : "smaller", "aria-disabled": !f, "aria-label": v, title: f ? v : void 0, onClick: () => a(o), children: /* @__PURE__ */ (0, al.jsx)(Ha, { children: /* @__PURE__ */ (0, al.jsx)("path", { d: WN[s] }) }) });
  }, i = u(-1, l ? "up" : "right"), c = u(1, l ? "down" : "left");
  return /* @__PURE__ */ (0, al.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    l ? i : c,
    /* @__PURE__ */ (0, al.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: as[t] }),
    l ? c : i
  ] });
}
function kd() {
  let { size: t, build: e, start: l, step: a, set: n, ladder: u, usual: i } = (0, ne.useContext)(Wl), c = (o) => {
    let s = e ? "ArrowDown" : "ArrowLeft", f = e ? "ArrowUp" : "ArrowRight";
    if (o.key === s) a(1);
    else if (o.key === f) a(-1);
    else if (o.key === "Home") n(u[0]);
    else if (o.key === "End") n(u.at(-1));
    else return;
    o.preventDefault();
  };
  return /* @__PURE__ */ (0, al.jsx)(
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
      onKeyDown: c,
      onDoubleClick: i
    }
  );
}
function ns({ sizes: t }) {
  let { drag: e, ladder: l, extent: a, build: n, size: u } = t;
  return e ? /* @__PURE__ */ (0, al.jsx)("div", { className: "stops", "aria-hidden": "true", children: l.map((i) => {
    let c = a(i), o = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${c}` : "Expanded \xB7 all but the box" : `${as[i]} \xB7 ${c}`;
    return /* @__PURE__ */ (0, al.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: c } : { left: `calc(100% - ${c}px)` }, children: /* @__PURE__ */ (0, al.jsx)("span", { children: o }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var te = D(H(), 1);
function Qe({ label: t, title: e, aside: l, actions: a, onClose: n, foot: u, children: i, prose: c }) {
  let o = (0, Bd.useContext)(ls), s = (0, Bd.useContext)(Wl);
  return /* @__PURE__ */ (0, te.jsxs)("aside", { className: "pane", "aria-label": t || e, children: [
    /* @__PURE__ */ (0, te.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, te.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, te.jsx)("h2", { className: "title", children: e }),
      l && s?.size !== "narrow" && /* @__PURE__ */ (0, te.jsx)("span", { className: "aside", children: l }),
      s && /* @__PURE__ */ (0, te.jsx)("span", { className: "spacer" }),
      a,
      n && (s ? /* @__PURE__ */ (0, te.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, te.jsx)(Ha, { children: /* @__PURE__ */ (0, te.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, te.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      s && /* @__PURE__ */ (0, te.jsx)(Md, {})
    ] }),
    o && /* @__PURE__ */ (0, te.jsx)("div", { className: "narrow-only", children: o }),
    /* @__PURE__ */ (0, te.jsx)("div", { className: c ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, te.jsx)("div", { className: "foot", children: u }),
    s && /* @__PURE__ */ (0, te.jsx)(kd, {})
  ] });
}

// design/react/kit/build.jsx
var Rd = D(H(), 1);

// design/react/kit/composer.jsx
var ey = D(Zt(), 1);
var zl = D(H(), 1);
function Ud({ label: t = "Message", placeholder: e, value: l, onChange: a, onSend: n, disabled: u, to: i, tools: c, about: o, onDropAbout: s, className: f }) {
  let v = (0, ey.useRef)(null), d = (b) => {
    b.preventDefault();
    let T = l.trim();
    T && !u && n(T);
  }, h = (b) => {
    b.key !== "Enter" || b.shiftKey || b.nativeEvent.isComposing || b.currentTarget.closest(".app")?.clientWidth < 900 || (b.preventDefault(), b.repeat || v.current.requestSubmit());
  };
  return /* @__PURE__ */ (0, zl.jsxs)("form", { ref: v, className: mt("composer", f), onSubmit: d, children: [
    o && /* @__PURE__ */ (0, zl.jsxs)("div", { className: "about-line", children: [
      /* @__PURE__ */ (0, zl.jsx)("span", { children: o }),
      s && /* @__PURE__ */ (0, zl.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: s, children: "\xD7" })
    ] }),
    /* @__PURE__ */ (0, zl.jsx)("textarea", { rows: 1, "aria-label": t, placeholder: e, value: l, onChange: (b) => a(b.target.value), onKeyDown: h }),
    /* @__PURE__ */ (0, zl.jsxs)("div", { className: "to", children: [
      /* @__PURE__ */ (0, zl.jsxs)("span", { children: [
        c,
        i
      ] }),
      /* @__PURE__ */ (0, zl.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, children: "\u2191" })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var xd = D(Zt(), 1);

// design/react/kit/button.jsx
var Hd = D(H(), 1);
function O({ variant: t, type: e = "button", className: l, ...a }) {
  return /* @__PURE__ */ (0, Hd.jsx)("button", { type: e, className: mt("btn", t, l), ...a });
}
function ht({ muted: t, type: e = "button", className: l, ...a }) {
  return /* @__PURE__ */ (0, Hd.jsx)("button", { type: e, className: mt("link", t && "muted", l), ...a });
}

// design/react/kit/cover.jsx
var ly = D(H(), 1);

// design/react/kit/field.jsx
var PN = D(Zt(), 1);
var En = D(H(), 1);
function Fi({ rows: t, onChange: e, className: l, ...a }) {
  return /* @__PURE__ */ (0, En.jsx)(
    t ? "textarea" : "input",
    {
      className: mt("field", l),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...a,
      onChange: e && ((u) => e(u.target.value, u))
    }
  );
}
function Ve({ radio: t, answer: e, hint: l, onChange: a, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, En.jsxs)("label", { className: mt("tick", e && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, En.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: a && ((c) => a(c.target.checked, c)) }),
    (u || l) && /* @__PURE__ */ (0, En.jsxs)("span", { children: [
      u,
      l && /* @__PURE__ */ (0, En.jsx)("small", { children: l })
    ] })
  ] });
}

// design/react/kit/list.jsx
var Mt = D(H(), 1);
function qa({ title: t, words: e, acts: l, children: a }) {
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
function Ze({ id: t, name: e, why: l, mark: a, num: n, tone: u, picked: i, onPick: c, pickLabel: o, grip: s, current: f, onOpen: v, end: d, inside: h, className: b, ...T }) {
  return /* @__PURE__ */ (0, Mt.jsxs)(Mt.Fragment, { children: [
    /* @__PURE__ */ (0, Mt.jsxs)("li", { className: mt("line-item", b), "data-row": t, children: [
      c && /* @__PURE__ */ (0, Mt.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, Mt.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": o || `Pick ${e}`, onChange: (B) => c(B.target.checked) }) }),
      s && /* @__PURE__ */ (0, Mt.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, Mt.jsxs)("button", { type: "button", className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": f ? "true" : void 0, onClick: v, ...T, children: [
        /* @__PURE__ */ (0, Mt.jsx)("span", { className: "mark", children: a }),
        /* @__PURE__ */ (0, Mt.jsx)("span", { className: "name", children: e }),
        /* @__PURE__ */ (0, Mt.jsx)("span", { className: mt("why", u), children: l }),
        n && /* @__PURE__ */ (0, Mt.jsx)("span", { className: "num", children: n })
      ] }),
      d
    ] }),
    h && /* @__PURE__ */ (0, Mt.jsx)("li", { className: "inside", children: h })
  ] });
}

// design/react/kit/layout.jsx
var Bu = D(Zt(), 1);

// design/react/kit/kept.js
var ay = D(Zt(), 1), is = "foot", qd = /* @__PURE__ */ new Map();
function Ld(t, e) {
  return (0, ay.useCallback)((l) => {
    if (!l) return;
    let a = !1, n = () => l.scrollHeight - l.clientHeight, u = () => {
      if (a || !l.clientHeight) return;
      let f = qd.has(t) ? qd.get(t) : e ? is : 0;
      (f === is ? n() <= 0 : n() < f) || (l.scrollTop = f === is ? l.scrollHeight : f, o());
    }, i = new ResizeObserver(() => u()), c = new MutationObserver(() => u()), o = () => {
      a = !0, i.disconnect(), c.disconnect();
    }, s = () => {
      l.scrollTop && o(), a && l.clientHeight && qd.set(t, e && n() - l.scrollTop < 1 ? is : l.scrollTop);
    };
    return i.observe(l), c.observe(l, { childList: !0, subtree: !0 }), u(), l.addEventListener("scroll", s, { passive: !0 }), () => {
      o(), l.removeEventListener("scroll", s);
    };
  }, [t, e]);
}

// design/react/kit/layout.jsx
var $ = D(H(), 1), Yd = (t) => t.closest(".app")?.clientWidth < 900;
function tw() {
  let t = (0, Bu.useRef)(null);
  return (0, Bu.useLayoutEffect)(() => {
    let e = t.current.parentElement, l = e.querySelector(":scope > .pane"), a = document.activeElement, n = Yd(e) ? "pushes-in" : "slides-in";
    l.classList.add(n);
    let u = () => l.classList.remove(n);
    return l.addEventListener("animationend", u), Yd(e) && l.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      l.removeEventListener("animationend", u);
      let i = e.querySelector(":scope > .pane"), c = i?.contains(document.activeElement), o = e.querySelector(':scope > .screen > .scroll [aria-current="true"]') || a;
      if (i && e.isConnected && Yd(e) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
        let s = i.cloneNode(!0);
        s.classList.remove("pushes-in"), s.classList.add("pops-out"), s.setAttribute("aria-hidden", "true"), s.inert = !0, s.addEventListener("animationend", (f) => {
          f.target === s && s.remove();
        }), queueMicrotask(() => {
          e.append(s), s.querySelector(".read").scrollTop = i.querySelector(".read").scrollTop;
        });
      }
      c && queueMicrotask(() => {
        o?.isConnected && o !== document.body && o.focus({ preventScroll: !0 });
      });
    };
  }, []), /* @__PURE__ */ (0, $.jsx)("span", { ref: t, hidden: !0 });
}
var jd = (t, e) => typeof t == "function" ? t(e) : t, ny = (t) => ({ size: t.size, short: t.short, talk: t.talk }), uy = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function Fl({ name: t, side: e, head: l, banner: a, children: n, foot: u, opened: i, bar: c, cover: o, scrollClass: s, kind: f, usual: v }) {
  let d = Ld(t), h = (0, Bu.useRef)(null), b = Dd(f, h, v), T = jd(i, ny(b)), B = !!T && b.active;
  return /* @__PURE__ */ (0, $.jsxs)($.Fragment, { children: [
    /* @__PURE__ */ (0, $.jsxs)("div", { ref: h, className: mt("frame", T && "opened", B && `sized size-${b.size}`, b.drag && "dragging"), style: uy(b.drag), inert: !!o, children: [
      e,
      /* @__PURE__ */ (0, $.jsxs)("section", { className: mt("screen", c && "with-bar"), children: [
        /* @__PURE__ */ (0, $.jsx)("header", { className: "head", children: l }),
        a,
        /* @__PURE__ */ (0, $.jsx)("div", { ref: d, className: mt("scroll", s), children: n }, t),
        u
      ] }),
      T && /* @__PURE__ */ (0, $.jsx)(tw, {}),
      /* @__PURE__ */ (0, $.jsx)(ls.Provider, { value: a || null, children: /* @__PURE__ */ (0, $.jsx)(Wl.Provider, { value: B ? b : null, children: T }) }),
      B && /* @__PURE__ */ (0, $.jsx)(ns, { sizes: b }),
      c
    ] }),
    o
  ] });
}
var ew = { narrow: "narrow-pane", wide: "wide" };
function Gd({ name: t, side: e, title: l, from: a, tabs: n, actions: u, onBack: i, banner: c, top: o, children: s, below: f, pane: v, size: d = "narrow", onPane: h, onTurn: b, paneNames: T, answering: B, cover: m, kind: r, usual: p }) {
  let y = Ld(`talk:${t}`, !0), z = (0, Bu.useRef)(null), R = Dd(r, z, p), k = ny(R), C = jd(v, k), it = !!C && R.active, A = it && R.build, P = /* @__PURE__ */ (0, $.jsx)("div", { ref: y, className: "talk", children: /* @__PURE__ */ (0, $.jsx)("div", { className: "column", children: s }) }, t), ie = /* @__PURE__ */ (0, $.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, $.jsx)(Wl.Provider, { value: it ? R : null, children: jd(f, k) }) }), ce = /* @__PURE__ */ (0, $.jsx)(Wl.Provider, { value: it ? R : null, children: C }), Be = A ? `build size-${R.size}` : mt(C && "with-pane", C && (it ? `sized size-${R.size}` : ew[R.build ? "wide" : d]), C && h && "on-pane", C && B && "answering");
  return /* @__PURE__ */ (0, $.jsxs)($.Fragment, { children: [
    /* @__PURE__ */ (0, $.jsxs)("div", { ref: z, className: "frame", inert: !!m, children: [
      e,
      /* @__PURE__ */ (0, $.jsxs)("section", { className: mt("chat", Be, R.drag && "dragging"), style: uy(R.drag), children: [
        /* @__PURE__ */ (0, $.jsxs)("header", { className: "head tight stacks", children: [
          /* @__PURE__ */ (0, $.jsxs)("div", { className: "head-row", children: [
            i && /* @__PURE__ */ (0, $.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: i, children: "\u2039" }),
            /* @__PURE__ */ (0, $.jsx)("h1", { children: l })
          ] }),
          (a || n || u) && /* @__PURE__ */ (0, $.jsxs)("div", { className: "head-row", children: [
            a && /* @__PURE__ */ (0, $.jsx)("span", { className: "aside", children: a }),
            /* @__PURE__ */ (0, $.jsx)("span", { className: "spacer" }),
            /* @__PURE__ */ (0, $.jsxs)("span", { className: "end-of-row", children: [
              n,
              u
            ] })
          ] })
        ] }),
        /* @__PURE__ */ (0, $.jsxs)("div", { className: "chat-top", children: [
          c,
          o,
          C && T && /* @__PURE__ */ (0, $.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: T.map((cl, Un) => /* @__PURE__ */ (0, $.jsx)("button", { type: "button", "aria-pressed": !!h == !!Un, onClick: () => b(!!Un), children: cl }, Un)) })
        ] }),
        A ? /* @__PURE__ */ (0, $.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, $.jsx)(ns, { sizes: R }),
          ce,
          P,
          ie
        ] }) : /* @__PURE__ */ (0, $.jsxs)($.Fragment, { children: [
          P,
          ie,
          ce,
          it && /* @__PURE__ */ (0, $.jsx)(ns, { sizes: R })
        ] })
      ] })
    ] }),
    m
  ] });
}

// design/react/kit/menu.jsx
var zn = D(Zt(), 1);
var wt = D(H(), 1), lw = /* @__PURE__ */ (0, wt.jsx)(Ha, { children: /* @__PURE__ */ (0, wt.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), Xd = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function Qd({ item: t }) {
  let { label: e, run: l, href: a, icon: n, tail: u, danger: i, disabled: c, menu: o, className: s, ...f } = t, v = /* @__PURE__ */ (0, wt.jsxs)(wt.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, wt.jsx)("span", { className: "name", children: e }),
    u && /* @__PURE__ */ (0, wt.jsx)("span", { className: "tail", children: u })
  ] }), d = { className: mt("nav", i && "danger", s), onClick: l, ...f };
  return a ? /* @__PURE__ */ (0, wt.jsx)("a", { href: a, ...d, children: v }) : /* @__PURE__ */ (0, wt.jsx)("button", { type: "button", disabled: c, ...d, ...o ? { "data-menu": "" } : {}, children: v });
}
var iy = (t, e) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((l) => iy(l, t.label)) : [{ ...t, label: e ? t.wide || `${e} ${t.label.toLowerCase()}` : t.label }], Vd = (t) => t.key ?? t.label;
function cy({ items: t }) {
  return /* @__PURE__ */ (0, wt.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((e, l) => {
    if (e === "-") return [/* @__PURE__ */ (0, wt.jsx)("li", { role: "separator" }, `-${l}`)];
    let { items: a, wide: n, key: u, ...i } = e;
    return a ? [
      ...iy(e).map((c, o) => {
        if (c === "-") return /* @__PURE__ */ (0, wt.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${Vd(e)}-${o}`);
        let { items: s, wide: f, key: v, ...d } = c;
        return /* @__PURE__ */ (0, wt.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, wt.jsx)(Qd, { item: d }) }, `wide:${d.label}`);
      }),
      /* @__PURE__ */ (0, wt.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, wt.jsx)(Qd, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, wt.jsx)(cy, { items: a })
      ] }, Vd(e))
    ] : [/* @__PURE__ */ (0, wt.jsx)("li", { children: /* @__PURE__ */ (0, wt.jsx)(Qd, { item: i }) }, Vd(e))];
  }) });
}
function On({ label: t, items: e, className: l = "icon-btn", children: a = lw, ...n }) {
  let u = (0, zn.useRef)(null), i = (0, zn.useRef)(null), c = e.filter(Boolean), o = (s) => s?.getAttribute("aria-expanded") === "true";
  return (0, zn.useLayoutEffect)(() => {
    let s = i.current, f = u.current;
    i.current = f, o(f) ? Xd(f) : !f && o(s) && Xd(document);
  }), (0, zn.useEffect)(() => () => {
    let s = i.current;
    o(s) && queueMicrotask(() => Xd(document));
  }, []), c.length ? /* @__PURE__ */ (0, wt.jsxs)(wt.Fragment, { children: [
    /* @__PURE__ */ (0, wt.jsx)("button", { ref: u, type: "button", className: l, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: a }),
    /* @__PURE__ */ (0, wt.jsx)(cy, { items: c })
  ] }) : null;
}

// design/react/kit/panel.jsx
var Ke = D(H(), 1);
function $e({ label: t, onSubmit: e, children: l }) {
  return /* @__PURE__ */ (0, Ke.jsx)(e ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: e && ((n) => {
    n.preventDefault(), e(n);
  }), children: l });
}
function Ii({ action: t, children: e }) {
  return /* @__PURE__ */ (0, Ke.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, Ke.jsx)("p", { children: e }),
    t
  ] });
}
function Zd({ title: t, className: e, children: l }) {
  return /* @__PURE__ */ (0, Ke.jsxs)("div", { className: mt("empty", e), children: [
    /* @__PURE__ */ (0, Ke.jsx)("h2", { children: t }),
    l
  ] });
}
function Kd({ count: t, said: e = `${t} picked`, onClear: l, children: a }) {
  return /* @__PURE__ */ (0, Ke.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, Ke.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, Ke.jsx)("span", { className: "said", role: "status", children: t ? e : "" }),
    /* @__PURE__ */ (0, Ke.jsxs)("div", { className: "acts", children: [
      a,
      l && /* @__PURE__ */ (0, Ke.jsx)("button", { type: "button", className: "link", onClick: l, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var oy = D(H(), 1);

// design/react/kit/steps.jsx
var $d = D(H(), 1);

// screens/shell.jsx
var Uu = D(H(), 1), Ol = /* @__PURE__ */ (0, Uu.jsx)("div", { className: "side", "aria-hidden": "true" }), Ru = /* @__PURE__ */ (0, Uu.jsx)("span", {}), _n = () => matchMedia("(max-width: 899px)").matches, _l = (t) => t.down && /* @__PURE__ */ (0, Uu.jsxs)(Ii, { children: [
  /* @__PURE__ */ (0, Uu.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function La(t, e, l) {
  let a = history.state;
  location.hash === e ? (location.hash = l, history.replaceState({ list: e }, "")) : history.replaceState(a, "", l), t.draw();
}
function Cl(t, e) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", e), t.draw();
}

// screens/decided.jsx
var J = D(H(), 1), Ya = { kept: 0, undone: 0 }, Hu = [], Il = null, Pi = "", tc = "#decided", Jd = (t) => `${tc}/${encodeURIComponent(t)}`;
function sy() {
  Ya.kept = Ya.undone = Hu.length = 0, Il = null, Pi = "";
}
function fy({ context: t, at: e }) {
  let { now: l, kept: a } = t, n = t.down, u = l?.decided || [], i = u.find((r) => r.id === e.id);
  i?.id === Pi && (Pi = ""), i && Il?.id !== i.id && (Il = { id: i.id, since: Date.now() }), e.id && e.id !== Pi && l && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((r) => r.id === e.id) && location.hash === Jd(e.id) && Cl(t, tc);
  });
  let c = () => !n && (!Il || Pl.settled(Il.since, Date.now())), o = (r) => {
    r.repeat && (r.key === "Enter" || r.key === " ") && r.preventDefault();
  }, s = (r) => () => {
    c() && (Il && (Il.since = Date.now()), t.tell(r));
  }, f = (r) => La(t, tc, Jd(r)), v = (r, p) => s(async () => {
    let y = u.map((C) => C.id), z = y.indexOf(r[0].id);
    for (let C of r)
      await Wd.post("look_over", { decided: C.id, how: p }), Ya[p] += 1, p === "kept" && Hu.push(C.id);
    if (!e.id || location.hash !== Jd(e.id)) return;
    let R = new Set(r.map((C) => C.id)), k = [...y.slice(z + 1), ...y.slice(0, z)].find((C) => !R.has(C));
    k ? f(k) : Cl(t, tc);
  }), d = s(async () => {
    let r = Hu[Hu.length - 1];
    await Wd.post("look_over", { decided: r, how: "again" }), Hu.pop(), Ya.kept -= 1, Pi = r, f(r);
  }), h = (r, p, y, z) => /* @__PURE__ */ (0, J.jsx)(O, { "data-f": r, variant: p, disabled: n, onKeyDown: o, onClick: z, children: y }), b = Hu.length > 0 && /* @__PURE__ */ (0, J.jsx)(ht, { "data-f": "oneBack", disabled: n, onKeyDown: o, onClick: d, children: "Back to the one before" }), T = u.filter((r) => !r.undoing), B = Ya.kept + Ya.undone, m = null;
  if (i) {
    let r = Pl.preview(l, i), p = a.projects.get(i.project)?.name || "", y = i.chat ? /* @__PURE__ */ (0, J.jsx)("a", { className: "btn", href: Pl.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => aw(i.chat, Pl.aboutDecided(i.what, nw[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      c() && (Il && (Il.since = Date.now()), t.start(i.project, l.opens[i.stream] ? i.stream : void 0, { words: Pl.aboutDecided(i.what) }));
    });
    m = /* @__PURE__ */ (0, J.jsxs)(
      Qe,
      {
        title: i.what,
        onClose: () => Cl(t, tc),
        foot: /* @__PURE__ */ (0, J.jsxs)("div", { className: "acts", children: [
          h(`keep:${i.id}`, "needs", "Keep", v([i], "kept")),
          i.undo && h(`undo:${i.id}`, void 0, "Undo", v([i], "undone")),
          y
        ] }),
        children: [
          t.hinted && /* @__PURE__ */ (0, J.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
          /* @__PURE__ */ (0, J.jsx)("p", { className: "muted", children: p }),
          /* @__PURE__ */ (0, J.jsx)("h3", { className: "lp-what", children: i.what }),
          /* @__PURE__ */ (0, J.jsxs)("dl", { className: "pairs", children: [
            /* @__PURE__ */ (0, J.jsx)("dt", { children: "Why" }),
            /* @__PURE__ */ (0, J.jsx)("dd", { children: i.why }),
            /* @__PURE__ */ (0, J.jsx)("dt", { children: "What it changed" }),
            /* @__PURE__ */ (0, J.jsx)("dd", { children: i.changed || "ae didn't note this." }),
            /* @__PURE__ */ (0, J.jsx)("dt", { children: "To undo it" }),
            /* @__PURE__ */ (0, J.jsx)("dd", { children: i.back })
          ] }),
          r && /* @__PURE__ */ (0, J.jsxs)("div", { className: "report", children: [
            /* @__PURE__ */ (0, J.jsx)("p", { className: "muted", children: `Next in ${r.title}` }),
            /* @__PURE__ */ (0, J.jsx)("ol", { children: r.tickets.map((z, R) => /* @__PURE__ */ (0, J.jsxs)("li", { className: z.added ? "added" : void 0, children: [
              z.title,
              z.added && /* @__PURE__ */ (0, J.jsx)("em", { children: "added" })
            ] }, R)) })
          ] }),
          i.undoing && /* @__PURE__ */ (0, J.jsx)("p", { children: `Undo didn't finish, so work on this ticket waits. ${i.undo ? "Press Undo again, or Keep." : "Keep lets it go on."}` }),
          /* @__PURE__ */ (0, J.jsx)("p", { className: "muted", children: i.undo ? "Nothing is deleted: a dropped ticket keeps its text." : "ae can't undo this one safely by itself. Talk about it to change it." })
        ]
      },
      i.id
    );
  }
  return /* @__PURE__ */ (0, J.jsxs)(
    Fl,
    {
      name: "decided",
      side: Ol,
      bar: Ru,
      kind: "decided",
      usual: "half",
      banner: _l(t),
      opened: m,
      head: /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
        /* @__PURE__ */ (0, J.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, J.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(_n() && i) && /* @__PURE__ */ (0, J.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, J.jsx)(qa, { title: `${u.length} left`, children: u.map((r) => /* @__PURE__ */ (0, J.jsx)(Ze, { id: r.id, name: r.what, why: a.projects.get(r.project)?.name || "", tone: "muted", "data-f": `decided:${r.id}`, current: r.id === e.id, onOpen: () => f(r.id) }, r.id)) }) : l && /* @__PURE__ */ (0, J.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, J.jsx)("h2", { children: B ? "That was all of it" : "Nothing to look over" }),
          B > 0 && /* @__PURE__ */ (0, J.jsx)("p", { children: `${Ya.kept} kept, ${Ya.undone} undone.` }),
          /* @__PURE__ */ (0, J.jsx)("a", { className: "btn", href: "#now", "data-f": "home", children: "Back to Now" })
        ] }),
        /* @__PURE__ */ (0, J.jsxs)("p", { className: "lp-under", children: [
          T.length > 1 && /* @__PURE__ */ (0, J.jsx)(ht, { "data-f": "keepAll", disabled: n, onKeyDown: o, onClick: v(T, "kept"), children: `Keep all ${T.length}` }),
          b
        ] })
      ]
    }
  );
}

// screens/health.jsx
var ss = D(Zt(), 1);
import { about as iw, facts as cw, hundredths as dy, limitOf as ow, PARTS as os, roughly as Fd, SAYS as my, sizeOf as sw, WRONG_LIMIT as ry } from "../../health-rules.js";
import * as Y from "../health.js";
import { say as fw } from "../../kit.js";
import { many as An } from "../../rules.js";
var S = D(H(), 1), Id = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, Pd = (t, e) => `#health/${encodeURIComponent(t)}${e ? `/${e}` : ""}`, ja = (t) => /* @__PURE__ */ (0, S.jsx)("p", { className: "muted", children: t }), cs = (t) => /* @__PURE__ */ (0, S.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, S.jsx)(wn, {}),
  " ",
  t
] });
function rw({ all: t }, e) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, S.jsx)(Tn, {}) } : t.says?.length ? { why: my[t.says[0].what](t.says[0], t, Y.took)[0], mark: /* @__PURE__ */ (0, S.jsx)(Tn, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${Y.took(t.middle)} in the middle of the last ${An(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: e ? "ae isn't running." : "Working it out.", mark: e ? null : /* @__PURE__ */ (0, S.jsx)(wn, {}) };
}
function dw({ all: t }) {
  let e = t && !t.wrong ? Object.values(t.share).reduce((a, n) => a + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !e) return { why: "Nothing merged here yet" };
  let l = dy(os.map(([a]) => t.share[a]), e);
  return { why: os.map(([, a], n) => [a, l[n]]).sort((a, n) => n[1] - a[1]).slice(0, 2).map(([a, n]) => `${a} ${n}%`).join(", ") };
}
function mw({ trees: t, clearing: e }) {
  if (e) return { why: `Clearing ${An(e, "worktree")}.`, mark: /* @__PURE__ */ (0, S.jsx)(wn, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, S.jsx)(Tn, {}) };
  let l = t.worktrees.filter((a) => !a.why).length;
  return { why: t.worktrees.length ? `${An(t.worktrees.length, "worktree")}, ${l} can go` : "None" };
}
var hw = { tests: rw, time: dw, trees: mw }, xu = 320, qu = 56, Cn = 5;
function pw({ runs: t, limit: e }) {
  let l = t.map((c) => c.seconds), a = Math.max(...l, e || 0) || 1, n = (xu - 2 * Cn) / Math.max(1, t.length - 1), u = (c) => (Cn + (t.length > 1 ? c * n : xu - 2 * Cn)).toFixed(1), i = (c) => (qu - Cn - c / a * (qu - 2 * Cn)).toFixed(1);
  return /* @__PURE__ */ (0, S.jsxs)("svg", { className: "spark", viewBox: `0 0 ${xu} ${qu}`, role: "img", "aria-label": `${An(t.length, "run")}, from ${Y.took(Math.min(...l))} to ${Y.took(Math.max(...l))}. The last took ${Y.took(l.at(-1))}.`, children: [
    /* @__PURE__ */ (0, S.jsx)("line", { className: "floor", x1: "0", x2: xu, y1: qu - Cn, y2: qu - Cn }),
    e > 0 && /* @__PURE__ */ (0, S.jsx)("line", { className: "limit", x1: "0", x2: xu, y1: i(e), y2: i(e) }),
    /* @__PURE__ */ (0, S.jsx)("polyline", { points: l.map((c, o) => `${u(o)},${i(c)}`).join(" ") }),
    /* @__PURE__ */ (0, S.jsx)("circle", { cx: u(t.length - 1), cy: i(l.at(-1)), r: "4" }),
    l.map((c, o) => /* @__PURE__ */ (0, S.jsx)("rect", { className: "hit", x: (u(o) - n / 2).toFixed(1), y: "0", width: Math.min(n, xu).toFixed(1), height: qu, children: /* @__PURE__ */ (0, S.jsx)("title", { children: `${Y.took(c)}, run ${o + 1} of ${t.length}` }) }, o))
  ] });
}
function vw({ context: t, project: e, limit: l, typed: a }) {
  let n = a ?? (l || "");
  return /* @__PURE__ */ (0, S.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = ow(String(n).trim());
    i ? Y.setLimit(e, i) : (Y.ui.limitWrong = e, fw(ry), t.draw());
  }, children: [
    /* @__PURE__ */ (0, S.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, S.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      Y.type(e, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, S.jsx)(O, { type: "submit", disabled: t.down, children: l ? "Change it" : "Set it" }),
    l > 0 && /* @__PURE__ */ (0, S.jsx)(O, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => Y.setLimit(e, 0), children: "No limit" }),
    Y.ui.limitWrong === e && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: ry })
  ] });
}
function gw({ context: t, project: e, all: l, typed: a }) {
  let { runs: n, limit: u } = l, i = n.map((o) => o.seconds), c = Y.ui.shownRuns === e;
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    l.says?.length > 0 && /* @__PURE__ */ (0, S.jsxs)("div", { className: "lp-says", children: [
      l.says.map((o) => {
        let [s, f] = my[o.what](o, l, Y.took);
        return /* @__PURE__ */ (0, S.jsxs)("p", { children: [
          /* @__PURE__ */ (0, S.jsx)("b", { children: s }),
          f
        ] }, o.what);
      }),
      /* @__PURE__ */ (0, S.jsx)(O, { "data-f": "askhealth", disabled: t.down, onClick: () => Y.haveLookedInto(e, l), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsxs)("p", { children: [
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(l.middle) }),
        ` is the middle of the last ${An(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(l.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, S.jsx)(pw, { runs: n, limit: u }),
      ja(`First ${Y.took(i[0])}, last ${Y.took(i.at(-1))}, fastest ${Y.took(Math.min(...i))}, slowest ${Y.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${Y.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, S.jsxs)("div", { children: [
        /* @__PURE__ */ (0, S.jsxs)(ht, { muted: !0, "data-f": "eachrun", "aria-expanded": c, onClick: () => {
          Y.ui.shownRuns = c ? "" : e, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, S.jsx)(ll, {})
        ] }),
        c && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
          ja("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, S.jsx)("ul", { className: "runs", children: [...i].reverse().map((o, s) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
            /* @__PURE__ */ (0, S.jsx)("span", { children: s ? `${s + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, S.jsx)("span", { children: Y.took(o) })
          ] }, s)) })
        ] })
      ] })
    ] }) : ja("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, S.jsx)(vw, { context: t, project: e, limit: u, typed: a })
  ] });
}
function yw({ all: { share: t, pieces: e } }) {
  let l = Object.values(t).reduce((n, u) => n + u, 0);
  if (!e || !l) return ja("Nothing was merged here yet that ae kept all the times of.");
  let a = dy(os.map(([n]) => t[n]), l);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("p", { children: e > 1 ? `The last ${e} merged pieces of work, from proposed to merged. They took ${Fd(l / e)} on average.` : `The one merged piece of work, from proposed to merged. It took ${Fd(l)}.` }),
    /* @__PURE__ */ (0, S.jsx)("ul", { className: "shares", children: os.map(([n, u], i) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
      /* @__PURE__ */ (0, S.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, S.jsx)("i", { style: { width: `${t[n] / l * 100}%` } }) }),
      /* @__PURE__ */ (0, S.jsx)("span", { children: `${a[i]}%` }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "muted", children: Fd(t[n] / e) })
    ] }, n)) }),
    ja("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function bw({ context: t, project: e, one: l, on: a, looking: n }) {
  let u = /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("small", { children: cw(l) }),
    /* @__PURE__ */ (0, S.jsx)("small", { id: `about-${l.id}`, children: l.why || iw(l) })
  ] });
  return l.why ? /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)("b", { children: l.name }),
    u
  ] }) : /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)(
      Ve,
      {
        "data-f": `tree${l.id}`,
        "aria-describedby": `about-${l.id}`,
        checked: a.has(l.id),
        disabled: t.down || Y.ui.sure === e || n,
        onChange: (i) => Y.tick(e, l, i),
        children: /* @__PURE__ */ (0, S.jsx)("b", { children: l.name })
      }
    ),
    u
  ] });
}
function Sw({ context: t, project: e, going: l }) {
  let a = l.length === 1, n = l.filter((c) => c.branch_goes), u = l.some((c) => c.origin_goes), i = n.length ? ` ${a ? "Its branch goes" : n.length < l.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, S.jsxs)($e, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, S.jsxs)("p", { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: `Delete ${a ? "this folder" : `these ${l.length} folders`} for good? ` }),
      `${l.map((c) => c.name).join(", ")}, with all that's in ${a ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, S.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, S.jsx)(O, { "data-f": "nevermind", onClick: () => {
        Y.ui.sure = "", t.draw(), Y.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, S.jsx)(O, { "data-f": "clearsure", disabled: t.down, onClick: () => Y.clear(e, l.map((c) => c.id)), children: a ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function Nw({ context: t, project: e, trees: l, looking: a, clearing: n, came: u, ticked: i }) {
  let c = u && /* @__PURE__ */ (0, S.jsx)("ul", { className: "bullets", children: u.map((m) => /* @__PURE__ */ (0, S.jsx)("li", { children: m }, m)) });
  if (n) return cs(`Clearing ${An(n, "worktree")}. ae looks at each again first.`);
  if (!l) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    c,
    cs("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let o = a ? cs("Looking again.") : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(ht, { "data-f": "treesagain", disabled: t.down, onClick: () => Y.lookAgain(e), children: "Look again" }) });
  if (l.wrong) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    c,
    /* @__PURE__ */ (0, S.jsx)("p", { children: `They couldn't be looked at. ${l.wrong}` }),
    o
  ] });
  let { worktrees: s, problems: f } = l, v = s.filter((m) => !m.why), d = s.filter((m) => m.why), h = s.reduce((m, r) => m + r.size, 0), b = s.every((m) => m.whole), T = v.filter((m) => i.has(m.id)), B = (m) => /* @__PURE__ */ (0, S.jsx)(bw, { context: t, project: e, one: m, on: i, looking: a }, m.id);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    c,
    /* @__PURE__ */ (0, S.jsx)("p", { children: s.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: An(s.length, "worktree") }),
      `, ${sw(h, b)}${b || h >= 1e6 ? " together" : ""}. ${v.length ? `${v.length} can go.` : "None can go now."}`
    ] }) : f.length ? "ae could look at none of them." : "There are none of this project in your projects folder." }),
    s.length + f.length > 0 && o,
    f.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "ae couldn't look at these" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: f.map((m) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
        /* @__PURE__ */ (0, S.jsx)("b", { children: m.name }),
        /* @__PURE__ */ (0, S.jsx)("small", { children: m.why })
      ] }, m.name)) })
    ] }),
    v.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: v.map(B) }),
      Y.ui.sure === e && T.length ? /* @__PURE__ */ (0, S.jsx)(Sw, { context: t, project: e, going: T }) : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(O, { "data-f": "cleartrees", disabled: t.down || !T.length || a, onClick: () => {
        Y.ui.sure = e, t.draw(), Y.focus("nevermind");
      }, children: T.length ? `Clear the ${T.length} ticked` : "Nothing is ticked" }) }),
      ja("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    d.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: d.map(B) })
    ] })
  ] });
}
function hy({ context: t, at: e, back: l }) {
  let a = t.kept.projects.get(e.project), n = [...t.kept.projects.values()].filter((f) => Y.withRepo(f) || f.id === e.project), u = a && Id[e.open] ? e.open : "";
  a && queueMicrotask(() => Y.wanted(e.project, !0));
  let i = () => Cl(t, Pd(e.project));
  u !== "trees" && (Y.ui.sure = "");
  let c = (0, ss.useRef)(null);
  (0, ss.useEffect)(() => {
    if (!a) return;
    let f = c.current;
    c.current = { project: e.project, part: u }, !u && !f?.part && f?.project !== e.project && document.querySelector(`#screens [data-row="${e.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [e.project, u, !!a]);
  let o = u && Y.of(e.project), s = null;
  if (u) {
    let { all: f } = o, v = u === "trees" ? /* @__PURE__ */ (0, S.jsx)(Nw, { context: t, project: e.project, ...o }) : t.down && (!f || f.wrong) ? ja("ae isn't running.") : f ? f.wrong ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("p", { children: `It couldn't be worked out. ${f.wrong}` }),
      /* @__PURE__ */ (0, S.jsx)(O, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => Y.again(e.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, S.jsx)(gw, { context: t, project: e.project, all: f, typed: o.typed }) : /* @__PURE__ */ (0, S.jsx)(yw, { all: f }) : cs("Working it out.");
    s = /* @__PURE__ */ (0, S.jsxs)(Qe, { title: Id[u], aside: a.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      v
    ] }, `${e.project}/${u}`);
  }
  return /* @__PURE__ */ (0, S.jsxs)(
    Fl,
    {
      name: "health",
      side: Ol,
      bar: Ru,
      kind: "health",
      usual: "half",
      banner: _l(t),
      opened: s,
      head: /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
        /* @__PURE__ */ (0, S.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: l, children: "\u2039" }),
        /* @__PURE__ */ (0, S.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !a && t.ready && ja("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((f) => {
          let v = Y.of(f.id);
          return /* @__PURE__ */ (0, S.jsx)(qa, { title: f.name, children: Object.entries(Id).map(([d, h]) => {
            let b = hw[d](v, t.down);
            return /* @__PURE__ */ (0, S.jsx)(
              Ze,
              {
                id: `${f.id}/${d}`,
                name: h,
                why: b.why,
                tone: b.tone || "muted",
                mark: b.mark,
                "data-f": `health:${f.id}:${d}`,
                current: f.id === e.project && d === u,
                onOpen: () => La(t, Pd(e.project), Pd(f.id, d))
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
import { draft as ul, drafts as ue, say as yy } from "../../kit.js";
import { route as ww } from "../chat-rules.js";
import { talk as Tw } from "../now-rules.js";
var Q = D(H(), 1), lc = "new", fs = "new:where", ec = "new:tries", Lu = "new:for", tm = "new:mode", Xa = {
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
}, Ew = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], nl = !1, Ga = "", ac = !1, Qa = "", nc = "", em = !1;
async function by(t, e, l, a, n) {
  nl = !0, t.draw();
  let u = JSON.stringify(a), i = ue[ec]?.[u] || crypto.randomUUID();
  ul(ec, { ...ue[ec], [u]: i });
  let c, o = await t.tell(async () => {
    c = await gy.post(e, { ...l, once: i }), t.merge({ conversations: [c] });
  });
  if (nl = !1, o) {
    let { [u]: s, ...f } = ue[ec] || {};
    ul(ec, Object.keys(f).length ? f : ""), n();
  }
  t.draw(), o && ww(location.hash).view === "new" && (location.hash = Tw(c.id));
}
var Sy = (t) => t.kept.projects.has(ue[fs]) ? ue[fs] : [...t.kept.projects.keys()][0] || "";
async function py(t) {
  let e = String(ue[lc] || "").trim(), l = Sy(t);
  if (!(nl || !l)) {
    if (nc = "words", ac = !e, ac) {
      t.draw(), yy("There's nothing in it yet."), lm();
      return;
    }
    ul(fs, l), await by(t, "start_chat", { project: l, words: e }, [l, e], () => ul(lc, ""));
  }
}
async function vy(t, e) {
  let l = String(ue[Xa[e].words] || "").trim() || Xa[e].otherwise || "", a = t.kept.projects.has(ue[Lu]) ? ue[Lu] : "", n = e === "bug" && ue[tm] || "prove";
  if (!nl) {
    if (nc = e, Qa = !a && "Choose a project." || !l && Xa[e].none || "", Qa) {
      t.draw(), yy(Qa), document.getElementById(`new-${a ? "what" : "project"}-${e}`)?.focus();
      return;
    }
    await by(t, "start_flow", { project: a, kind: e, words: l, mode: n }, e === "bug" ? [e, n, a, l] : [e, a, l], () => {
      ul(Xa[e].words, ""), ul(Lu, ""), Ga = "";
    });
  }
}
function zw({ context: t, kind: e, told: l }) {
  let a = Xa[e], n = ue[tm] || "prove", u = t.kept.projects.has(ue[Lu]) ? ue[Lu] : "", i = (c, o, s) => /* @__PURE__ */ (0, Q.jsx)(Ve, { radio: !0, name: "new-mode", value: c, hint: s, checked: n === c, disabled: nl, onChange: () => {
    ul(tm, c), t.draw();
  }, children: o });
  return /* @__PURE__ */ (0, Q.jsxs)("form", { className: "setup", onSubmit: (c) => {
    c.preventDefault(), vy(t, e);
  }, children: [
    /* @__PURE__ */ (0, Q.jsx)("label", { htmlFor: `new-project-${e}`, children: "Project" }),
    /* @__PURE__ */ (0, Q.jsxs)("select", { className: "field", id: `new-project-${e}`, value: u, disabled: nl, onChange: (c) => {
      ul(Lu, c.target.value), Qa = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, Q.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((c) => /* @__PURE__ */ (0, Q.jsx)("option", { value: c.id, children: c.name }, c.id))
    ] }),
    /* @__PURE__ */ (0, Q.jsx)("label", { htmlFor: `new-what-${e}`, children: a.ask }),
    /* @__PURE__ */ (0, Q.jsx)(
      Fi,
      {
        rows: 2,
        id: `new-what-${e}`,
        placeholder: a.hint,
        value: ue[a.words] || "",
        readOnly: nl,
        onChange: (c) => {
          ul(a.words, c), Qa = "", t.draw();
        },
        onKeyDown: (c) => {
          c.key !== "Enter" || c.shiftKey || c.nativeEvent?.isComposing || _n() || (c.preventDefault(), c.repeat || vy(t, e));
        }
      }
    ),
    e === "bug" && /* @__PURE__ */ (0, Q.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, Q.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: `Steps: ${a.steps}.` }),
    l && /* @__PURE__ */ (0, Q.jsx)("p", { className: "trouble", role: "alert", children: l }),
    /* @__PURE__ */ (0, Q.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, Q.jsx)(O, { type: "submit", variant: "go", "aria-disabled": nl, children: "Start" }) })
  ] });
}
function Ny({ context: t, back: e }) {
  let l = [...t.kept.projects.values()], a = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!Ga && nc === Ga, u = ac && "There's nothing in it yet." || (n ? "" : a), i = /* @__PURE__ */ (0, Q.jsx)(Qe, { title: "Flows", children: Ew.map(([c, o]) => /* @__PURE__ */ (0, Q.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, Q.jsx)("h2", { children: c }),
    /* @__PURE__ */ (0, Q.jsx)("div", { children: o.length ? o.map(([s, f, v]) => /* @__PURE__ */ (0, Q.jsxs)("div", { children: [
      /* @__PURE__ */ (0, Q.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${s}`,
          disabled: !(s in Xa) || !l.length,
          "aria-expanded": s in Xa ? Ga === s : void 0,
          onClick: () => {
            Ga = Ga === s ? "" : s, Qa = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, Q.jsxs)("b", { children: [
              f,
              !(s in Xa) && /* @__PURE__ */ (0, Q.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, Q.jsx)("span", { children: v })
          ]
        }
      ),
      Ga === s && /* @__PURE__ */ (0, Q.jsx)(zw, { context: t, kind: s, told: nc === s ? Qa || (n ? a : "") : "" })
    ] }, s)) : /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, c)) });
  return /* @__PURE__ */ (0, Q.jsxs)(
    Gd,
    {
      name: "new",
      side: Ol,
      title: "New",
      kind: "writeup",
      onBack: e,
      banner: _l(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: em,
      onTurn: (c) => {
        em = c, t.draw();
      },
      below: ({ size: c }) => /* @__PURE__ */ (0, Q.jsxs)(Q.Fragment, { children: [
        c === "full" && (t.now ? u : a) && /* @__PURE__ */ (0, Q.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : a }),
        t.now && (l.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, Q.jsx)("div", { onSubmit: () => {
            String(ue[lc] || "").trim() || py(t);
          }, children: /* @__PURE__ */ (0, Q.jsx)(
            Ud,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: ue[lc] || "",
              disabled: nl,
              onChange: (o) => {
                nl || (ul(lc, o), ac = !1, t.draw());
              },
              onSend: () => py(t),
              to: /* @__PURE__ */ (0, Q.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: Sy(t), disabled: nl, onChange: (o) => {
                ul(fs, o.target.value), t.draw();
              }, children: l.map((o) => /* @__PURE__ */ (0, Q.jsx)("option", { value: o.id, children: o.name }, o.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, Q.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, Q.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, Q.jsx)(O, { onClick: () => t.newProject(), children: "New project" })
        ] }))
      ] }),
      children: [
        /* @__PURE__ */ (0, Q.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, Q.jsx)("p", { className: "trouble", children: a }),
        /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, Q.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        u && /* @__PURE__ */ (0, Q.jsx)("p", { className: "trouble", role: "alert", children: u })
      ]
    }
  );
}
function wy() {
  Ga = "", ac = !1, em = !1, Qa = nc = "";
}
var lm = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var Vy = D(Zt(), 1);
import { talk as Zw } from "../lead-chat.js";
import * as $a from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as Hw } from "../design.js";
import { clock as xw } from "../../kit.js";
import { talk as ky } from "../lead-chat.js";
import { talk as By } from "../now-rules.js";
import * as Ct from "../live-rules.js";

// screens/plan/store.js
var sm = {};
N1(sm, {
  address: () => Yu,
  answer: () => Bt,
  ctx: () => Yt,
  draw: () => Z,
  everyList: () => ic,
  forget: () => um,
  jot: () => cm,
  jotted: () => om,
  listOf: () => Xu,
  move: () => Tt,
  on: () => ke,
  pause: () => ju,
  pick: () => ds,
  send: () => pt,
  show: () => im,
  shut: () => ta,
  stale: () => Za,
  step: () => cc,
  targets: () => Al,
  toggle: () => Dn,
  ui: () => E,
  where: () => Gu
});
import * as Va from "../../api.js";
import { say as _w } from "../../kit.js";
var Cw = 3e4, Aw = 3e3, il = /* @__PURE__ */ new Map(), nm = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = nm(), rs = /* @__PURE__ */ new Map(), ke = "", Yt = null, am = !1, uc = 0, Z = () => Yt.draw(), Bt = () => il.get(ke)?.answer || null, Yu = (t, e) => `#plan/${encodeURIComponent(t)}${e ? `/${encodeURIComponent(e)}` : ""}`;
async function Dw(t) {
  il.set(t, { ...il.get(t), asked: Date.now() });
  try {
    let e = await Va.get("live", { project: t });
    il.get(t).asked !== -1 && il.set(t, { asked: Date.now(), answer: e });
  } catch (e) {
    e instanceof Va.Down || il.set(t, { asked: Date.now(), answer: { ...il.get(t).answer || { builds: null }, problem: e.message } });
  }
  Z();
}
function Za(t) {
  let e = il.get(t);
  e && il.set(t, { ...e, asked: 0 });
}
function um() {
  E = nm(), ke = "", clearTimeout(uc), uc = 0;
}
function im(t, e, l = "") {
  Yt = t, e !== ke && (E = nm(), ke = e), l !== E.open && (E.open = l, E.edit = null);
  let a = il.get(e);
  !Yt.down && Yt.ready && (!a || Date.now() - a.asked >= Cw) && Dw(e);
  let n = Bt(), u = (i) => i === "looking" || i === "planning";
  !uc && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (uc = setTimeout(() => {
    uc = 0, Za(e), Z();
  }, Aw));
}
function Dn(t) {
  E.open === t ? ta() : La(Yt, Yu(ke), Yu(ke, t));
}
var ta = () => Cl(Yt, Yu(ke));
function cm(t) {
  return rs.has(t) || rs.set(t, { title: "", label: "" }), rs.get(t);
}
var om = (t) => rs.set(t, { title: "", label: "" });
async function pt(t, e) {
  if (am) return !1;
  am = !0;
  let l = ke, a = !1;
  try {
    let n = await Va.post(t, { project: l, ...e });
    il.set(l, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? e.to : "" }, a = !0;
  } catch (n) {
    E.receipt = { words: n instanceof Va.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? e.press : "" }, Za(l);
  }
  return am = !1, _w(E.receipt.words), Z(), a;
}
async function Tt(t, e, l = {}) {
  await pt("live_move", { tickets: t, to: e, ...l }) && (E.picked.clear(), t.includes(E.open) ? ta() : Z());
}
var ju = async (t, e) => {
  try {
    await Va.post(e ? "resume" : "pause", t);
  } catch (l) {
    E.receipt = { words: l.message, bad: !0 };
  }
  Za(ke), Z();
}, Ty = () => Bt().running || [], ic = () => [...Ty().map((t) => [t.id, t.tickets]), ...Bt().builds.map((t) => [t.id, t.tickets]), ["backlog", Bt().backlog]], Al = () => [...Ty(), ...Bt().builds], Gu = (t) => ic().find(([, e]) => e.some((l) => l.id === t))?.[0], Xu = (t) => ic().find(([e]) => e === t)?.[1] || [];
function cc(t, e) {
  let l = Gu(t), a = Xu(l), n = a.findIndex((c) => c.id === t), u = n + e;
  if (u < 0 || u >= a.length) return;
  let i = a[e < 0 ? u : u + 1]?.id;
  Tt([t], l, i ? { before: i } : {});
}
function ds(t, e) {
  e ? E.picked.add(t) : E.picked.delete(t), Z();
}

// screens/plan/parts.jsx
var Qu = D(H(), 1);
function Ka(t, e, l, a) {
  let n = l.filter(Boolean).map(([u, i, c]) => ({ label: u, "data-f": c, run: () => {
    i(), Z();
  } }));
  return a ? /* @__PURE__ */ (0, Qu.jsxs)(On, { label: e, items: n, className: "btn", "data-f": t, children: [
    a,
    /* @__PURE__ */ (0, Qu.jsx)(ll, {})
  ] }) : /* @__PURE__ */ (0, Qu.jsx)(On, { label: e, items: n, "data-f": t });
}
var Dl = ({ into: t, name: e, f: l, rows: a, onWords: n, ...u }) => /* @__PURE__ */ (0, Qu.jsx)(Fi, { rows: a, "data-f": l, value: t[e], onChange: (i) => {
  t[e] = i, n ? n() : Z();
}, ...u }), fm = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as ea from "../live-rules.js";
var x = D(H(), 1), Mw = (t) => (e) => {
  e.dataTransfer.setData("text/plain", `ticket:${t}`), e.dataTransfer.effectAllowed = "move";
}, dm = (t) => {
  let [e, l] = String(t.dataTransfer.getData("text/plain")).split(":");
  return e === "ticket" ? l : "";
}, Ey = (t) => t?.querySelectorAll(".grip").forEach((e) => e.setAttribute("draggable", "true")), rm = (t, e) => t.currentTarget.parentNode.classList[e ? "add" : "remove"]("drop-here"), zy = (t) => ({ picked: E.picked.has(t.id), onPick: (e) => ds(t.id, e), pickLabel: `Select ${t.title}` });
function Oy({ t, list: e }) {
  let l = e === "backlog" ? null : Bt().builds.find((u) => u.id === e), a = [...Al().map((u) => [u.name, () => Tt([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => Tt([t.id], "new"), `add:${t.id}:new`]], n = !l && !E.selecting && !t.minutes && (Al().length ? Ka(`add:${t.id}`, `Add ${t.title} to a build`, a, "Add to\u2026") : /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `start:${t.id}`, onClick: () => Tt([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, x.jsx)(
    Ze,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, x.jsx)(xa, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [ea.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? ea.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && zy(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? ds(t.id, !E.picked.has(t.id)) : Dn(t.id);
      },
      draggable: !0,
      onDragStart: Mw(t.id),
      onDragOver: (u) => {
        u.preventDefault(), rm(u, !0);
      },
      onDragLeave: (u) => rm(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), rm(u, !1);
        let i = dm(u);
        i && i !== t.id && Tt([i], e, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), cc(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var kw = { merged: /* @__PURE__ */ (0, x.jsx)(xa, { state: "done" }), building: /* @__PURE__ */ (0, x.jsx)(wn, {}), held: /* @__PURE__ */ (0, x.jsx)(Tn, {}) };
function _y({ t, b: e }) {
  return /* @__PURE__ */ (0, x.jsx)(
    Ze,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, x.jsx)(xa, { state: "paused" }) : kw[t.state] || /* @__PURE__ */ (0, x.jsx)(xa, { state: "todo" }),
      why: [ea.state(t, e), ea.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && Dn(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && zy(t),
      current: E.open === t.id,
      onOpen: () => Dn(t.id)
    }
  );
}
var Cy = ({ t }) => !t.tried && /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `right:${t.id}`, onClick: () => pt("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `wrong:${t.id}`, onClick: () => pt("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), Ay = (t) => (e, l, a) => () => {
  E.edit = { ticket: t.id, mode: e, name: l, text: a, was: { title: t.title, text: t.text } }, Z();
}, Dy = (t) => Object.entries(ea.LABELS).filter(([e]) => e !== t.type).map(([e, l]) => [`Label: ${l}`, () => pt("live_edit", { ticket: t.id, label: e }), `lb:${e}`]);
function Bw(t, e, l) {
  let a = Xu(e), n = a.findIndex((f) => f.id === t.id), u = l ? a.slice(n).map((f) => f.id) : [], i = Al().filter((f) => f.id !== e), c = l && Bt().builds.at(-1) === l, o = [
    ...i.map((f) => [f.name, () => Tt([t.id], f.id), `to:${f.id}`]),
    l && c && a.length > 1 && ["A follow-up build", () => Tt([t.id], "new", { after: e }), "tonext"],
    !l && ["A new build", () => Tt([t.id], "new"), "tonew"],
    l && ["Backlog", () => Tt([t.id], "backlog", { top: !0 }), "toback"]
  ], s = Ay(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => Tt([t.id], e, { top: !0 }), "top"],
      n > 0 && ["Move up", () => cc(t.id, -1), "up"],
      n < a.length - 1 && ["Move down", () => cc(t.id, 1), "down"],
      ["Split in two", s("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      l && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => Tt(u, "new", { after: e }), "here"],
      ...Dy(t),
      ["Drop", () => pt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
      /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `editw:${t.id}`, onClick: s("edit", t.title, t.text), children: "Edit" }),
      Ka(`v:${t.id}`, `Move ${t.title}`, o, l ? "Move" : "Add to")
    ] })
  };
}
function Rw(t, e) {
  let l = Ay(t), a = t.held && /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
      a,
      /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, x.jsx)(Cy, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
        a,
        /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => ju({ task: t.task }, t.paused), "pause"],
        ["Edit words", l("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `stop:${t.id}`, onClick: () => pt("live_stop", { build: e.id, ticket: t.id }), children: `Stop and move to ${e.follow}` })
    };
  let n = [
    ...Al().filter((c) => c.id !== e.id).map((c) => [c.name, () => Tt([t.id], c.id), `to:${c.id}`]),
    ["A follow-up build", () => Tt([t.id], "new", { after: e.id }), "tonext"],
    ["Backlog", () => Tt([t.id], "backlog", { top: !0 }), "toback"]
  ], u = e.tickets.findIndex((c) => c.id === t.id), i = e.tickets.slice(u).filter((c) => ["waiting", "new", "held"].includes(c.state)).map((c) => c.id);
  return {
    words: a,
    more: [
      ["Split in two", l("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => Tt(i, "new", { after: e.id }), "here"],
      ...Dy(t),
      ["Drop", () => pt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
      /* @__PURE__ */ (0, x.jsx)(O, { "data-f": `editw:${t.id}`, onClick: l("edit", t.title, t.text), children: "Edit" }),
      Ka(`v:${t.id}`, `Move ${t.title}`, n, "Move")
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
  let { t: a, running: n, build: u, key: i, finished: c } = t, o = E.edit?.ticket === a.id, s = c ? { words: /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: ea.state({ ...a, state: "merged" }, c) }), more: [], acts: a.tried ? null : /* @__PURE__ */ (0, x.jsx)(Cy, { t: a }) } : n ? Rw(a, n) : Bw(a, i, u);
  return /* @__PURE__ */ (0, x.jsx)(
    Qe,
    {
      title: a.title,
      onClose: ta,
      actions: !o && s.more.some(Boolean) ? Ka(`m:${a.id}`, `More for ${a.title}`, s.more) : null,
      foot: !o && /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
        s.acts,
        /* @__PURE__ */ (0, x.jsx)(O, { variant: "quiet", "data-f": "talkpane", onClick: l, children: "Talk to the lead" })
      ] }),
      children: /* @__PURE__ */ (0, x.jsxs)("div", { className: "reading", children: [
        /* @__PURE__ */ (0, x.jsxs)("p", { className: "meta", children: [
          e,
          " \xB7 ",
          t.where
        ] }),
        o ? /* @__PURE__ */ (0, x.jsx)(Uw, { t: a }) : /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
          /* @__PURE__ */ (0, x.jsx)("p", { children: a.text || "No words yet." }),
          s.words
        ] })
      ] })
    }
  );
}
function Uw({ t }) {
  let e = E.edit.mode === "split", l = E.edit;
  return /* @__PURE__ */ (0, x.jsxs)("form", { className: "lp-more", onSubmit: async (n) => {
    n.preventDefault();
    let u = l.name.trim(), i = l.text.trim();
    if (!u || e && !i) {
      E.receipt = { words: e ? "Both parts need a title." : "A ticket needs a title.", bad: !0 }, Z();
      return;
    }
    let c = e ? null : { ...u !== l.was.title && { title: u }, ...i !== l.was.text.trim() && { text: i } };
    if (c && !Object.keys(c).length) {
      E.edit = null, Z();
      return;
    }
    await pt(e ? "live_split" : "live_edit", { ticket: t.id, ...e ? { first: u, second: i } : c }) && (E.edit = null, Z());
  }, children: [
    /* @__PURE__ */ (0, x.jsxs)("label", { children: [
      /* @__PURE__ */ (0, x.jsx)("span", { className: "muted", children: e ? "First part" : "Title" }),
      /* @__PURE__ */ (0, x.jsx)(Dl, { into: l, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, x.jsxs)("label", { children: [
      /* @__PURE__ */ (0, x.jsx)("span", { className: "muted", children: e ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, x.jsx)(Dl, { into: l, name: "text", f: "edit:text", rows: e ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, x.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, x.jsx)(O, { "data-f": "editok", variant: "go", type: "submit", children: e ? "Split" : "Save" }),
      /* @__PURE__ */ (0, x.jsx)(O, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, Z();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var w = D(H(), 1);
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
        n && n !== u && Tt([n], e, u ? { before: u } : {});
      },
      children: t.length ? t.map((a) => /* @__PURE__ */ (0, w.jsx)(Oy, { t: a, list: e }, a.id)) : /* @__PURE__ */ (0, w.jsx)("li", { className: "muted", children: l })
    }
  );
}
var oc = () => {
  E.panel = null, Z();
}, Ry = (t) => /* @__PURE__ */ (0, w.jsx)(O, { "data-f": t, variant: "quiet", onClick: oc, children: "Keep it as it is" }), Uy = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([e, l]) => /* @__PURE__ */ (0, w.jsx)(Ve, { radio: !0, name: "lp-to", "data-f": `to:${e}`, checked: E.panel.to === e, onChange: () => {
  E.panel.to = e, Z();
}, children: l }, e));
function qw({ b: t }) {
  let e = E.panel, l = Ct.plural(t.tickets.length);
  return /* @__PURE__ */ (0, w.jsxs)($e, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `Nothing has merged. ${l} not started.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${l}, goes` }),
      Uy("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await pt("live_cancel", { build: t.id, to: e.to }) && oc();
      }, children: "Cancel the build" }),
      Ry("keepit")
    ] })
  ] });
}
function Lw({ b: t }) {
  let e = E.panel, l = (i) => t.tickets.filter((c) => c.state === i).length, a = l("merged"), n = l("building"), u = t.tickets.length - a - n;
  return /* @__PURE__ */ (0, w.jsxs)($e, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: a ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: [a ? `${Ct.plural(a)} merged, and stay merged.` : "Nothing has merged.", n ? `${Ct.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${Ct.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${Ct.plural(n + u)}, goes` }),
      Uy(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await pt("live_finish", { build: t.id, to: e.to }) && oc();
      }, children: a ? "Finish here" : "Cancel the build" }),
      Ry("keepit")
    ] })
  ] });
}
function Yw({ b: t }) {
  let e = E.edit;
  return /* @__PURE__ */ (0, w.jsxs)($e, { onSubmit: async (l) => {
    l.preventDefault(), await pt("live_rename", { build: t.id, name: e.name, outcome: e.outcome }) && (E.edit = null, Z());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Dl, { into: e, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, w.jsx)(Dl, { into: e, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, Z();
      }, children: "Not now" })
    ] })
  ] });
}
function Hy({ b: t }) {
  let e = Bt().backlog, l = t.review ? t.review.look : t.look;
  if (!e.length || l === "looking" || l === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, w.jsx)(ht, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, Z();
  }, children: "+ Add from the backlog" }) });
  let a = E.picking.ids;
  return /* @__PURE__ */ (0, w.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, w.jsx)("ul", { children: e.map((n) => /* @__PURE__ */ (0, w.jsx)("li", { children: /* @__PURE__ */ (0, w.jsxs)(Ve, { "data-f": `p:${n.id}`, checked: a.has(n.id), onChange: (u) => {
      u ? a.add(n.id) : a.delete(n.id), Z();
    }, children: [
      /* @__PURE__ */ (0, w.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, w.jsxs)("span", { className: "muted", children: [
        " ",
        Ct.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = e.filter((u) => a.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? Tt(n, t.id) : Z();
      }, children: a.size ? `Add ${a.size}` : "Add" }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, Z();
      }, children: "Not now" })
    ] })
  ] });
}
function xy(t, e) {
  let l = !e && !Bt().running?.length, a = () => pt("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `start:${t.id}`, variant: l ? "needs" : void 0, onClick: () => pt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `review:${t.id}`, variant: "go", onClick: a, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `plan:${t.id}`, variant: "needs", onClick: a, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `retry:${t.id}`, onClick: a, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", Z(), fm(`reply:${t.id}`)?.focus();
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
    await pt("live_answer", { build: t.id, words: l }) && (E.answering = null, E.words = "", Z());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Dl, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var Ly = (t) => () => {
  let e = Yt.kept.design_sets.get(t.design.set);
  e && Hw(e, t.design.key);
}, Yy = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], jw = (t, e) => /* @__PURE__ */ (0, w.jsx)(ht, { "data-f": e, onClick: () => {
  location.hash = By(t);
}, children: "Open its chat" }), Gw = "The design is being changed. This build waits for your sign-off.", jy = (t) => t.redesign && /* @__PURE__ */ (0, w.jsxs)("p", { className: "muted", children: [
  Gw,
  " ",
  jw(t.design_chat, `signat:${t.id}`)
] });
function Gy({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let e = Al().filter((l) => l.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, w.jsxs)($e, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: Ct.redesign(e) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `redo:${t.id}`, onClick: async () => {
        await pt("live_redesign", { build: t.id }) && oc();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: oc, children: "Keep the design" })
    ] })
  ] });
}
function Xw({ b: t }) {
  if (!t.gone?.length) return null;
  let e = Ct.without(t), l = t.gone.length === 1 && Bt().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((c) => c.id === t.gone[0].id)), a = async (u) => {
    await pt("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, Z());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, w.jsxs)($e, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(Jl, {}),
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
      /* @__PURE__ */ (0, w.jsx)(Dl, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, Z();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? a(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, Z());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `putback:${t.id}`, onClick: () => pt("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => ky(ke, Yt), children: "Talk about it" })
    ] })
  ] });
}
function Qw({ b: t }) {
  if (!t.ask) return null;
  let e = t.tickets.filter((a) => a.state === "held"), l = Bt().builds[0];
  return /* @__PURE__ */ (0, w.jsxs)($e, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(Jl, {}),
      " ",
      `${t.name} takes ${Ct.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `${Ct.plural(e.length)} more than you agreed to: ${e.map((a) => a.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => pt("live_keep", { build: t.id }), children: `Keep, about ${Ct.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `putnext:${t.id}`, onClick: () => Tt(e.map((a) => a.id), l ? l.id : "new", l ? { top: !0 } : { after: t.id }), children: l ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => ky(ke, Yt), children: "Talk about it" })
    ] })
  ] });
}
var Vw = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, w.jsx)(Jl, {});
function Xy({ b: t, index: e }) {
  let l = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      !l && /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, w.jsx)(Vw, { b: t }),
        " ",
        Ct.status(t, e, xw)
      ] }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, w.jsx)(ht, { "data-f": `design:${t.id}`, onClick: Ly(t), children: "Design" }),
        !t.redesign && xy(t, e),
        Ka(`b:${t.id}`, `More for ${t.name}`, [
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
    l ? /* @__PURE__ */ (0, w.jsx)(Yw, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Ct.reason(t) }),
    jy(t),
    /* @__PURE__ */ (0, w.jsx)(qy, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(Gy, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(qw, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(hm, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, w.jsx)(Hy, { b: t })
  ] });
}
var pm = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `review:${t.id}`, variant: "go", onClick: () => pt("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function Qy({ b: t }) {
  let e = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, l = t.tickets.some((a) => a.state === "merged");
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsx)("span", { className: "lp-count", children: Ct.running(t) }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `restart:${t.id}`, onClick: () => pt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        pm(t) || ["question", "plan", "failed"].includes(e.look) && xy(e, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, w.jsx)(O, { "data-f": `pause:${t.id}`, onClick: () => ju({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        Ka(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => ju({ stream: t.stream }, t.paused), `pause:${t.id}`],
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
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(Lw, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(Xw, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, w.jsx)(Qw, { b: t }),
    /* @__PURE__ */ (0, w.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((a) => /* @__PURE__ */ (0, w.jsx)(_y, { t: a, b: t }, a.id)) }),
    /* @__PURE__ */ (0, w.jsx)(Hy, { b: t })
  ] });
}

// screens/plan/screen.jsx
var M = D(H(), 1);
function Kw({ project: t }) {
  let e = (0, Vy.useReducer)((a) => a + 1, 0)[1], l = cm(t);
  return /* @__PURE__ */ (0, M.jsxs)("form", { className: "lp-adder", onSubmit: async (a) => {
    a.preventDefault();
    let n = l.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await pt("live_add", { title: n, ...l.label && { label: l.label } }) && (om(t), Z());
  }, children: [
    /* @__PURE__ */ (0, M.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, M.jsx)(Dl, { into: l, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: e }),
      /* @__PURE__ */ (0, M.jsx)(O, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, M.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !l.title, children: Object.entries($a.LABELS).map(([a, n]) => /* @__PURE__ */ (0, M.jsx)(O, { "data-f": `new:${a}`, "aria-pressed": l.label === a, onClick: () => {
      l.label = l.label === a ? "" : a, Z();
    }, children: n }, a)) })
  ] });
}
function $w() {
  let t = Bt()?.builds ? ic().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], e = t.map((n) => n.id), l = e.length ? Gu(e[0]) : "", a = !l || l === "backlog" ? [] : Xu(l).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, M.jsx)(Kd, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    /* @__PURE__ */ (0, M.jsx)(O, { "data-f": "selnew", variant: "go", onClick: () => Tt(e, "new", l === "backlog" ? {} : { after: l }), children: l === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    Al().filter((n) => e.some((u) => Gu(u) !== n.id)).map((n) => /* @__PURE__ */ (0, M.jsx)(O, { "data-f": `sel-to:${n.id}`, onClick: () => Tt(e, n.id), children: `To ${n.name}` }, n.id)),
    e.some((n) => Gu(n) !== "backlog") && /* @__PURE__ */ (0, M.jsx)(O, { "data-f": "selback", onClick: () => Tt(e, "backlog", { top: !0 }), children: "To backlog" }),
    a.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, M.jsx)(ht, { "data-f": "selallnew", onClick: () => {
      a.forEach((n) => E.picked.add(n.id)), Z();
    }, children: `Select all ${a.length} new features` }),
    /* @__PURE__ */ (0, M.jsx)(ht, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), Z();
    }, children: "Clear" })
  ] }) });
}
function Jw({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, M.jsx)("section", { className: "group", children: t.map((e) => /* @__PURE__ */ (0, M.jsxs)("div", { "data-build": e.id, children: [
    /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${e.id}`, "aria-expanded": E.shown === e.id, onClick: () => {
      E.shown = E.shown === e.id ? "" : e.id, Z();
    }, children: `${e.name}, finished. ${e.note}` }),
    E.shown === e.id && /* @__PURE__ */ (0, M.jsx)("ul", { children: e.tickets.map((l) => /* @__PURE__ */ (0, M.jsx)(Ze, { id: l.id, name: l.title, "data-f": `t:${l.id}`, mark: /* @__PURE__ */ (0, M.jsx)(xa, { state: "done" }), why: $a.state({ ...l, state: "merged" }, e), tone: "muted", current: E.open === l.id, onOpen: () => Dn(l.id) }, l.id)) })
  ] }, e.id)) }) : null;
}
function Ww() {
  let t = Bt(), e = t.running || [], l = t.finished || [];
  return !t.builds.length && !e.length && !t.backlog.length && !t.dropped.length && !l.length ? /* @__PURE__ */ (0, M.jsx)(Zd, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    e.map((a) => /* @__PURE__ */ (0, M.jsx)(Qy, { b: a }, `running-${a.id}`)),
    t.builds.map((a, n) => /* @__PURE__ */ (0, M.jsx)(Xy, { b: a, index: n }, `build-${a.id}`)),
    /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, M.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, M.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "lp-count", children: `${$a.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, M.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, M.jsx)(hm, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, M.jsx)(Jw, { done: l }, "finished"),
    t.dropped.length > 0 && /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", children: [
      /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": "dropped", "aria-expanded": E.dropped, onClick: () => {
        E.dropped = !E.dropped, Z();
      }, children: `Dropped, ${t.dropped.length}` }),
      E.dropped && /* @__PURE__ */ (0, M.jsx)("ul", { children: t.dropped.map((a) => /* @__PURE__ */ (0, M.jsxs)("li", { className: "lp-dropped", children: [
        /* @__PURE__ */ (0, M.jsx)("span", { children: a.title }),
        /* @__PURE__ */ (0, M.jsx)(ht, { "data-f": `back:${a.id}`, onClick: () => pt("live_put_back", { ticket: a.id }), children: "Put back" })
      ] }, a.id)) })
    ] }, "dropped")
  ] });
}
function Fw() {
  let t = Bt(), e = $a.waiting(t.builds, t.running || []);
  return e.length ? /* @__PURE__ */ (0, M.jsxs)(O, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % e.length, Z(), document.getElementById("screens")?.querySelector(`[data-build="${e[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, M.jsx)(Jl, {}),
    ` ${e.length} ${e.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function Iw({ project: t, name: e, needs: l }) {
  if (!_n()) return /* @__PURE__ */ (0, M.jsx)("h1", { children: e });
  let a = [...Yt.kept.projects.values()].map((n) => ({
    label: n.name,
    href: Yu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: l(n.id) ? /* @__PURE__ */ (0, M.jsx)(Jl, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, M.jsx)("h1", { children: /* @__PURE__ */ (0, M.jsxs)(On, { label: `Project: ${e}`, items: a, className: "lp-pick", "data-f": "pick", children: [
    e,
    /* @__PURE__ */ (0, M.jsx)(ll, {})
  ] }) });
}
function Zy({ project: t, needs: e }) {
  let l = Yt.kept.projects.get(t)?.name || "", a = Bt(), n = E.receipt, u = !!a?.builds, i = () => Zw(t, Yt), c = u && E.open ? mm(E.open) : null;
  return u && E.open && !c && queueMicrotask(() => {
    E.open && Bt()?.builds && !mm(E.open) && ta();
  }), /* @__PURE__ */ (0, M.jsxs)(
    Fl,
    {
      name: `plan:${t}`,
      side: Ol,
      bar: Ru,
      kind: "ticket",
      head: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        /* @__PURE__ */ (0, M.jsx)(Iw, { project: t, name: l, needs: e }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "spacer" }),
        u && (a.builds.length > 0 || a.backlog.length > 0) && /* @__PURE__ */ (0, M.jsx)(ht, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), Z();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, M.jsx)(Fw, {}),
        /* @__PURE__ */ (0, M.jsx)(O, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: _n() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (Yt.down || n) && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        _l(Yt),
        n && /* @__PURE__ */ (0, M.jsxs)(Ii, { action: n.press ? /* @__PURE__ */ (0, M.jsx)(ht, { "data-f": "undo", onClick: () => pt("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, M.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, M.jsx)("span", { children: n.words }),
          n.joined && pm(a?.running?.find((o) => o.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, M.jsx)($w, {}),
      opened: c ? /* @__PURE__ */ (0, M.jsx)(My, { found: c, project: l, talk: i }, c.t.id) : null,
      children: [
        a?.problem && /* @__PURE__ */ (0, M.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, M.jsxs)("span", { children: [
          a.problem,
          " ",
          /* @__PURE__ */ (0, M.jsx)(ht, { "data-f": "again", onClick: () => {
            Za(t), Z();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
          /* @__PURE__ */ (0, M.jsx)(Kw, { project: t }),
          /* @__PURE__ */ (0, M.jsx)(Ww, {})
        ] }) : !a && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/settings/screen.jsx
import * as Em from "../alerts.js";
import * as L from "../settings.js";

// screens/settings/laptop.jsx
var Jy = D(Zt(), 1);
import * as kl from "../alerts.js";
import * as et from "../settings.js";
import * as sc from "../setup.js";

// screens/settings/parts.jsx
import * as Ot from "../settings.js";
var tt = D(H(), 1), vm = (...t) => t.filter(Boolean).join(" "), ms = () => /* @__PURE__ */ (0, tt.jsxs)("span", { className: "unsaved", children: [
  /* @__PURE__ */ (0, tt.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }),
  "not saved"
] }), Mn = (t, e) => Ot.edits.get(t)?.[e] != null, Ml = (t, e) => Mn(t, e) && /* @__PURE__ */ (0, tt.jsx)(ms, {});
function la({ scope: t, field: e }) {
  let l = Ot.ui.wrong[t]?.[e];
  return l ? /* @__PURE__ */ (0, tt.jsx)("p", { className: "trouble", role: "alert", id: `why-${e}`, children: l }) : null;
}
var hs = (t, e) => Ot.ui.wrong[t]?.[e] ? { "aria-invalid": "true", "aria-describedby": `why-${e}` } : {}, me = ({ title: t, id: e, children: l }) => /* @__PURE__ */ (0, tt.jsxs)("section", { className: "lp-part", id: e, children: [
  t && /* @__PURE__ */ (0, tt.jsx)("h3", { children: t }),
  l
] }), jt = ({ children: t }) => /* @__PURE__ */ (0, tt.jsx)("p", { className: "hint", children: t }), ps = ({ f: t, id: e, title: l, open: a, unsaved: n }) => /* @__PURE__ */ (0, tt.jsx)("h3", { children: /* @__PURE__ */ (0, tt.jsxs)("button", { type: "button", className: "fold-head", "data-f": t, "aria-expanded": a, onClick: () => Ot.fold(e, a), children: [
  l,
  n && /* @__PURE__ */ (0, tt.jsx)(ms, {}),
  /* @__PURE__ */ (0, tt.jsx)(ll, {})
] }) }), Pw = (t) => Array.isArray(t) ? t.map((e, l) => e.code ? /* @__PURE__ */ (0, tt.jsx)("code", { children: e.code }, l) : e) : t, vs = ({ field: t, about: e }) => e ? /* @__PURE__ */ (0, tt.jsx)("p", { className: "hint", id: `hint-${t}`, children: Pw(e) }) : null;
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
      ...hs(e, l),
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
function Vu({ context: t, scope: e, field: l, label: a, about: n = Ot.HINTS[l]?.[0], ...u }) {
  return /* @__PURE__ */ (0, tt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, tt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, tt.jsxs)("span", { className: "label", children: [
        a,
        Ml(e, l)
      ] }),
      /* @__PURE__ */ (0, tt.jsx)(gm, { context: t, scope: e, field: l, ...u })
    ] }),
    /* @__PURE__ */ (0, tt.jsx)(la, { scope: e, field: l }),
    /* @__PURE__ */ (0, tt.jsx)(vs, { field: l, about: n })
  ] });
}
function aa({ scope: t, field: e, label: l, options: a, about: n, now: u = Ot.valueOf(t, e), pick: i = (c) => Ot.change(t, e, c) }) {
  return /* @__PURE__ */ (0, tt.jsxs)("fieldset", { className: "set", ...hs(t, e), children: [
    /* @__PURE__ */ (0, tt.jsxs)("legend", { className: "label", children: [
      l,
      Ml(t, e)
    ] }),
    /* @__PURE__ */ (0, tt.jsx)("div", { className: "segmented", children: a.map(([c, o, s]) => /* @__PURE__ */ (0, tt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, tt.jsx)("input", { type: "radio", name: `${t}${e}`, value: c, checked: c === u, disabled: !!s, "data-f": `${t}${e}${c}`, onChange: () => i(c) }),
      /* @__PURE__ */ (0, tt.jsx)("span", { children: o })
    ] }, c)) }),
    /* @__PURE__ */ (0, tt.jsx)(la, { scope: t, field: e }),
    [n].flat().filter(Boolean).map((c) => /* @__PURE__ */ (0, tt.jsx)(jt, { children: c }, c))
  ] });
}
function gs({ scope: t, field: e, options: l, className: a, ...n }) {
  return /* @__PURE__ */ (0, tt.jsx)("select", { className: vm("field", a), "data-f": `${t}${e}`, ...hs(t, e), ...n, value: Ot.valueOf(t, e) ?? "", onChange: (u) => Ot.change(t, e, u.target.value), children: l.map(([u, i]) => /* @__PURE__ */ (0, tt.jsx)("option", { value: u, children: i }, u)) });
}
function ys({ scope: t, field: e, label: l, about: a, off: n = !1 }) {
  let u = Ot.valueOf(t, e) === "yes" && !n;
  return /* @__PURE__ */ (0, tt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, tt.jsxs)(Ve, { checked: u, disabled: n, "data-f": `${t}${e}`, hint: a, ...hs(t, e), onChange: () => Ot.change(t, e, u ? "no" : "yes"), children: [
      l,
      Ml(t, e)
    ] }),
    /* @__PURE__ */ (0, tt.jsx)(la, { scope: t, field: e })
  ] });
}

// screens/settings/laptop.jsx
var _ = D(H(), 1), { LAPTOP: vt, WORK: Ky, USUAL: tT } = et;
function eT() {
  let { mode: t } = globalThis;
  return /* @__PURE__ */ (0, _.jsx)(me, { title: "How ae looks", children: /* @__PURE__ */ (0, _.jsx)(
    aa,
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
function lT() {
  let { on: t, shut: e, how: l, why: a, still: n, example: u, kinds: i } = kl.shownNow();
  return /* @__PURE__ */ (0, _.jsxs)(me, { title: "Alerts", children: [
    /* @__PURE__ */ (0, _.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, _.jsx)("p", { className: "label", children: t ? "Alerts are on" : e ? /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
        /* @__PURE__ */ (0, _.jsx)("span", { className: "words-bad", children: "! " }),
        "Alerts are blocked"
      ] }) : "Alerts are off" }),
      /* @__PURE__ */ (0, _.jsx)(jt, { children: a }),
      e && l === "denied" ? /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
        /* @__PURE__ */ (0, _.jsx)(O, { "data-f": "alertscheck", onClick: kl.check, children: "Check again" }),
        n && /* @__PURE__ */ (0, _.jsx)("p", { className: "hint", role: "status", children: "Checked just now: this browser still blocks them." })
      ] }) : l !== "none" && (t ? /* @__PURE__ */ (0, _.jsx)(O, { "data-f": "alertsoff", onClick: kl.turnOff, children: "Turn them off" }) : /* @__PURE__ */ (0, _.jsx)(O, { variant: "go", "data-f": "alertson", onClick: kl.turnOn, children: "Turn them on" })),
      u && /* @__PURE__ */ (0, _.jsxs)("div", { className: "note-box", role: "status", children: [
        /* @__PURE__ */ (0, _.jsx)("small", { children: "How one looks, from your computer:" }),
        /* @__PURE__ */ (0, _.jsx)("b", { children: "Alerts are on" }),
        /* @__PURE__ */ (0, _.jsx)("span", { children: "This is how one looks." })
      ] })
    ] }),
    t && /* @__PURE__ */ (0, _.jsxs)("fieldset", { className: "set", children: [
      /* @__PURE__ */ (0, _.jsx)("legend", { className: "label", children: "Tell me when" }),
      i.map(({ id: c, name: o, about: s, checked: f }) => /* @__PURE__ */ (0, _.jsx)(Ve, { checked: f, "data-f": `alert${c}`, hint: s, onChange: () => kl.flip(c), children: o }, c)),
      /* @__PURE__ */ (0, _.jsx)(jt, { children: "Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb." })
    ] }),
    /* @__PURE__ */ (0, _.jsx)(jt, { children: "Saved at once, for this browser only." })
  ] });
}
var aT = () => /* @__PURE__ */ (0, _.jsxs)("div", { className: "note-box", children: [
  /* @__PURE__ */ (0, _.jsxs)("p", { children: [
    /* @__PURE__ */ (0, _.jsx)("b", { children: sc.CANT.title }),
    sc.CANT.what
  ] }),
  /* @__PURE__ */ (0, _.jsxs)("details", { children: [
    /* @__PURE__ */ (0, _.jsx)("summary", { children: sc.CANT.how }),
    /* @__PURE__ */ (0, _.jsx)("ol", { className: "numbered", children: sc.CANT.steps.map((t) => /* @__PURE__ */ (0, _.jsx)("li", { children: t }, t)) })
  ] })
] });
function Wy({ context: t }) {
  let { most: e, folder_note: l, screens_note: a } = et.told.get(vt);
  return /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)(eT, {}),
    /* @__PURE__ */ (0, _.jsx)(lT, {}),
    /* @__PURE__ */ (0, _.jsxs)(me, { title: "This laptop", children: [
      /* @__PURE__ */ (0, _.jsx)(Vu, { context: t, scope: vt, field: "agents_at_once", label: "Agents at once", about: `Over all projects. ${e} at most.`, inputMode: "numeric", short: !0 }),
      /* @__PURE__ */ (0, _.jsx)(Vu, { context: t, scope: vt, field: "projects_folder", label: "Projects folder", about: `Where your repos are. A whole path, or one starting with ~.${l ? ` ${l}` : ""}` }),
      a && /* @__PURE__ */ (0, _.jsx)(aT, {})
    ] })
  ] });
}
function nT() {
  let t = !et.toolOf("codex")?.there, e = t ? "claude,codex" : et.valueOf(vt, "reviewers"), l = et.valueOf(vt, "review_out"), [a, n] = e.split(",").map(et.labelOf);
  return /* @__PURE__ */ (0, _.jsxs)(me, { title: "Reviews", children: [
    /* @__PURE__ */ (0, _.jsx)(aa, { scope: vt, field: "reviewers", label: "Reviews by", now: e, options: [["codex,claude", t ? "Codex (not on this laptop)" : et.labelOf("codex"), t], ["claude,codex", et.labelOf("claude")]] }),
    /* @__PURE__ */ (0, _.jsx)(
      aa,
      {
        scope: vt,
        field: "review_out",
        label: "When the reviewer is out of usage",
        options: [["next", "Use the next one", t], ["wait", "Wait for it", t]],
        about: t ? "Only Claude Code is here, so there is no one to wait for." : l === "wait" ? `Reviews wait for ${a}, then go on by themselves.` : `${n} reviews instead. Risky work waits for ${a}.`
      }
    )
  ] });
}
function $y(t, e, l, a) {
  let n = `${t.name}.${e}.${l}`, u = e === "reviews" ? "by level" : tT[t.name]?.[e]?.[l] || "its own", i = [.../* @__PURE__ */ new Set([...t[`${l}s`], et.told.get(vt).values[n]])];
  return /* @__PURE__ */ (0, _.jsx)(
    gs,
    {
      scope: vt,
      field: n,
      options: i.map((c) => [c, c === "auto" ? `auto (${u})` : c]),
      "aria-label": `${t.label}, ${a}, ${l}`,
      className: Mn(vt, n) ? "edited" : ""
    }
  );
}
function uT() {
  return et.told.get(vt).tools.filter((t) => t.there || t.name !== "codex").map((t) => {
    let e = Ky.some(([l]) => (/* @__PURE__ */ new Set([...t.models, et.told.get(vt).values[`${t.name}.${l}.model`]])).size > 1);
    return /* @__PURE__ */ (0, _.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, _.jsx)("h4", { className: "label", children: `${t.label}${t.there ? "" : " (not on this laptop)"}` }),
      /* @__PURE__ */ (0, _.jsxs)("div", { className: "matrix", children: [
        /* @__PURE__ */ (0, _.jsx)("span", { className: "col-head" }),
        /* @__PURE__ */ (0, _.jsx)("span", { className: "col-head", children: e && "model" }),
        /* @__PURE__ */ (0, _.jsx)("span", { className: "col-head", children: "effort" }),
        Ky.map(([l, a, n]) => /* @__PURE__ */ (0, _.jsxs)(Jy.Fragment, { children: [
          /* @__PURE__ */ (0, _.jsxs)("span", { className: "label", children: [
            a,
            Ml(vt, `${t.name}.${l}.model`) || Ml(vt, `${t.name}.${l}.effort`)
          ] }),
          e ? $y(t, l, "model", a) : /* @__PURE__ */ (0, _.jsx)("span", { className: "none" }),
          $y(t, l, "effort", a),
          ["model", "effort"].map((u) => et.ui.wrong[vt]?.[`${t.name}.${l}.${u}`] && /* @__PURE__ */ (0, _.jsx)("div", { className: "under", children: /* @__PURE__ */ (0, _.jsx)(la, { scope: vt, field: `${t.name}.${l}.${u}` }) }, u)),
          t.name === "claude" && /* @__PURE__ */ (0, _.jsx)("p", { className: "hint under", children: n })
        ] }, l))
      ] }),
      !e && /* @__PURE__ */ (0, _.jsx)(jt, { children: `ae can't list ${t.label}'s models, so it picks its own.` })
    ] }, t.name);
  });
}
function iT() {
  return /* @__PURE__ */ (0, _.jsx)(me, { title: "Models and effort", children: et.chosenThemselves() ? /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)(uT, {}),
    /* @__PURE__ */ (0, _.jsx)(O, { "data-f": "bylevel", onClick: et.byLevel, children: "Go back to by level" })
  ] }) : /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)("p", { children: "ae picks them by the level of each ticket. Risky work gets the stronger model and more effort." }),
    /* @__PURE__ */ (0, _.jsx)(O, { "data-f": "choosemodels", onClick: et.chooseMyself, children: "Choose them myself" })
  ] }) });
}
function cT() {
  let t = et.told.get(vt).tools.map((a) => [a, `${a.name}.permissions`]).filter(([, a]) => et.told.get(vt).values[a] !== void 0);
  if (!t.length) return null;
  let e = t.some(([, a]) => Mn(vt, a)), l = et.unfolded.has(vt) || e || t.some(([, a]) => et.ui.wrong[vt]?.[a]);
  return /* @__PURE__ */ (0, _.jsxs)(me, { children: [
    /* @__PURE__ */ (0, _.jsx)(ps, { f: "terminal", id: vt, title: "Only for agents in a terminal", open: l, unsaved: e }),
    !l && /* @__PURE__ */ (0, _.jsx)(jt, { children: `${t.map(([a]) => a.label).join(" and ")}'s permissions.` }),
    l && /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
      /* @__PURE__ */ (0, _.jsx)(jt, { children: "No agent of this app goes by these." }),
      t.map(([a, n]) => /* @__PURE__ */ (0, _.jsx)(
        aa,
        {
          scope: vt,
          field: n,
          label: `${a.label}: permissions`,
          options: [["ask", "ask me"], ["auto", "auto"]],
          about: et.valueOf(vt, n) === "auto" ? "It decides what is safe, and asks about the rest." : "It asks before it changes files or runs commands."
        },
        n
      ))
    ] })
  ] });
}
function Fy() {
  let t = et.valueOf(vt, "tool");
  return /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)(nT, {}),
    /* @__PURE__ */ (0, _.jsx)(iT, {}),
    /* @__PURE__ */ (0, _.jsx)(me, { title: "Leads", children: /* @__PURE__ */ (0, _.jsx)(
      aa,
      {
        scope: vt,
        field: "tool",
        label: "The leads' AI tool",
        options: et.told.get(vt).tools.map((e) => [e.name, `${e.label}${e.there ? "" : " (not on this laptop)"}`, !e.there && e.name !== t]),
        about: ["Leads and builders run on it.", !et.toolOf(t)?.there && et.toolOf(t)?.install]
      }
    ) }),
    /* @__PURE__ */ (0, _.jsx)(cT, {})
  ] });
}

// screens/settings/phone.jsx
import { when as oT } from "../../kit.js";
import * as na from "../phone-settings.js";
var X = D(H(), 1), bs = (t, e, l, a, n, u) => /* @__PURE__ */ (0, X.jsx)(O, { variant: a, "data-f": e, disabled: !!na.ui.busy || t.down, onClick: () => na.press(l, u), children: n }), fc = (t) => /* @__PURE__ */ (0, X.jsx)("p", { className: "muted", children: t });
function ym(t) {
  let [e, ...l] = t.split(/(?<=\.) +/), a = l.length > 1 && l.pop();
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("p", { className: "trouble", role: "alert", children: [
      /* @__PURE__ */ (0, X.jsx)("b", { children: e }),
      l.length > 0 && ` ${l.join(" ")}`
    ] }),
    a && /* @__PURE__ */ (0, X.jsx)("p", { children: a })
  ] });
}
function sT({ context: t }) {
  let { said: e, busy: l, failed: a } = na.ui, n = a || e.problem, u = (i) => bs(t, "phonesetup", "phone_setup", "go", l === "phone_setup" ? "Setting up\u2026" : i);
  return n ? /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    ym(n),
    u("Try again")
  ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)("p", { children: "Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet." }),
    /* @__PURE__ */ (0, X.jsx)("p", { children: "This runs, once:" }),
    /* @__PURE__ */ (0, X.jsx)("pre", { children: e.command }),
    fc("It's never opened to the internet: ae doesn't use Funnel."),
    u("Set it up")
  ] });
}
function fT({ rows: t }) {
  let e = t.length + 8, l = t.flatMap((a, n) => [...a].map((u, i) => u === "1" ? `M${i} ${n}h1v1h-1z` : "")).join("");
  return /* @__PURE__ */ (0, X.jsxs)("svg", { className: "qr", viewBox: `-4 -4 ${e} ${e}`, role: "img", "aria-label": "A code for the phone's camera", shapeRendering: "crispEdges", children: [
    /* @__PURE__ */ (0, X.jsx)("rect", { x: "-4", y: "-4", width: e, height: e, fill: "#fff" }),
    /* @__PURE__ */ (0, X.jsx)("path", { fill: "#000", d: l })
  ] });
}
function rT({ context: t }) {
  let { code: e, address: l } = na.ui.said;
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)("p", { children: "Scan this with the phone's camera." }),
    /* @__PURE__ */ (0, X.jsx)(fT, { rows: e.qr }),
    /* @__PURE__ */ (0, X.jsxs)("p", { className: "muted", children: [
      "Or open ",
      /* @__PURE__ */ (0, X.jsx)("b", { children: l }),
      " on your phone and type"
    ] }),
    /* @__PURE__ */ (0, X.jsx)("p", { className: "codebig", children: e.code }),
    fc("It works once, for 5 minutes."),
    bs(t, "phonecancel", "phone_cancel", "quiet", "Cancel")
  ] });
}
var dT = (t) => new Date(t).toDateString() === (/* @__PURE__ */ new Date()).toDateString(), mT = (t) => dT(t) ? "Paired today." : `Paired ${new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long" })}.`;
function bm(t) {
  let e = na.ui.said.phones;
  return e.length > 0 && /* @__PURE__ */ (0, X.jsx)("ul", { className: "holdings", children: e.map((l) => /* @__PURE__ */ (0, X.jsxs)("li", { children: [
    /* @__PURE__ */ (0, X.jsxs)("span", { children: [
      /* @__PURE__ */ (0, X.jsx)("b", { children: l.name }),
      " ",
      /* @__PURE__ */ (0, X.jsxs)("span", { className: "muted", children: [
        mT(l.paired),
        " ",
        l.here ? "Here now." : `Last here at ${oT(l.seen)}.`
      ] })
    ] }),
    bs(t, `phoneremove${l.id}`, "phone_remove", void 0, "Remove", { id: l.id })
  ] }, l.id)) });
}
function hT({ context: t }) {
  let { said: e, failed: l, removed: a } = na.ui, n = e.phones.length > 0, u = (i, c) => bs(t, "phonepair", "phone_pair", i, c);
  return e.ran_out ? /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    bm(t),
    l && ym(l),
    /* @__PURE__ */ (0, X.jsx)("p", { children: "That code wasn't used in 5 minutes, so it no longer works." }),
    u("go", "Show a new code")
  ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    bm(t) || /* @__PURE__ */ (0, X.jsx)("p", { children: a ? "The phone was removed. It shows nothing of your work any more." : "No phone is paired." }),
    l && ym(l),
    u(n ? void 0 : "go", n ? "Pair another phone" : "Pair a phone"),
    fc("A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here."),
    fc("Your Mac does the work, so it has to be awake.")
  ] });
}
function Iy({ context: t }) {
  let { said: e } = na.ui;
  return e ? /* @__PURE__ */ (0, X.jsx)("div", { className: "lp-phone", children: e.code ? /* @__PURE__ */ (0, X.jsx)(rT, { context: t }) : e.ready ? /* @__PURE__ */ (0, X.jsx)(hT, { context: t }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)(sT, { context: t }),
    bm(t)
  ] }) }) : /* @__PURE__ */ (0, X.jsx)("div", { className: "lp-phone", children: fc("Looking at Tailscale.") });
}

// screens/settings/project.jsx
var Ss = D(Zt(), 1);
import * as a1 from "../../api.js";
import * as n1 from "../health.js";
import { homeless as pT, when as vT } from "../../kit.js";
import * as u1 from "../now-rules.js";
import * as q from "../settings.js";
import { seeing as gT, tried as yT } from "../../rules.js";
import * as Bn from "../setup.js";
import * as Nt from "../work-settings.js";
var g = D(H(), 1), Py = "what you said yes to. To change them, tell the lead.", Je = { main: "Main branch", check_command: "Checked with", page_command: "Starts the app", page_address: "Answers at", page_files: "The browser gets", page_setup: "Fetches what it needs", page_data: "Which files are your data", page_listen: "How its command takes the address and port", tickets_repo: "The repo for its tickets" };
function bT({ context: t, id: e, name: l, ask: a, asked: n }) {
  let { ui: u } = Nt, i = Nt.onIn(e), c = Nt.terminal(e), o = c.length === 1, s = t.down || u.going, f = Nt.atWork(e), v = (d, h) => u.failed?.id === e && u.failed.part === d && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `${h} ${u.failed.why}` });
  return /* @__PURE__ */ (0, g.jsxs)(me, { title: "Work", id: "at-work", children: [
    i ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on. " }),
        "Agents build here what you approve."
      ] }),
      u.asking === e ? /* @__PURE__ */ (0, g.jsxs)($e, { label: "Switch work off?", children: [
        /* @__PURE__ */ (0, g.jsxs)("p", { children: [
          /* @__PURE__ */ (0, g.jsx)("b", { children: `Switch work off in ${l}? ` }),
          f > 0 && `${f === 1 ? "The builder that's at work is" : `The ${f} at work are`} stopped. `,
          "Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again."
        ] }),
        /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
          /* @__PURE__ */ (0, g.jsx)(O, { "data-f": "nevermind", onClick: Nt.shut, children: "Never mind" }),
          /* @__PURE__ */ (0, g.jsx)(O, { "data-f": "workoffsure", disabled: s, onClick: () => Nt.switchOff(e), children: "Switch it off" })
        ] })
      ] }) : /* @__PURE__ */ (0, g.jsx)(O, { "data-f": "workoff", disabled: s, onClick: () => Nt.ask(e), children: "Switch work off" }),
      v("work", "Not switched off."),
      c.length > 0 && /* @__PURE__ */ (0, g.jsx)(jt, { children: `${Nt.names(c)} may still be open in a terminal. ae can't see what ${o ? "it does" : "they do"} there, or stop ${o ? "it" : "them"}: let ${o ? "it" : "them"} finish, or close ${o ? "it" : "them"}.` })
    ] }) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is off. " }),
        "You can talk to the lead, and nothing is built here."
      ] }),
      !n && /* @__PURE__ */ (0, g.jsx)(O, { "data-f": "asklead", disabled: s || !a, onClick: () => Nt.askLead(a), children: "Have the lead ask me" })
    ] }),
    /* @__PURE__ */ (0, g.jsxs)("div", { children: [
      /* @__PURE__ */ (0, g.jsxs)(ht, { muted: !0, "data-f": "holds", "aria-expanded": u.holds, onClick: Nt.holds, children: [
        "What holds an agent, and what doesn't",
        /* @__PURE__ */ (0, g.jsx)(ll, {})
      ] }),
      u.holds && /* @__PURE__ */ (0, g.jsx)("ul", { className: "bullets", children: Nt.held(e).map((d) => /* @__PURE__ */ (0, g.jsx)("li", { children: d }, d)) })
    ] })
  ] });
}
function ST({ context: t, id: e }) {
  let { ui: l } = Nt, a = Nt.foldersIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(me, { title: "Folders the lead may read", children: [
    a.length ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(jt, { children: "Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut." }),
      /* @__PURE__ */ (0, g.jsx)("ul", { className: "holdings", children: a.map((n, u) => /* @__PURE__ */ (0, g.jsxs)("li", { children: [
        /* @__PURE__ */ (0, g.jsx)("code", { children: pT(n) }),
        /* @__PURE__ */ (0, g.jsx)(O, { "data-f": `take${u}`, disabled: t.down || l.going, onClick: () => Nt.takeBack(e, n, u), children: "Take it back" })
      ] }, n)) })
    ] }) : /* @__PURE__ */ (0, g.jsx)(jt, { children: "None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here." }),
    l.failed?.id === e && l.failed.part === "folders" && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `Not taken back. ${l.failed.why}` }),
    l.took?.id === e && !a.includes(l.took.folder) && /* @__PURE__ */ (0, g.jsx)("p", { className: "hint folderhead", tabIndex: -1, role: "status", children: "Taken back. The lead asks again from its next look on. What it has read stays in its conversation." })
  ] });
}
var rc = (t) => /* @__PURE__ */ (0, g.jsx)("code", { children: t });
function Sm(t, e, l, a, n) {
  let u = Je[l], i = `${e}|${l}`, c = q.told.get(e).values[l] ?? "", o = q.ui.editing === i || !!q.ui.wrong[e]?.[l] || Mn(e, l), s = a ?? c, v = a != null && c !== a && (c || l === "check_command") && ["main", "check_command"].includes(l) && (l === "check_command" ? /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved here: ",
    c ? rc(c) : "nothing",
    ". Used when work is next switched on, if the lead names no check. To change it now, have the lead look again."
  ] }) : /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved for next time: ",
    rc(c),
    ". It counts once you switch work off and on again, unless the lead names another."
  ] }));
  if (o) {
    let d = q.valueOf(e, l);
    return /* @__PURE__ */ (0, g.jsxs)(Ss.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
      /* @__PURE__ */ (0, g.jsx)("dd", { children: /* @__PURE__ */ (0, g.jsxs)("div", { className: "edit", "data-key": i, children: [
        a != null && s !== d && /* @__PURE__ */ (0, g.jsxs)("small", { children: [
          "Now: ",
          s ? rc(s) : "nothing"
        ] }),
        l === "main" ? /* @__PURE__ */ (0, g.jsx)(wm, { id: e }) : /* @__PURE__ */ (0, g.jsx)(gm, { context: t, scope: e, field: l, "aria-label": u }),
        /* @__PURE__ */ (0, g.jsx)(la, { scope: e, field: l }),
        /* @__PURE__ */ (0, g.jsx)(vs, { field: l, about: q.HINTS[l][0] }),
        Ml(e, l),
        /* @__PURE__ */ (0, g.jsx)(ht, { "data-f": `cancel${i}`, onClick: () => q.cancel(e, l), children: "Cancel" })
      ] }) })
    ] }, l);
  }
  return /* @__PURE__ */ (0, g.jsxs)(Ss.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
    /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
      /* @__PURE__ */ (0, g.jsxs)("div", { className: "value", children: [
        s ? rc(s) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
        /* @__PURE__ */ (0, g.jsx)(ht, { "data-f": `change${i}`, "aria-label": `Change: ${u}`, onClick: () => q.opens(e, l), children: "Change" })
      ] }),
      n,
      v
    ] })
  ] }, l);
}
var kn = (t, e, l) => /* @__PURE__ */ (0, g.jsxs)(Ss.Fragment, { children: [
  /* @__PURE__ */ (0, g.jsx)("dt", { children: t }),
  /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
    e ? rc(e) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
    l
  ] })
] }, t);
function wm({ id: t }) {
  let e = q.told.get(t), l = ["hint-main", q.ui.wrong[t]?.main && "why-main"].filter(Boolean).join(" ");
  return /* @__PURE__ */ (0, g.jsx)(gs, { scope: t, field: "main", options: (e.branches.length ? e.branches : [e.values.main]).map((a) => [a, a]), "aria-label": Je.main, "aria-describedby": l });
}
function NT({ context: t, see: e }) {
  let l = Bn.pictureUrl(e, t.draw);
  return l ? /* @__PURE__ */ (0, g.jsx)("figure", { className: "shot small-shot", children: /* @__PURE__ */ (0, g.jsx)("img", { src: l, width: e.width, height: e.height, alt: "Picture of the app" }) }) : /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: Bn.noPicture(l) });
}
function wT(t, e) {
  let l = q.told.get(e), a = q.onIn(e), n = a || q.lastYes(e), u = q.askedOf(e), i = q.leadOf(e, n), c = { tell: t.tell }, o = () => Bn.tell(c, i, "Please look at how the project is set up again."), s = (R, k, C, it) => /* @__PURE__ */ (0, g.jsx)(O, { "data-f": R, variant: C, disabled: t.down || !i, onClick: k, children: it }), f = (R, k) => s("openchat", () => {
    location.hash = u1.talk(u?.conversation || n.outcome.see?.planning || n.conversation);
  }, k, R);
  if (u) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      "The lead has found how. ",
      /* @__PURE__ */ (0, g.jsx)("b", { children: "It waits for your yes." })
    ] }),
    f("Read and answer", "needs")
  ] });
  if (!n) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once." }),
    s("setup", () => Bn.tell(c, i, "I'd like to set this project up. Look up how it's run and checked, and ask me."), void 0, "Set it up now")
  ] });
  let { about: v, outcome: d } = n, h = gT(n), b = yT(n), T = d.see || {}, B = a && v.page_command && /* @__PURE__ */ (0, g.jsx)(jt, { children: `Its app's command, address, files and fetch command are ${Py}` });
  if (a && q.trying(n)) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "ae is trying it now." }),
    B,
    f("See how it goes")
  ] });
  if (a && h === "failed") return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "! Agents can't see this app. " }),
      T.why,
      " Planning here waits."
    ] }),
    B,
    /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
      f("See what to do", "go"),
      s("tryagain", () => t.tell(() => a1.post("retry", { decision: n.id, part: "try" })), void 0, "Try again")
    ] })
  ] });
  let m = { passed: "Passed", failed: "Didn't pass when ae tried it", anyway: "Didn't pass, and you said to go on" }[b], r = v.own?.length > 0 && /* @__PURE__ */ (0, g.jsx)("small", { children: `${v.own.join(", ")} is your own data.` }), p = !l.why_not, y = p && q.valueOf(e, "stays") === "yes" && !l.gone, z = () => v.page_command ? a || !p ? [
    kn(Je.page_command, v.page_command),
    kn(Je.page_address, v.page_address),
    kn(Je.page_files, v.page_files, r),
    kn(Je.page_setup, v.page_setup, a && /* @__PURE__ */ (0, g.jsx)("small", { children: `These four are ${Py}` }))
  ] : q.APP.map((R) => Sm(t, e, R, null)) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: "The app" }),
    /* @__PURE__ */ (0, g.jsx)("dd", { children: l.values?.page_command ? "Run as set under More settings." : "No screen yet. ae asks when the first one appears." })
  ] });
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    p && /* @__PURE__ */ (0, g.jsx)(jt, { children: a ? "Work is on: ae goes by what you said yes to." : "Work is off, so no yes counts. Lines with Change are what's saved here, and the others are from your last yes." }),
    /* @__PURE__ */ (0, g.jsxs)("dl", { className: "pairs", children: [
      y ? Sm(t, e, "main", a ? v.into : null) : kn(Je.main, v.into),
      v.setup && kn("Gets a copy ready", v.setup),
      p ? Sm(t, e, "check_command", a ? v.checks : null, a && v.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })) : kn(Je.check_command, v.checks, v.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })),
      z()
    ] }),
    h === "cant" ? /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "No agent can look at it on this laptop. " }),
      "Planning goes on."
    ] }) : h === "passed" && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(NT, { context: t, see: T }),
      /* @__PURE__ */ (0, g.jsx)(jt, { children: `Seen ${vT(T.at)}. ae looks again each time planning starts.` })
    ] }),
    /* @__PURE__ */ (0, g.jsx)("div", { children: s("lookagain", o, void 0, "Have the lead look again") })
  ] });
}
function TT({ context: t, id: e }) {
  let l = q.told.get(e), a = q.moreFields(e), n = q.onIn(e) || q.lastYes(e), u = q.valueOf(e, "stays") === "yes", i = a.some((f) => Mn(e, f)), c = q.unfolded.has(e) || i || a.some((f) => q.ui.wrong[e]?.[f]), o = a.includes("check_command") ? "Its check command, how its app is run, and what's only for a terminal." : a.includes("page_command") ? "How its app is run, and what's only for a terminal." : "Pictures for a walkthrough, and what's only for a terminal.", s = (f) => /* @__PURE__ */ (0, g.jsx)(Vu, { context: t, scope: e, field: f, label: Je[f] }, f);
  return /* @__PURE__ */ (0, g.jsxs)(me, { id: "at-more", children: [
    /* @__PURE__ */ (0, g.jsx)(ps, { f: `${e}more`, id: e, title: "More settings", open: c, unsaved: i }),
    !c && /* @__PURE__ */ (0, g.jsx)(jt, { children: o }),
    c && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      a.includes("main") && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            Je.main,
            Ml(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(wm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(la, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(vs, { field: "main", about: q.HINTS.main[0] })
      ] }),
      a.includes("check_command") && s("check_command"),
      a.includes("page_command") && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        /* @__PURE__ */ (0, g.jsx)("h4", { children: "How its app is run" }),
        /* @__PURE__ */ (0, g.jsx)(jt, { children: "Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these." }),
        q.APP.map(s)
      ] }),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "For a walkthrough's pictures" }),
      s("page_data"),
      s("page_listen"),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "Only for agents in a terminal" }),
      /* @__PURE__ */ (0, g.jsx)(jt, { children: "No agent of this app goes by these." }),
      /* @__PURE__ */ (0, g.jsx)(ys, { scope: e, field: "install_dependencies", label: "Install dependencies in each new worktree", about: n?.about.setup ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        "This app gets its copies ready with ",
        /* @__PURE__ */ (0, g.jsx)("code", { children: n.about.setup }),
        "."
      ] }) : "This app uses the command that you say yes to." }),
      /* @__PURE__ */ (0, g.jsx)(ys, { scope: e, field: "copy_env_files", label: "Copy .env files into each new worktree", about: "This app never does: they stay out of an agent's folder." }),
      /* @__PURE__ */ (0, g.jsx)(
        ys,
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
var Nm = (t, e) => /* @__PURE__ */ (0, g.jsx)(ht, { "data-f": `jump${t}`, onClick: () => document.querySelector(`#at-${t}`)?.scrollIntoView({ block: "start" }), children: e }), t1 = ({ id: t }) => /* @__PURE__ */ (0, g.jsx)(me, { children: /* @__PURE__ */ (0, g.jsx)("p", { children: /* @__PURE__ */ (0, g.jsx)(ht, { "data-f": "tohealth", onClick: () => {
  location.hash = n1.address(t);
}, children: "Health: tests, time and old folders \u203A" }) }) });
function e1(t, e, l) {
  let a = q.onIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    (!l.why_not || a) && /* @__PURE__ */ (0, g.jsx)(bT, { context: t, id: e, name: q.nameOf(e), ask: q.leadOf(e, a), asked: !!q.askedOf(e) }),
    /* @__PURE__ */ (0, g.jsx)(ST, { context: t, id: e })
  ] });
}
var l1 = (t, e) => /* @__PURE__ */ (0, g.jsx)(me, { title: "How it's set up", id: "at-setup", children: wT(t, e) });
function i1({ context: t, id: e }) {
  let l = q.told.get(e);
  if (!l) return /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: q.ui.trouble || "Looking at it." });
  if (l.why_not) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: l.why_not }),
    /* @__PURE__ */ (0, g.jsx)(t1, { id: e }),
    e1(t, e, l),
    l1(t, e)
  ] });
  let a = q.valueOf(e, "stays") === "yes", n = q.valueOf(e, "tickets") === "github", u = q.onIn(e)?.about;
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    l.answered === !1 && /* @__PURE__ */ (0, g.jsxs)("div", { className: "note-box", children: [
      /* @__PURE__ */ (0, g.jsx)("p", { children: "These have no answers from you yet. What's here is a suggestion." }),
      !q.edits.has(e) && /* @__PURE__ */ (0, g.jsx)(O, { "data-f": "asis", onClick: () => q.asIs(e), children: "Use them as they are" })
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
    /* @__PURE__ */ (0, g.jsxs)(me, { children: [
      /* @__PURE__ */ (0, g.jsx)(aa, { scope: e, field: "stays", label: "Its work", options: [["yes", "stays on this laptop"], ["no", l.on_github ? "goes to GitHub" : "may be pushed", !l.may_leave]], about: !l.may_leave && "It has no copy anywhere else." }),
      l.gone && a && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            Je.main,
            Ml(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(wm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(la, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(jt, { children: /* @__PURE__ */ (0, g.jsx)("b", { children: `It was ${l.gone}, which isn't there any more. Choose where finished work goes.` }) })
      ] }),
      /* @__PURE__ */ (0, g.jsx)(
        aa,
        {
          scope: e,
          field: "tickets",
          label: "Its tickets",
          options: [["files", "files on this laptop", !l.has_gh && n], ["github", "GitHub Issues", !l.has_gh]],
          about: [!l.has_gh && "GitHub Issues need gh, which isn't on this laptop or doesn't run.", "Tickets it has now stay where they are. It counts at once."]
        }
      ),
      n && /* @__PURE__ */ (0, g.jsx)(Vu, { context: t, scope: e, field: "tickets_repo", label: Je.tickets_repo })
    ] }),
    /* @__PURE__ */ (0, g.jsx)(t1, { id: e }),
    e1(t, e, l),
    l1(t, e),
    /* @__PURE__ */ (0, g.jsx)(TT, { context: t, id: e })
  ] });
}

// screens/settings/screen.jsx
var U = D(H(), 1), { LAPTOP: Zu, LIST: zm } = L, c1 = (t, e) => `${zm}/${t}${e ? `/${encodeURIComponent(e)}` : ""}`, o1 = (t) => /* @__PURE__ */ (0, U.jsx)("ul", { children: t.map((e, l) => /* @__PURE__ */ (0, U.jsxs)("li", { children: [
  e.what,
  e.now && /* @__PURE__ */ (0, U.jsxs)(U.Fragment, { children: [
    ": ",
    /* @__PURE__ */ (0, U.jsx)("span", { className: "muted", children: e.was }),
    " \u2192 ",
    /* @__PURE__ */ (0, U.jsx)("b", { children: e.now })
  ] })
] }, l)) }), Ns = (t) => L.narrow() && t.length > 1 ? /* @__PURE__ */ (0, U.jsxs)("details", { open: L.ui.listOpen, onToggle: (e) => {
  L.ui.listOpen = e.target.open;
}, children: [
  /* @__PURE__ */ (0, U.jsx)("summary", { children: `${t.length} changes` }),
  o1(t)
] }) : o1(t), Tm = (t) => /* @__PURE__ */ (0, U.jsx)("p", { className: "trouble", role: "alert", children: t });
function ET(t) {
  let { asking: e, saved: l, saving: a, trouble: n, failed: u, wrong: i, elsewhere: c } = L.ui, o = t.down;
  if (e) {
    let [h, ...b] = e.question.split(`
`).sort((B, m) => m.endsWith("?") - B.endsWith("?")), T = L.pending();
    return /* @__PURE__ */ (0, U.jsx)("div", { className: "savebar", role: "group", "aria-label": h, children: /* @__PURE__ */ (0, U.jsxs)("div", { className: "confirm", children: [
      /* @__PURE__ */ (0, U.jsx)("h3", { tabIndex: -1, children: `${L.nameOf(e.scope)}: ${h}` }),
      b.map((B) => /* @__PURE__ */ (0, U.jsx)("p", { children: B }, B)),
      l && /* @__PURE__ */ (0, U.jsxs)("div", { children: [
        /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: "Already saved:" }),
        Ns(l.list)
      ] }),
      T.length > 0 && /* @__PURE__ */ (0, U.jsxs)("div", { children: [
        /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: "Yes saves:" }),
        Ns(T)
      ] }),
      /* @__PURE__ */ (0, U.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, U.jsx)(O, { variant: "needs", "data-f": "agree", disabled: o, onClick: L.agree, children: "Yes, and save" }),
        /* @__PURE__ */ (0, U.jsx)(O, { "data-f": "goback", onClick: L.goBack, children: "No, go back" })
      ] })
    ] }) });
  }
  let s = L.pending(), f = Object.values(i).reduce((h, b) => h + Object.keys(b).length, 0);
  if (!s.length && !l && !n && !u && !c.size) return null;
  let v = Object.keys(i).filter((h) => i[h].tickets?.includes("Change this once")).map(L.nameOf), d = o || u || n || c.size > 0 || f > 0 || s.length > 0;
  return /* @__PURE__ */ (0, U.jsx)("div", { className: "savebar", children: /* @__PURE__ */ (0, U.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, U.jsxs)("div", { className: "said", children: [
      l && /* @__PURE__ */ (0, U.jsxs)("div", { children: [
        /* @__PURE__ */ (0, U.jsxs)("p", { children: [
          /* @__PURE__ */ (0, U.jsx)("b", { children: "Saved." }),
          ` ${L.whenItCounts(l.list)} ${L.besides(l.list)}`,
          " ",
          /* @__PURE__ */ (0, U.jsx)(ht, { "data-f": "closesaved", onClick: L.closeSaved, children: "Close" })
        ] }),
        Ns(l.list)
      ] }),
      d && /* @__PURE__ */ (0, U.jsxs)("div", { children: [
        o && Tm("ae isn't running. What you changed stays here, and can be saved once it's back."),
        u && !o && Tm(`Not saved. ${u}`),
        n && !o && Tm(`ae couldn't read them. ${n}`),
        [...c].map(([h, b]) => /* @__PURE__ */ (0, U.jsxs)("p", { className: "trouble", role: "alert", children: [
          `${h === Zu ? "" : `${L.nameOf(h)}: `}${b} `,
          /* @__PURE__ */ (0, U.jsx)(ht, { "data-f": `read${h}`, onClick: () => L.readAgain(h), children: "Read them again" })
        ] }, h)),
        f > 0 && /* @__PURE__ */ (0, U.jsx)("p", { className: "trouble", children: v.length ? `Not saved. ${v.join(" and ")}: its tickets can't move yet. Why is under \u201CIts tickets\u201D.` : "Not saved. Put right what's marked, and save again." }),
        s.length > 0 && /* @__PURE__ */ (0, U.jsxs)(U.Fragment, { children: [
          /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: "Not saved yet:" }),
          Ns(s)
        ] })
      ] })
    ] }),
    s.length > 0 && /* @__PURE__ */ (0, U.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, U.jsx)(O, { variant: "quiet", "data-f": "putback", disabled: a, onClick: L.putBack, children: "Put it back" }),
      /* @__PURE__ */ (0, U.jsx)(O, { variant: "go", "data-f": "savesettings", disabled: a || o || c.size > 0, onClick: () => L.save(), children: a ? "Saving..." : "Save" })
    ] })
  ] }) });
}
var s1 = (t) => [...L.edits].some(([e, l]) => e === Zu && Object.keys(l).some((a) => (/^(projects_folder|agents_at_once)$/.test(a) ? "general" : "tools") === t));
function zT(t) {
  if (t === "general") return Em.trouble() ? `Light or dark, ${Em.trouble()}, this laptop` : "Light or dark, alerts, this laptop";
  if (t === "phone") return "Use ae from your phone";
  if (!L.told.get(Zu)) return "";
  let l = L.toolOf("codex")?.there ? L.valueOf(Zu, "reviewers").split(",")[0] : "claude";
  return `${L.labelOf(L.valueOf(Zu, "tool"))} builds, ${L.labelOf(l)} reviews`;
}
function OT(t, e) {
  return e.id === "projects" ? t.down && !L.told.has(e.project) ? /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: "ae isn't running." }) : /* @__PURE__ */ (0, U.jsx)(i1, { context: t, id: e.project }) : e.id === "phone" ? /* @__PURE__ */ (0, U.jsx)(Iy, { context: t }) : L.told.get(Zu) ? e.id === "tools" ? /* @__PURE__ */ (0, U.jsx)(Fy, {}) : /* @__PURE__ */ (0, U.jsx)(Wy, { context: t }) : /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: t.down ? "ae isn't running." : L.ui.trouble || "Looking at what's on this laptop." });
}
function f1({ context: t, at: e, back: l }) {
  let a = [...t.kept.projects.values()], n = () => Cl(t, zm), u = ET(t), i = (o, s, f, v, d, h) => /* @__PURE__ */ (0, U.jsx)(
    Ze,
    {
      id: o,
      name: f,
      why: d ? `${v ? `${v} \xB7 ` : ""}not saved` : v,
      tone: "muted",
      "data-f": s,
      mark: d ? /* @__PURE__ */ (0, U.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }) : void 0,
      current: h === location.hash,
      onOpen: () => La(t, zm, h)
    },
    o
  ), c = null;
  if (e.id) {
    let o = e.id !== "projects" || t.kept.projects.has(e.project), s = e.id === "projects" ? L.nameOf(e.project) : L.SECTIONS[e.id], f = e.id === "projects" ? L.edits.has(e.project) : s1(e.id);
    c = /* @__PURE__ */ (0, U.jsx)(Qe, { label: s || "Settings", title: /* @__PURE__ */ (0, U.jsx)("span", { tabIndex: -1, "data-f": "setitle", children: s || "Settings" }), aside: f && /* @__PURE__ */ (0, U.jsx)(ms, {}), onClose: n, foot: u, children: /* @__PURE__ */ (0, U.jsx)("div", { className: "lp-form", "data-f": `settings:${e.id}/${e.project}`, inert: L.ui.saving, children: o ? OT(t, e) : t.ready && /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: "This project isn't here." }) }) }, `${e.id}/${e.project}`);
  }
  return /* @__PURE__ */ (0, U.jsxs)(
    Fl,
    {
      name: "settings",
      side: Ol,
      kind: "settings",
      usual: "half",
      banner: _l(t),
      opened: c,
      foot: !c && u,
      head: /* @__PURE__ */ (0, U.jsxs)(U.Fragment, { children: [
        /* @__PURE__ */ (0, U.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "setback", "aria-label": "Back", onClick: l, children: "\u2039" }),
        /* @__PURE__ */ (0, U.jsx)("h1", { tabIndex: -1, children: "Settings" })
      ] }),
      children: [
        /* @__PURE__ */ (0, U.jsx)(qa, { title: "This laptop", children: Object.entries(L.SECTIONS).map(([o, s]) => i(o, `sec:${o}`, s, zT(o), s1(o), c1(o))) }),
        /* @__PURE__ */ (0, U.jsx)(qa, { title: "Projects", children: a.map((o) => i(`project:${o.id}`, `set${o.id}`, o.name, L.standing(o.id), L.edits.has(o.id), c1("projects", o.id))) }),
        !a.length && t.ready && /* @__PURE__ */ (0, U.jsx)("p", { className: "muted", children: "There are no projects yet." })
      ]
    }
  );
}

// screens/index.jsx
var Rn = D(H(), 1);
import * as m1 from "../settings.js";
var _T = ["decided", "health", "new", "plan", "settings"], fE = lm, rE = Za, Ku = null, ws = null, dc = "";
function dE(t, e, l) {
  let a = _T.includes(e.view) ? e.view : "";
  if (Ku || (Ku = document.getElementById("screens")), a !== dc && (dc === "plan" && (um(), document.body.classList.remove("selecting")), dc === "decided" && sy(), dc === "new" && wy(), dc = a), Ku.hidden = !a, !a && !ws) return;
  ws || (ws = (0, d1.createRoot)(Ku)), a === "plan" && im(t, e.project, e.open);
  let n = a && /* @__PURE__ */ (0, Rn.jsx)("div", { className: "app", children: a === "plan" ? /* @__PURE__ */ (0, Rn.jsx)(Zy, { project: e.project, needs: l.needs }) : a === "health" ? /* @__PURE__ */ (0, Rn.jsx)(hy, { context: t, at: e, back: l.back }) : a === "decided" ? /* @__PURE__ */ (0, Rn.jsx)(fy, { context: t, at: e }) : a === "settings" ? /* @__PURE__ */ (0, Rn.jsx)(f1, { context: t, at: e, back: l.settingsBack }) : /* @__PURE__ */ (0, Rn.jsx)(Ny, { context: t, back: l.newBack }) });
  globalThis.redraw.around(Ku, () => (0, r1.flushSync)(() => ws.render(n || null)));
}
function mE(t, e) {
  let { ui: l } = sm;
  if (e.view === "plan") {
    if (l.edit || l.panel || l.picking || l.answering) l.edit = l.panel = l.picking = l.answering = null;
    else if (l.open) {
      ta();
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
  Ku?.querySelector(".pane .head .back")?.click?.();
}
export {
  _T as VIEWS,
  dE as draw,
  mE as escape,
  fE as focusNew,
  rE as stale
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
