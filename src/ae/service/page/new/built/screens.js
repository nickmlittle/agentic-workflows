var e1 = Object.create;
var Lf = Object.defineProperty;
var a1 = Object.getOwnPropertyDescriptor;
var n1 = Object.getOwnPropertyNames;
var u1 = Object.getPrototypeOf, i1 = Object.prototype.hasOwnProperty;
var Gl = (t, l) => () => {
  try {
    return l || t((l = { exports: {} }).exports, l), l.exports;
  } catch (e) {
    throw l = 0, e;
  }
}, c1 = (t, l) => {
  for (var e in l)
    Lf(t, e, { get: l[e], enumerable: !0 });
}, f1 = (t, l, e, a) => {
  if (l && typeof l == "object" || typeof l == "function")
    for (let n of n1(l))
      !i1.call(t, n) && n !== e && Lf(t, n, { get: () => l[n], enumerable: !(a = a1(l, n)) || a.enumerable });
  return t;
};
var A = (t, l, e) => (e = t != null ? e1(u1(t)) : {}, f1(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  l || !t || !t.__esModule ? Lf(e, "default", { value: t, enumerable: !0 }) : e,
  t
));

// node_modules/react/cjs/react.production.js
var Zr = Gl((Y) => {
  "use strict";
  var Xf = /* @__PURE__ */ Symbol.for("react.transitional.element"), o1 = /* @__PURE__ */ Symbol.for("react.portal"), s1 = /* @__PURE__ */ Symbol.for("react.fragment"), d1 = /* @__PURE__ */ Symbol.for("react.strict_mode"), r1 = /* @__PURE__ */ Symbol.for("react.profiler"), m1 = /* @__PURE__ */ Symbol.for("react.consumer"), h1 = /* @__PURE__ */ Symbol.for("react.context"), v1 = /* @__PURE__ */ Symbol.for("react.forward_ref"), y1 = /* @__PURE__ */ Symbol.for("react.suspense"), g1 = /* @__PURE__ */ Symbol.for("react.memo"), Yr = /* @__PURE__ */ Symbol.for("react.lazy"), p1 = /* @__PURE__ */ Symbol.for("react.activity"), b1 = /* @__PURE__ */ Symbol.for("react.view_transition"), Rr = Symbol.iterator;
  function S1(t) {
    return t === null || typeof t != "object" ? null : (t = Rr && t[Rr] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var kr = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, Lr = Object.assign, Gr = {};
  function sn(t, l, e) {
    this.props = t, this.context = l, this.refs = Gr, this.updater = e || kr;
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
  function jr() {
  }
  jr.prototype = sn.prototype;
  function Qf(t, l, e) {
    this.props = t, this.context = l, this.refs = Gr, this.updater = e || kr;
  }
  var Vf = Qf.prototype = new jr();
  Vf.constructor = Qf;
  Lr(Vf, sn.prototype);
  Vf.isPureReactComponent = !0;
  var Hr = Array.isArray;
  function jf() {
  }
  var it = { H: null, A: null, T: null, S: null }, Xr = Object.prototype.hasOwnProperty;
  function Zf(t, l, e) {
    var a = e.ref;
    return {
      $$typeof: Xf,
      type: t,
      key: l,
      ref: a !== void 0 ? a : null,
      props: e
    };
  }
  function T1(t, l) {
    return Zf(t.type, l, t.props);
  }
  function Kf(t) {
    return typeof t == "object" && t !== null && t.$$typeof === Xf;
  }
  function N1(t) {
    var l = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(e) {
      return l[e];
    });
  }
  var qr = /\/+/g;
  function Gf(t, l) {
    return typeof t == "object" && t !== null && t.key != null ? N1("" + t.key) : l.toString(36);
  }
  function E1(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(jf, jf) : (t.status = "pending", t.then(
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
            case Xf:
            case o1:
              i = !0;
              break;
            case Yr:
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
      return n = n(t), i = a === "" ? "." + Gf(t, 0) : a, Hr(n) ? (e = "", i != null && (e = i.replace(qr, "$&/") + "/"), on(n, l, e, "", function(o) {
        return o;
      })) : n != null && (Kf(n) && (n = T1(
        n,
        e + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          qr,
          "$&/"
        ) + "/") + i
      )), l.push(n)), 1;
    i = 0;
    var c = a === "" ? "." : a + ":";
    if (Hr(t))
      for (var f = 0; f < t.length; f++)
        a = t[f], u = c + Gf(a, f), i += on(
          a,
          l,
          e,
          u,
          n
        );
    else if (f = S1(t), typeof f == "function")
      for (t = f.call(t), f = 0; !(a = t.next()).done; )
        a = a.value, u = c + Gf(a, f++), i += on(
          a,
          l,
          e,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return on(
          E1(t),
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
  function Yi(t, l, e) {
    if (t == null) return t;
    var a = [], n = 0;
    return on(t, a, "", "", function(u) {
      return l.call(e, u, n++);
    }), a;
  }
  function z1(t) {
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
  var xr = typeof reportError == "function" ? reportError : function(t) {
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
  function Qr(t) {
    var l = it.T, e = {};
    e.types = l !== null ? l.types : null, it.T = e;
    try {
      var a = t(), n = it.S;
      n !== null && n(e, a), typeof a == "object" && a !== null && typeof a.then == "function" && a.then(jf, xr);
    } catch (u) {
      xr(u);
    } finally {
      l !== null && e.types !== null && (l.types = e.types), it.T = l;
    }
  }
  function Vr(t) {
    var l = it.T;
    if (l !== null) {
      var e = l.types;
      e === null ? l.types = [t] : e.indexOf(t) === -1 && e.push(t);
    } else Qr(Vr.bind(null, t));
  }
  var w1 = {
    map: Yi,
    forEach: function(t, l, e) {
      Yi(
        t,
        function() {
          l.apply(this, arguments);
        },
        e
      );
    },
    count: function(t) {
      var l = 0;
      return Yi(t, function() {
        l++;
      }), l;
    },
    toArray: function(t) {
      return Yi(t, function(l) {
        return l;
      }) || [];
    },
    only: function(t) {
      if (!Kf(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  Y.Activity = p1;
  Y.Children = w1;
  Y.Component = sn;
  Y.Fragment = s1;
  Y.Profiler = r1;
  Y.PureComponent = Qf;
  Y.StrictMode = d1;
  Y.Suspense = y1;
  Y.ViewTransition = b1;
  Y.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = it;
  Y.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return it.H.useMemoCache(t);
    }
  };
  Y.addTransitionType = Vr;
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
    var a = Lr({}, t.props), n = t.key;
    if (l != null)
      for (u in l.key !== void 0 && (n = "" + l.key), l)
        !Xr.call(l, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && l.ref === void 0 || (a[u] = l[u]);
    var u = arguments.length - 2;
    if (u === 1) a.children = e;
    else if (1 < u) {
      for (var i = Array(u), c = 0; c < u; c++)
        i[c] = arguments[c + 2];
      a.children = i;
    }
    return Zf(t.type, n, a);
  };
  Y.createContext = function(t) {
    return t = {
      $$typeof: h1,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: m1,
      _context: t
    }, t;
  };
  Y.createElement = function(t, l, e) {
    var a, n = {}, u = null;
    if (l != null)
      for (a in l.key !== void 0 && (u = "" + l.key), l)
        Xr.call(l, a) && a !== "key" && a !== "__self" && a !== "__source" && (n[a] = l[a]);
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
    return Zf(t, u, n);
  };
  Y.createRef = function() {
    return { current: null };
  };
  Y.forwardRef = function(t) {
    return { $$typeof: v1, render: t };
  };
  Y.isValidElement = Kf;
  Y.lazy = function(t) {
    return {
      $$typeof: Yr,
      _payload: { _status: -1, _result: t },
      _init: z1
    };
  };
  Y.memo = function(t, l) {
    return {
      $$typeof: g1,
      type: t,
      compare: l === void 0 ? null : l
    };
  };
  Y.startTransition = Qr;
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
var Jt = Gl((G2, Kr) => {
  "use strict";
  Kr.exports = Zr();
});

// node_modules/react-dom/cjs/react-dom.production.js
var Wr = Gl((jt) => {
  "use strict";
  var O1 = Jt();
  function $r(t) {
    var l = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      l += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var e = 2; e < arguments.length; e++)
        l += "&args[]=" + encodeURIComponent(arguments[e]);
    }
    return "Minified React error #" + t + "; visit " + l + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function Me() {
  }
  var $t = {
    d: {
      f: Me,
      r: function() {
        throw Error($r(522));
      },
      D: Me,
      C: Me,
      L: Me,
      m: Me,
      X: Me,
      S: Me,
      M: Me
    },
    p: 0,
    findDOMNode: null
  }, _1 = /* @__PURE__ */ Symbol.for("react.portal"), A1 = /* @__PURE__ */ Symbol.for("react.recoverable"), Jr = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function C1(t, l, e) {
    var a = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: _1,
      key: a == null ? null : a === Jr ? Jr : "" + a,
      children: t,
      containerInfo: l,
      implementation: e
    };
  }
  var Tu = O1.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function ki(t, l) {
    if (t === "font") return "";
    if (typeof l == "string")
      return l === "use-credentials" ? l : "";
  }
  jt.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = $t;
  jt.browser = function(t) {
    return { $$typeof: A1, _reason: t };
  };
  jt.createPortal = function(t, l) {
    var e = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!l || l.nodeType !== 1 && l.nodeType !== 9 && l.nodeType !== 11)
      throw Error($r(299));
    return C1(t, l, null, e);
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
      var e = l.as, a = ki(e, l.crossOrigin), n = typeof l.integrity == "string" ? l.integrity : void 0, u = typeof l.fetchPriority == "string" ? l.fetchPriority : void 0;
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
          var e = ki(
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
      var e = l.as, a = ki(e, l.crossOrigin);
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
        var e = ki(l.as, l.crossOrigin);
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
var Li = Gl((X2, Ir) => {
  "use strict";
  function Fr() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Fr);
      } catch (t) {
        console.error(t);
      }
  }
  Fr(), Ir.exports = Wr();
});

// node_modules/scheduler/cjs/scheduler.production.js
var fm = Gl((mt) => {
  "use strict";
  function $f(t, l) {
    var e = t.length;
    t.push(l);
    t: for (; 0 < e; ) {
      var a = e - 1 >>> 1, n = t[a];
      if (0 < Gi(n, l))
        t[a] = l, t[e] = n, e = a;
      else break t;
    }
  }
  function jl(t) {
    return t.length === 0 ? null : t[0];
  }
  function Xi(t) {
    if (t.length === 0) return null;
    var l = t[0], e = t.pop();
    if (e !== l) {
      t[0] = e;
      t: for (var a = 0, n = t.length, u = n >>> 1; a < u; ) {
        var i = 2 * (a + 1) - 1, c = t[i], f = i + 1, o = t[f];
        if (0 > Gi(c, e))
          f < n && 0 > Gi(o, c) ? (t[a] = o, t[f] = e, a = f) : (t[a] = c, t[i] = e, a = i);
        else if (f < n && 0 > Gi(o, e))
          t[a] = o, t[f] = e, a = f;
        else break t;
      }
    }
    return l;
  }
  function Gi(t, l) {
    var e = t.sortIndex - l.sortIndex;
    return e !== 0 ? e : t.id - l.id;
  }
  mt.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? (Pr = performance, mt.unstable_now = function() {
    return Pr.now();
  }) : (Jf = Date, tm = Jf.now(), mt.unstable_now = function() {
    return Jf.now() - tm;
  });
  var Pr, Jf, tm, se = [], Be = [], D1 = 1, bl = null, Xt = 3, Wf = !1, Nu = !1, Eu = !1, Ff = !1, am = typeof setTimeout == "function" ? setTimeout : null, nm = typeof clearTimeout == "function" ? clearTimeout : null, lm = typeof setImmediate < "u" ? setImmediate : null;
  function ji(t) {
    for (var l = jl(Be); l !== null; ) {
      if (l.callback === null) Xi(Be);
      else if (l.startTime <= t)
        Xi(Be), l.sortIndex = l.expirationTime, $f(se, l);
      else break;
      l = jl(Be);
    }
  }
  function If(t) {
    if (Eu = !1, ji(t), !Nu)
      if (jl(se) !== null)
        Nu = !0, dn || (dn = !0, wu());
      else {
        var l = jl(Be);
        l !== null && Pf(If, l.startTime - t);
      }
  }
  var dn = !1, zu = -1, um = 5, im = -1;
  function cm() {
    return Ff ? !0 : !(mt.unstable_now() - im < um);
  }
  function em() {
    if (Ff = !1, dn) {
      var t = mt.unstable_now();
      im = t;
      var l = !0;
      try {
        t: {
          Nu = !1, Eu && (Eu = !1, nm(zu), zu = -1), Wf = !0;
          var e = Xt;
          try {
            l: {
              for (ji(t), bl = jl(se); bl !== null && !(bl.expirationTime > t && cm()); ) {
                var a = bl.callback;
                if (typeof a == "function") {
                  bl.callback = null, Xt = bl.priorityLevel;
                  var n = a(
                    bl.expirationTime <= t
                  );
                  if (t = mt.unstable_now(), typeof n == "function") {
                    bl.callback = n, ji(t), l = !0;
                    break l;
                  }
                  bl === jl(se) && Xi(se), ji(t);
                } else Xi(se);
                bl = jl(se);
              }
              if (bl !== null) l = !0;
              else {
                var u = jl(Be);
                u !== null && Pf(
                  If,
                  u.startTime - t
                ), l = !1;
              }
            }
            break t;
          } finally {
            bl = null, Xt = e, Wf = !1;
          }
          l = void 0;
        }
      } finally {
        l ? wu() : dn = !1;
      }
    }
  }
  var wu;
  typeof lm == "function" ? wu = function() {
    lm(em);
  } : wu = function() {
    am(em, 0);
  };
  var Q2, V2;
  function Pf(t, l) {
    zu = am(function() {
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
    ) : um = 0 < t ? Math.floor(1e3 / t) : 5;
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
    Ff = !0;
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
      id: D1++,
      callback: l,
      priorityLevel: t,
      startTime: e,
      expirationTime: n,
      sortIndex: -1
    }, e > a ? (t.sortIndex = e, $f(Be, t), jl(se) === null && t === jl(Be) && (Eu ? (nm(zu), zu = -1) : Eu = !0, Pf(If, e - a))) : (t.sortIndex = n, $f(se, t), Nu || Wf || (Nu = !0, dn || (dn = !0, wu()))), t;
  };
  mt.unstable_shouldYield = cm;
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
var sm = Gl((K2, om) => {
  "use strict";
  om.exports = fm();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var Wy = Gl((wf) => {
  "use strict";
  var _t = sm(), $0 = Jt(), M1 = Li();
  function S(t) {
    var l = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      l += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var e = 2; e < arguments.length; e++)
        l += "&args[]=" + encodeURIComponent(arguments[e]);
    }
    return "Minified React error #" + t + "; visit " + l + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function W0(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function ri(t) {
    for (var l = t, e = l; e && !e.alternate; )
      l = e, (l.flags & 4098) !== 0 && (t = l.return), e = l.return;
    for (; l.return; ) l = l.return;
    return l.tag === 3 ? t : null;
  }
  function F0(t) {
    if (t.tag === 13) {
      var l = t.memoizedState;
      if (l === null && (t = t.alternate, t !== null && (l = t.memoizedState)), l !== null) return l.dehydrated;
    }
    return null;
  }
  function I0(t) {
    if (t.tag === 31) {
      var l = t.memoizedState;
      if (l === null && (t = t.alternate, t !== null && (l = t.memoizedState)), l !== null) return l.dehydrated;
    }
    return null;
  }
  function dm(t) {
    if (ri(t) !== t)
      throw Error(S(188));
  }
  function B1(t) {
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
          if (u === e) return dm(n), t;
          if (u === a) return dm(n), l;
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
  function P0(t) {
    var l = t.tag;
    if (l === 5 || l === 26 || l === 27 || l === 6) return t;
    for (t = t.child; t !== null; ) {
      if (l = P0(t), l !== null) return l;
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
  function rm(t) {
    var l = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (l = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return l;
  }
  function th(t) {
    var l = [null, null], e = Za(t);
    return e === null || lh(
      l,
      t,
      e.child,
      { foundSelf: !1 }
    ), l;
  }
  function lh(t, l, e, a) {
    for (; e !== null; ) {
      if (e === l) a.foundSelf = !0;
      else if (e.tag === 5 || e.tag === 27 || e.tag === 6) {
        if (a.foundSelf) return t[1] = e, !0;
        t[0] = e;
      } else if ((e.tag !== 22 || e.memoizedState === null) && lh(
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
  var pn = null, Bo = null;
  function U1(t, l, e) {
    return t === e ? !0 : t === l ? (pn = t, !0) : !1;
  }
  function R1(t, l, e) {
    return t === e ? (Bo = t, !1) : t === l ? (Bo !== null && (pn = t), !0) : !1;
  }
  function mm(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function Uo(t, l, e) {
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
  var at = Object.assign, H1 = /* @__PURE__ */ Symbol.for("react.element"), Qi = /* @__PURE__ */ Symbol.for("react.transitional.element"), Bu = /* @__PURE__ */ Symbol.for("react.portal"), bn = /* @__PURE__ */ Symbol.for("react.fragment"), eh = /* @__PURE__ */ Symbol.for("react.strict_mode"), Ro = /* @__PURE__ */ Symbol.for("react.profiler"), ah = /* @__PURE__ */ Symbol.for("react.consumer"), Jl = /* @__PURE__ */ Symbol.for("react.context"), Xs = /* @__PURE__ */ Symbol.for("react.forward_ref"), Ho = /* @__PURE__ */ Symbol.for("react.suspense"), qo = /* @__PURE__ */ Symbol.for("react.suspense_list"), Qs = /* @__PURE__ */ Symbol.for("react.memo"), qe = /* @__PURE__ */ Symbol.for("react.lazy"), xo = /* @__PURE__ */ Symbol.for("react.activity"), q1 = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), x1 = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Yo = /* @__PURE__ */ Symbol.for("react.view_transition"), Y1 = /* @__PURE__ */ Symbol.for("react.recoverable"), hm = Symbol.iterator;
  function Ou(t) {
    return t === null || typeof t != "object" ? null : (t = hm && t[hm] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var k1 = /* @__PURE__ */ Symbol.for("react.client.reference");
  function ko(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === k1 ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case bn:
        return "Fragment";
      case Ro:
        return "Profiler";
      case eh:
        return "StrictMode";
      case Ho:
        return "Suspense";
      case qo:
        return "SuspenseList";
      case xo:
        return "Activity";
      case Yo:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case Bu:
          return "Portal";
        case Jl:
          return t.displayName || "Context";
        case ah:
          return (t._context.displayName || "Context") + ".Consumer";
        case Xs:
          var l = t.render;
          return t = t.displayName, t || (t = l.displayName || l.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case Qs:
          return l = t.displayName || null, l !== null ? l : ko(t.type) || "Memo";
        case qe:
          l = t._payload, t = t._init;
          try {
            return ko(t(l));
          } catch {
          }
      }
    return null;
  }
  var Uu = Array.isArray, H = $0.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, W = M1.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, Ua = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, Lo = [], Sn = -1;
  function le(t) {
    return { current: t };
  }
  function xt(t) {
    0 > Sn || (t.current = Lo[Sn], Lo[Sn] = null, Sn--);
  }
  function ot(t, l) {
    Sn++, Lo[Sn] = t.current, t.current = l;
  }
  var Il = le(null), Wu = le(null), Ve = le(null), Dc = le(null);
  function Mc(t, l) {
    switch (ot(Ve, l), ot(Wu, t), ot(Il, null), l.nodeType) {
      case 9:
      case 11:
        t = (t = l.documentElement) && (t = t.namespaceURI) ? A0(t) : 0;
        break;
      default:
        if (t = l.tagName, l = l.namespaceURI)
          l = A0(l), t = wy(l, t);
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
    xt(Il), xt(Wu), xt(Ve);
  }
  function Go(t) {
    var l = t.memoizedState;
    l !== null && (Wn._currentValue = l.memoizedState, ot(Dc, t)), l = Il.current;
    var e = wy(l, t.type);
    l !== e && (ot(Wu, t), ot(Il, e));
  }
  function Bc(t) {
    Wu.current === t && (xt(Il), xt(Wu)), Dc.current === t && (xt(Dc), Wn._currentValue = Ua);
  }
  var to, vm;
  function Re(t) {
    if (to === void 0)
      try {
        throw Error();
      } catch (e) {
        var l = e.stack.trim().match(/\n( *(at )?)/);
        to = l && l[1] || "", vm = -1 < e.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < e.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + to + t + vm;
  }
  var lo = !1;
  function eo(t, l) {
    if (!t || lo) return "";
    lo = !0;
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
                } catch (b) {
                  var m = b;
                }
                Reflect.construct(t, [], y);
              } else {
                try {
                  y.call();
                } catch (b) {
                  m = b;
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
              } catch (b) {
                m = b;
              }
              (y = t()) && typeof y.catch == "function" && y.catch(function() {
              });
            }
          } catch (b) {
            if (b && m && typeof b.stack == "string")
              return [b.stack, m.stack];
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
      lo = !1, Error.prepareStackTrace = e;
    }
    return (e = t ? t.displayName || t.name : "") ? Re(e) : "";
  }
  function L1(t, l) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return Re(t.type);
      case 16:
        return Re("Lazy");
      case 13:
        return t.child !== l && l !== null ? Re("Suspense Fallback") : Re("Suspense");
      case 19:
        return Re("SuspenseList");
      case 0:
      case 15:
        return eo(t.type, !1);
      case 11:
        return eo(t.type.render, !1);
      case 1:
        return eo(t.type, !0);
      case 31:
        return Re("Activity");
      case 30:
        return Re("ViewTransition");
      default:
        return "";
    }
  }
  function ym(t) {
    try {
      var l = "", e = null;
      do
        l += L1(t, e), e = t, t = t.return;
      while (t);
      return l;
    } catch (a) {
      return `
Error generating stack: ` + a.message + `
` + a.stack;
    }
  }
  var jo = Object.prototype.hasOwnProperty, Vs = _t.unstable_scheduleCallback, ao = _t.unstable_cancelCallback, G1 = _t.unstable_shouldYield, j1 = _t.unstable_requestPaint, rl = _t.unstable_now, X1 = _t.unstable_getCurrentPriorityLevel, nh = _t.unstable_ImmediatePriority, uh = _t.unstable_UserBlockingPriority, Uc = _t.unstable_NormalPriority, Q1 = _t.unstable_LowPriority, ih = _t.unstable_IdlePriority, V1 = _t.log, Z1 = _t.unstable_setDisableYieldValue, mi = null, ml = null;
  function ke(t) {
    if (typeof V1 == "function" && Z1(t), ml && typeof ml.setStrictMode == "function")
      try {
        ml.setStrictMode(mi, t);
      } catch {
      }
  }
  var hl = Math.clz32 ? Math.clz32 : $1, K1 = Math.log, J1 = Math.LN2;
  function $1(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (K1(t) / J1 | 0) | 0;
  }
  var Vi = 256, Zi = 262144, Ki = 4194304;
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
  function uf(t, l, e) {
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
  function ch(t, l) {
    (l & 8) !== 0 && (l |= l & 32);
    var e = t.entangledLanes;
    if (e !== 0)
      for (t = t.entanglements, e &= l; 0 < e; ) {
        var a = 31 - hl(e), n = 1 << a;
        l |= t[a], e &= ~n;
      }
    return l;
  }
  function W1(t, l) {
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
  function fh() {
    var t = Ki;
    return Ki <<= 1, (Ki & 62914560) === 0 && (Ki = 4194304), t;
  }
  function no(t) {
    for (var l = [], e = 0; 31 > e; e++) l.push(t);
    return l;
  }
  function vi(t, l) {
    t.pendingLanes |= l, l !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function F1(t, l, e, a, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = e, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= e, t.entangledLanes &= e, t.errorRecoveryDisabledLanes &= e, t.shellSuspendCounter = 0;
    var c = t.entanglements, f = t.expirationTimes, o = t.hiddenUpdates;
    for (e = i & ~e; 0 < e; ) {
      var d = 31 - hl(e), y = 1 << d;
      c[d] = 0, f[d] = -1;
      var m = o[d];
      if (m !== null)
        for (o[d] = null, d = 0; d < m.length; d++) {
          var h = m[d];
          h !== null && (h.lane &= -536870913);
        }
      e &= ~y;
    }
    a !== 0 && oh(t, a, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~l));
  }
  function oh(t, l, e) {
    t.pendingLanes |= l, t.suspendedLanes &= ~l;
    var a = 31 - hl(l);
    t.entangledLanes |= l, t.entanglements[a] = t.entanglements[a] | 1073741824 | e & 261930;
  }
  function sh(t, l) {
    var e = t.entangledLanes |= l;
    for (t = t.entanglements; e; ) {
      var a = 31 - hl(e), n = 1 << a;
      n & l | t[a] & l && (t[a] |= l), e &= ~n;
    }
  }
  function dh(t, l) {
    var e = l & -l;
    return e = (e & 42) !== 0 ? 1 : Zs(e), (e & (t.suspendedLanes | l)) !== 0 ? 0 : e;
  }
  function Zs(t) {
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
  function Ks(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function rh() {
    var t = W.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : Ky(t.type));
  }
  function gm(t, l) {
    var e = W.p;
    try {
      return W.p = t, l();
    } finally {
      W.p = e;
    }
  }
  var Ee = Math.random().toString(36).slice(2), Ht = "__reactFiber$" + Ee, il = "__reactProps$" + Ee, Pn = "__reactContainer$" + Ee, pm = "__reactEvents$" + Ee, I1 = "__reactListeners$" + Ee, P1 = "__reactHandles$" + Ee, bm = "__reactResources$" + Ee, yi = "__reactMarker$" + Ee, Rc = "__reactLoad$" + Ee;
  function cf(t) {
    delete t[Ht], delete t[il], delete t[I1], delete t[P1];
  }
  function Ma(t) {
    var l;
    if (l = t[Ht]) return l;
    for (var e = t.parentNode; e; ) {
      if (l = e[Pn] || e[Ht]) {
        if (e = l.alternate, l.child !== null || e !== null && e.child !== null)
          for (t = q0(t); t !== null; ) {
            if (e = t[Ht]) return e;
            t = q0(t);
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
    var l = t[bm];
    return l || (l = t[bm] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), l;
  }
  function Mt(t) {
    t[yi] = !0;
  }
  function mh(t) {
    t[Rc] = void 0;
  }
  var hh = /* @__PURE__ */ new Set(), vh = {};
  function Ka(t, l) {
    Gn(t, l), Gn(t + "Capture", l);
  }
  function Gn(t, l) {
    for (vh[t] = l, t = 0; t < l.length; t++)
      hh.add(l[t]);
  }
  var tp = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), Sm = {}, Tm = {};
  function lp(t) {
    return jo.call(Tm, t) ? !0 : jo.call(Sm, t) ? !1 : tp.test(t) ? Tm[t] = !0 : (Sm[t] = !0, !1);
  }
  var J = !1;
  function Nm() {
    var t = J;
    return J = !1, t;
  }
  function dc(t, l, e) {
    if (lp(l))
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
  function Ji(t, l, e) {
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
  function yh(t) {
    var l = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (l === "checkbox" || l === "radio");
  }
  function ep(t, l, e) {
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
  function Xo(t) {
    if (!t._valueTracker) {
      var l = yh(t) ? "checked" : "value";
      t._valueTracker = ep(
        t,
        l,
        "" + t[l]
      );
    }
  }
  function gh(t) {
    if (!t) return !1;
    var l = t._valueTracker;
    if (!l) return !0;
    var e = l.getValue(), a = "";
    return t && (a = yh(t) ? t.checked ? "true" : "false" : t.value), t = a, t !== e ? (l.setValue(t), !0) : !1;
  }
  var ap = /[\n"\\]/g;
  function zl(t) {
    return t.replace(
      ap,
      function(l) {
        return "\\" + l.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function Qo(t, l, e, a, n, u, i, c) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), l != null ? i === "number" ? (l === 0 && t.value === "" || t.value != l) && (t.value = "" + fl(l)) : t.value !== "" + fl(l) && (t.value = "" + fl(l)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), l != null ? i === "number" && t.value == l ? uo(t, fl(t.value)) : uo(t, fl(l)) : e != null ? uo(t, fl(e)) : a != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), c != null && typeof c != "function" && typeof c != "symbol" && typeof c != "boolean" ? t.name = "" + fl(c) : t.removeAttribute("name");
  }
  function ph(t, l, e, a, n, u, i, c) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), l != null || e != null) {
      if (!(u !== "submit" && u !== "reset" || l != null)) {
        Xo(t);
        return;
      }
      e = e != null ? "" + fl(e) : "", l = l != null ? "" + fl(l) : e, c || l === t.value || (t.value = l), t.defaultValue = l;
    }
    a = a ?? n, a = typeof a != "function" && typeof a != "symbol" && !!a, t.checked = c ? t.checked : !!a, t.defaultChecked = !!a, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), Xo(t);
  }
  function uo(t, l) {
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
  function bh(t, l, e) {
    if (l != null && (l = "" + fl(l), l !== t.value && (t.value = l), e == null)) {
      t.defaultValue !== l && (t.defaultValue = l);
      return;
    }
    t.defaultValue = e != null ? "" + fl(e) : "";
  }
  function Sh(t, l, e, a) {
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
    e = fl(l), t.defaultValue = e, a = t.textContent, a === e && a !== "" && a !== null && (t.value = a), Xo(t);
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
  var np = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function Em(t, l, e) {
    var a = l.indexOf("--") === 0;
    e == null || typeof e == "boolean" || e === "" ? a ? t.setProperty(l, "") : l === "float" ? t.cssFloat = "" : t[l] = "" : a ? t.setProperty(l, e) : typeof e != "number" || e === 0 || np.has(l) ? l === "float" ? t.cssFloat = e : t[l] = ("" + e).trim() : t[l] = e + "px";
  }
  function Th(t, l, e) {
    if (l != null && typeof l != "object")
      throw Error(S(62));
    if (t = t.style, e != null) {
      for (var a in e)
        !e.hasOwnProperty(a) || l != null && l.hasOwnProperty(a) || (a.indexOf("--") === 0 ? t.setProperty(a, "") : a === "float" ? t.cssFloat = "" : t[a] = "", J = !0);
      for (var n in l)
        a = l[n], l.hasOwnProperty(n) && e[n] !== a && (Em(t, n, a), J = !0);
    } else
      for (var u in l)
        l.hasOwnProperty(u) && Em(t, u, l[u]);
  }
  function Js(t) {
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
  var up = /* @__PURE__ */ new Map([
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
  ]), ip = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function rc(t) {
    return ip.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function $l() {
  }
  var Vo = null;
  function $s(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var Tn = null, Bn = null;
  function zm(t) {
    var l = tu(t);
    if (l && (t = l.stateNode)) {
      var e = t[il] || null;
      t: switch (t = l.stateNode, l.type) {
        case "input":
          if (Qo(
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
                Qo(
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
              a = e[l], a.form === t.form && gh(a);
          }
          break t;
        case "textarea":
          bh(t, e.value, e.defaultValue);
          break t;
        case "select":
          l = e.value, l != null && Mn(t, !!e.multiple, l, !1);
      }
    }
  }
  var io = !1;
  function Nh(t, l, e) {
    if (io) return t(l, e);
    io = !0;
    try {
      var a = t(l);
      return a;
    } finally {
      if (io = !1, (Tn !== null || Bn !== null) && (Tf(), Tn && (l = Tn, t = Bn, Bn = Tn = null, zm(l), t)))
        for (l = 0; l < t.length; l++) zm(t[l]);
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
  var ge = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), Zo = !1;
  if (ge)
    try {
      rn = {}, Object.defineProperty(rn, "passive", {
        get: function() {
          Zo = !0;
        }
      }), window.addEventListener("test", rn, rn), window.removeEventListener("test", rn, rn);
    } catch {
      Zo = !1;
    }
  var rn, Le = null, Ws = null, mc = null;
  function Eh() {
    if (mc) return mc;
    var t, l = Ws, e = l.length, a, n = "value" in Le ? Le.value : Le.textContent, u = n.length;
    for (t = 0; t < e && l[t] === n[t]; t++) ;
    var i = e - t;
    for (a = 1; a <= i && l[e - a] === n[u - a]; a++) ;
    return mc = n.slice(t, 1 < a ? 1 - a : void 0);
  }
  function hc(t) {
    var l = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && l === 13 && (t = 13)) : t = l, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function $i() {
    return !0;
  }
  function wm() {
    return !1;
  }
  function Pt(t) {
    function l(e, a, n, u, i) {
      this._reactName = e, this._targetInst = n, this.type = a, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var c in t)
        t.hasOwnProperty(c) && (e = t[c], this[c] = e ? e(u) : u[c]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? $i : wm, this.isPropagationStopped = wm, this;
    }
    return at(l.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var e = this.nativeEvent;
        e && (e.preventDefault ? e.preventDefault() : typeof e.returnValue != "unknown" && (e.returnValue = !1), this.isDefaultPrevented = $i);
      },
      stopPropagation: function() {
        var e = this.nativeEvent;
        e && (e.stopPropagation ? e.stopPropagation() : typeof e.cancelBubble != "unknown" && (e.cancelBubble = !0), this.isPropagationStopped = $i);
      },
      persist: function() {
      },
      isPersistent: $i
    }), l;
  }
  var ia = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, ff = Pt(ia), gi = at({}, ia, { view: 0, detail: 0 }), cp = Pt(gi), co, fo, _u, of = at({}, gi, {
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
    getModifierState: Fs,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== _u && (_u && t.type === "mousemove" ? (co = t.screenX - _u.screenX, fo = t.screenY - _u.screenY) : fo = co = 0, _u = t), co);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : fo;
    }
  }), Om = Pt(of), fp = at({}, of, { dataTransfer: 0 }), op = Pt(fp), sp = at({}, gi, { relatedTarget: 0 }), oo = Pt(sp), dp = at({}, ia, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), rp = Pt(dp), mp = at({}, ia, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), hp = Pt(mp), vp = at({}, ia, { data: 0 }), _m = Pt(vp), yp = {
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
  }, gp = {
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
  }, pp = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function bp(t) {
    var l = this.nativeEvent;
    return l.getModifierState ? l.getModifierState(t) : (t = pp[t]) ? !!l[t] : !1;
  }
  function Fs() {
    return bp;
  }
  var Sp = at({}, gi, {
    key: function(t) {
      if (t.key) {
        var l = yp[t.key] || t.key;
        if (l !== "Unidentified") return l;
      }
      return t.type === "keypress" ? (t = hc(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? gp[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: Fs,
    charCode: function(t) {
      return t.type === "keypress" ? hc(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? hc(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), Tp = Pt(Sp), Np = at({}, of, {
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
  }), Am = Pt(Np), Ep = at({}, ia, { submitter: 0 }), zp = Pt(Ep), wp = at({}, gi, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: Fs
  }), Op = Pt(wp), _p = at({}, ia, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), Ap = Pt(_p), Cp = at({}, of, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), Dp = Pt(Cp), Mp = at({}, ia, {
    newState: 0,
    oldState: 0,
    source: 0
  }), Bp = Pt(Mp), Up = [9, 13, 27, 32], Is = ge && "CompositionEvent" in window, xu = null;
  ge && "documentMode" in document && (xu = document.documentMode);
  var Rp = ge && "TextEvent" in window && !xu, zh = ge && (!Is || xu && 8 < xu && 11 >= xu), Cm = " ", Dm = !1;
  function wh(t, l) {
    switch (t) {
      case "keyup":
        return Up.indexOf(l.keyCode) !== -1;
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
  function Oh(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var Nn = !1;
  function Hp(t, l) {
    switch (t) {
      case "compositionend":
        return Oh(l);
      case "keypress":
        return l.which !== 32 ? null : (Dm = !0, Cm);
      case "textInput":
        return t = l.data, t === Cm && Dm ? null : t;
      default:
        return null;
    }
  }
  function qp(t, l) {
    if (Nn)
      return t === "compositionend" || !Is && wh(t, l) ? (t = Eh(), mc = Ws = Le = null, Nn = !1, t) : null;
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
        return zh && l.locale !== "ko" ? null : l.data;
      default:
        return null;
    }
  }
  var xp = {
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
  function Mm(t) {
    var l = t && t.nodeName && t.nodeName.toLowerCase();
    return l === "input" ? !!xp[t.type] : l === "textarea";
  }
  function _h(t, l, e, a) {
    Tn ? Bn ? Bn.push(a) : Bn = [a] : Tn = a, l = ef(l, "onChange"), 0 < l.length && (e = new ff(
      "onChange",
      "change",
      null,
      e,
      a
    ), t.push({ event: e, listeners: l }));
  }
  var Yu = null, Iu = null;
  function Yp(t) {
    Ny(t, 0);
  }
  function sf(t) {
    var l = Ru(t);
    if (gh(l)) return t;
  }
  function Bm(t, l) {
    if (t === "change") return l;
  }
  var Ah = !1;
  ge && (ge ? (Fi = "oninput" in document, Fi || (so = document.createElement("div"), so.setAttribute("oninput", "return;"), Fi = typeof so.oninput == "function"), Wi = Fi) : Wi = !1, Ah = Wi && (!document.documentMode || 9 < document.documentMode));
  var Wi, Fi, so;
  function Um() {
    Yu && (Yu.detachEvent("onpropertychange", Ch), Iu = Yu = null);
  }
  function Ch(t) {
    if (t.propertyName === "value" && sf(Iu)) {
      var l = [];
      _h(
        l,
        Iu,
        t,
        $s(t)
      ), Nh(Yp, l);
    }
  }
  function kp(t, l, e) {
    t === "focusin" ? (Um(), Yu = l, Iu = e, Yu.attachEvent("onpropertychange", Ch)) : t === "focusout" && Um();
  }
  function Lp(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return sf(Iu);
  }
  function Gp(t, l) {
    if (t === "click") return sf(l);
  }
  function jp(t, l) {
    if (t === "input" || t === "change")
      return sf(l);
  }
  function Xp(t, l) {
    return t === l && (t !== 0 || 1 / t === 1 / l) || t !== t && l !== l;
  }
  var yl = typeof Object.is == "function" ? Object.is : Xp;
  function Pu(t, l) {
    if (yl(t, l)) return !0;
    if (typeof t != "object" || t === null || typeof l != "object" || l === null)
      return !1;
    var e = Object.keys(t), a = Object.keys(l);
    if (e.length !== a.length) return !1;
    for (a = 0; a < e.length; a++) {
      var n = e[a];
      if (!jo.call(l, n) || !yl(t[n], l[n]))
        return !1;
    }
    return !0;
  }
  function Ko(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function Rm(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function Hm(t, l) {
    var e = Rm(t);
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
      e = Rm(e);
    }
  }
  function Dh(t, l) {
    return t && l ? t === l ? !0 : t && t.nodeType === 3 ? !1 : l && l.nodeType === 3 ? Dh(t, l.parentNode) : "contains" in t ? t.contains(l) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(l) & 16) : !1 : !1;
  }
  function Mh(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var l = Ko(t.document); l instanceof t.HTMLIFrameElement; ) {
      try {
        var e = typeof l.contentWindow.location.href == "string";
      } catch {
        e = !1;
      }
      if (e) t = l.contentWindow;
      else break;
      l = Ko(t.document);
    }
    return l;
  }
  function Ps(t) {
    var l = t && t.nodeName && t.nodeName.toLowerCase();
    return l && (l === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || l === "textarea" || t.contentEditable === "true");
  }
  var Qp = ge && "documentMode" in document && 11 >= document.documentMode, En = null, Jo = null, ku = null, $o = !1;
  function qm(t, l, e) {
    var a = e.window === e ? e.document : e.nodeType === 9 ? e : e.ownerDocument;
    $o || En == null || En !== Ko(a) || (a = En, "selectionStart" in a && Ps(a) ? a = { start: a.selectionStart, end: a.selectionEnd } : (a = (a.ownerDocument && a.ownerDocument.defaultView || window).getSelection(), a = {
      anchorNode: a.anchorNode,
      anchorOffset: a.anchorOffset,
      focusNode: a.focusNode,
      focusOffset: a.focusOffset
    }), ku && Pu(ku, a) || (ku = a, a = ef(Jo, "onSelect"), 0 < a.length && (l = new ff(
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
  }, ro = {}, Bh = {};
  ge && (Bh = document.createElement("div").style, "AnimationEvent" in window || (delete zn.animationend.animation, delete zn.animationiteration.animation, delete zn.animationstart.animation), "TransitionEvent" in window || delete zn.transitionend.transition);
  function Ja(t) {
    if (ro[t]) return ro[t];
    if (!zn[t]) return t;
    var l = zn[t], e;
    for (e in l)
      if (l.hasOwnProperty(e) && e in Bh)
        return ro[t] = l[e];
    return t;
  }
  var Uh = Ja("animationend"), Rh = Ja("animationiteration"), Hh = Ja("animationstart"), Vp = Ja("transitionrun"), Zp = Ja("transitionstart"), Kp = Ja("transitioncancel"), qh = Ja("transitionend"), xh = /* @__PURE__ */ new Map(), Wo = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  Wo.push("scrollEnd");
  function Hl(t, l) {
    xh.set(t, l), Ka(l, [t]);
  }
  var Jp = 0;
  function pe(t, l) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (l.autoName !== null) return l.autoName;
    t = Rl.identifierPrefix;
    var e = Jp++;
    return t = "_" + t + "t_" + e.toString(32) + "_", l.autoName = t;
  }
  function xm(t) {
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
    return t = xm(t), l = xm(l), l == null ? t === "auto" ? null : t : l === "auto" ? null : l;
  }
  var Hc = typeof reportError == "function" ? reportError : function(t) {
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
  }, Tl = [], wn = 0, td = 0;
  function df() {
    for (var t = wn, l = td = wn = 0; l < t; ) {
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
      u !== 0 && Yh(e, n, u);
    }
  }
  function rf(t, l, e, a) {
    Tl[wn++] = t, Tl[wn++] = l, Tl[wn++] = e, Tl[wn++] = a, td |= a, t.lanes |= a, t = t.alternate, t !== null && (t.lanes |= a);
  }
  function ld(t, l, e, a) {
    return rf(t, l, e, a), qc(t);
  }
  function $a(t, l) {
    return rf(t, null, null, l), qc(t);
  }
  function Yh(t, l, e) {
    t.lanes |= e;
    var a = t.alternate;
    a !== null && (a.lanes |= e);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= e, a = u.alternate, a !== null && (a.childLanes |= e), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && l !== null && (n = 31 - hl(e), t = u.hiddenUpdates, a = t[n], a === null ? t[n] = [l] : a.push(l), l.lane = e | 536870912), u) : null;
  }
  function qc(t) {
    if (50 < $u)
      throw $u = 0, zc = null, Error(S(185));
    for (var l = t.return; l !== null; )
      t = l, l = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var On = {};
  function $p(t, l, e, a) {
    this.tag = t, this.key = e, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = l, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = a, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function al(t, l, e, a) {
    return new $p(t, l, e, a);
  }
  function ed(t) {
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
  function kh(t, l) {
    t.flags &= 1206910978;
    var e = t.alternate;
    return e === null ? (t.childLanes = 0, t.lanes = l, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = e.childLanes, t.lanes = e.lanes, t.child = e.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = e.memoizedProps, t.memoizedState = e.memoizedState, t.updateQueue = e.updateQueue, t.type = e.type, l = e.dependencies, t.dependencies = l === null ? null : {
      lanes: l.lanes,
      firstContext: l.firstContext
    }), t;
  }
  function vc(t, l, e, a, n, u) {
    var i = 0;
    if (a = t, typeof a == "function") ed(a) && (i = 1);
    else if (typeof a == "string")
      i = TS(
        t,
        e,
        Il.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (a) {
        case xo:
          return t = al(31, e, l, n), t.elementType = xo, t.lanes = u, t;
        case bn:
          return Ra(e.children, n, u, l);
        case eh:
          i = 8, n |= 24;
          break;
        case Ro:
          return t = al(12, e, l, n | 2), t.elementType = Ro, t.lanes = u, t;
        case Ho:
          return t = al(13, e, l, n), t.elementType = Ho, t.lanes = u, t;
        case qo:
          return t = al(19, e, l, n), t.elementType = qo, t.lanes = u, t;
        case q1:
        case Yo:
          return t = n | 32, t = al(30, e, l, t), t.elementType = Yo, t.lanes = u, t.stateNode = {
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
              case ah:
                i = 9;
                break t;
              case Xs:
                i = 11;
                break t;
              case Qs:
                i = 14;
                break t;
              case qe:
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
  function mo(t, l, e) {
    return t = al(6, t, null, l), t.lanes = e, t;
  }
  function Lh(t) {
    var l = al(18, null, null, 0);
    return l.stateNode = t, l;
  }
  function ho(t, l, e) {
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
  var Ym = /* @__PURE__ */ new WeakMap();
  function wl(t, l) {
    if (typeof t == "object" && t !== null) {
      var e = Ym.get(t);
      return e !== void 0 ? e : (l = {
        value: t,
        source: l,
        stack: ym(l)
      }, Ym.set(t, l), l);
    }
    return {
      value: t,
      source: l,
      stack: ym(l)
    };
  }
  var _n = [], An = 0, xc = null, ti = 0, Nl = [], El = 0, la = null, Wl = 1, Fl = "";
  function me(t, l) {
    _n[An++] = ti, _n[An++] = xc, xc = t, ti = l;
  }
  function Gh(t, l, e) {
    Nl[El++] = Wl, Nl[El++] = Fl, Nl[El++] = la, la = t;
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
  function mf(t) {
    t.return !== null && (me(t, 1), Gh(t, 1, 0));
  }
  function ad(t) {
    for (; t === xc; )
      xc = _n[--An], _n[An] = null, ti = _n[--An], _n[An] = null;
    for (; t === la; )
      la = Nl[--El], Nl[El] = null, Fl = Nl[--El], Nl[El] = null, Wl = Nl[--El], Nl[El] = null;
  }
  function jh(t, l) {
    Nl[El++] = Wl, Nl[El++] = Fl, Nl[El++] = la, Wl = l.id, Fl = l.overflow, la = t;
  }
  var Bt = null, ft = null, j = !1, Ze = null, Ol = !1, Fo = Error(S(519));
  function ea(t) {
    var l = Error(
      S(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw li(wl(l, t)), Fo;
  }
  function km(t) {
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
        V("invalid", l), ph(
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
        V("invalid", l), Sh(l, a.value, a.defaultValue, a.children);
    }
    e = a.children, typeof e != "string" && typeof e != "number" && typeof e != "bigint" || l.textContent === "" + e || a.suppressHydrationWarning === !0 || zy(l.textContent, e) ? (a.popover != null && (V("beforetoggle", l), V("toggle", l)), a.onScroll != null && V("scroll", l), a.onScrollEnd != null && V("scrollend", l), a.onClick != null && (l.onclick = $l), l = !0) : l = !1, l || ea(t, !0);
  }
  function Yc(t) {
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
    if (!j) return Yc(t), j = !0, !1;
    var l = t.tag, e;
    if ((e = l !== 3 && l !== 27) && ((e = l === 5) && (e = t.type, e = !(e !== "form" && e !== "button") || Hs(t.type, t.memoizedProps)), e = !e), e && ft && ea(t), Yc(t), l === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(317));
      ft = H0(t);
    } else if (l === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(S(317));
      ft = H0(t);
    } else
      l === 27 ? (l = ft, ca(t.type) ? (t = ks, ks = null, ft = t) : ft = l) : ft = Bt ? _l(t.stateNode.nextSibling) : null;
    return !0;
  }
  function Ya() {
    ft = Bt = null, j = !1;
  }
  function vo() {
    var t = Ze;
    return t !== null && (ll === null ? ll = t : ll.push.apply(
      ll,
      t
    ), Ze = null), t;
  }
  function li(t) {
    Ze === null ? Ze = [t] : Ze.push(t);
  }
  var Io = le(null), Wa = null, he = null;
  function Ge(t, l, e) {
    ot(Io, l._currentValue), l._currentValue = e;
  }
  function ye(t) {
    t._currentValue = Io.current, xt(Io);
  }
  function yc(t, l, e) {
    for (; t !== null; ) {
      var a = t.alternate;
      if ((t.childLanes & l) !== l ? (t.childLanes |= l, a !== null && (a.childLanes |= l)) : a !== null && (a.childLanes & l) !== l && (a.childLanes |= l), t === e) break;
      t = t.return;
    }
  }
  function Po(t, l, e, a) {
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
              u.lanes |= e, c = u.alternate, c !== null && (c.lanes |= e), yc(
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
        i.lanes |= e, u = i.alternate, u !== null && (u.lanes |= e), yc(i, e, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= e, i = n.alternate, i !== null && (i.lanes |= e), yc(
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
      } else if (n === Dc.current) {
        if (i = n.alternate, i === null) throw Error(S(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(Wn) : t = [Wn]);
      }
      n = n.return;
    }
    return t !== null && Po(
      l,
      t,
      e,
      a
    ), l.flags |= 262144, t !== null;
  }
  function kc(t) {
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
    return Xh(Wa, t);
  }
  function Ii(t, l) {
    return Wa === null && La(t), Xh(t, l);
  }
  function Xh(t, l) {
    var e = l._currentValue;
    if (l = { context: l, memoizedValue: e, next: null }, he === null) {
      if (t === null) throw Error(S(308));
      he = l, t.dependencies = { lanes: 0, firstContext: l }, t.flags |= 524288;
    } else he = he.next = l;
    return e;
  }
  var Wp = typeof AbortController < "u" ? AbortController : function() {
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
  }, Fp = _t.unstable_scheduleCallback, Ip = _t.unstable_NormalPriority, Et = {
    $$typeof: Jl,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function nd() {
    return {
      controller: new Wp(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function pi(t) {
    t.refCount--, t.refCount === 0 && Fp(Ip, function() {
      t.controller.abort();
    });
  }
  function Lm(t, l) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var e = t.transitionTypes;
      for (e === null && (e = t.transitionTypes = []), t = 0; t < l.length; t++) {
        var a = l[t];
        e.indexOf(a) === -1 && e.push(a);
      }
    }
  }
  var Hu = null;
  function Pp(t) {
    var l = t.transitionTypes;
    return t.transitionTypes = null, l;
  }
  var Lu = null, ts = 0, Ga = 0, Un = null;
  function tb(t, l) {
    if (Lu === null) {
      var e = Lu = [];
      ts = 0, Ga = Bd(), Un = {
        status: "pending",
        value: void 0,
        then: function(a) {
          e.push(a);
        }
      };
    }
    return ts++, l.then(Gm, Gm), l;
  }
  function Gm() {
    if (--ts === 0 && (Hu = null, Lu !== null)) {
      Un !== null && (Un.status = "fulfilled");
      var t = Lu;
      Lu = null, Ga = 0, Un = null;
      for (var l = 0; l < t.length; l++) (0, t[l])();
    }
  }
  function lb(t, l) {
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
  var jm = H.S;
  H.S = function(t, l) {
    if (cy = rl(), typeof l == "object" && l !== null && typeof l.then == "function" && tb(t, l), Hu !== null)
      for (var e = Kn; e !== null; )
        Lm(e, Hu), e = e.next;
    if (e = t.types, e !== null) {
      for (var a = Kn; a !== null; )
        Lm(a, e), a = a.next;
      if (Ga !== 0) {
        a = Hu, a === null && (a = Hu = []);
        for (var n = 0; n < e.length; n++) {
          var u = e[n];
          a.indexOf(u) === -1 && a.push(u);
        }
      }
    }
    jm !== null && jm(t, l);
  };
  var Ha = le(null);
  function ud() {
    var t = Ha.current;
    return t !== null ? t : et.pooledCache;
  }
  function gc(t, l) {
    l === null ? ot(Ha, Ha.current) : ot(Ha, l.pool);
  }
  function Qh() {
    var t = ud();
    return t === null ? null : { parent: Et._currentValue, pool: t };
  }
  var lu = Error(S(460)), id = Error(S(474)), hf = Error(S(542)), Lc = { then: function() {
  } };
  function Xm(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function Vh(t, l, e) {
    switch (e = t[e], e === void 0 ? t.push(l) : e !== l && (l.then($l, $l), l = e), l.status) {
      case "fulfilled":
        return l.value;
      case "rejected":
        throw t = l.reason, Vm(t), t === void 0 && !("reason" in l) ? Error(S(600)) : t;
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
            throw t = l.reason, Vm(t), t;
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
  function Qm() {
    if (qa === null) throw Error(S(459));
    var t = qa;
    return qa = null, t;
  }
  function Vm(t) {
    if (t === lu || t === hf)
      throw Error(S(483));
  }
  var Rn = null, ei = 0;
  function Pi(t) {
    var l = ei;
    return ei += 1, Rn === null && (Rn = []), Vh(Rn, t, l);
  }
  function Ue(t, l) {
    l = l.props.ref, t.ref = l !== void 0 ? l : null;
  }
  function tc(t, l) {
    throw l.$$typeof === H1 ? Error(S(525)) : (t = Object.prototype.toString.call(l), Error(
      S(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(l).join(", ") + "}" : t
      )
    ));
  }
  function Zh(t) {
    function l(r, s) {
      if (t) {
        var v = r.deletions;
        v === null ? (r.deletions = [s], r.flags |= 16) : v.push(s);
      }
    }
    function e(r, s) {
      if (!t) return null;
      for (; s !== null; )
        l(r, s), s = s.sibling;
      return null;
    }
    function a(r) {
      for (var s = /* @__PURE__ */ new Map(); r !== null; )
        r.key === null ? s.set(r.index, r) : s.set(r.key, r), r = r.sibling;
      return s;
    }
    function n(r, s) {
      return r = ve(r, s), r.index = 0, r.sibling = null, r;
    }
    function u(r, s, v) {
      return r.index = v, t ? (v = r.alternate, v !== null ? (v = v.index, v < s ? (r.flags |= 2, s) : v) : (r.flags |= 134217730, s)) : (r.flags |= 1048576, s);
    }
    function i(r) {
      return t && r.alternate === null && (r.flags |= 134217730), r;
    }
    function c(r, s, v, g) {
      return s === null || s.tag !== 6 ? (s = mo(v, r.mode, g), s.return = r, s) : (s = n(s, v), s.return = r, s);
    }
    function f(r, s, v, g) {
      var z = v.type;
      return z === bn ? (r = d(
        r,
        s,
        v.props.children,
        g,
        v.key
      ), Ue(r, v), r) : s !== null && (s.elementType === z || typeof z == "object" && z !== null && z.$$typeof === qe && Ca(z) === s.type) ? (s = n(s, v.props), Ue(s, v), s.return = r, s) : (s = vc(
        v.type,
        v.key,
        v.props,
        null,
        r.mode,
        g
      ), Ue(s, v), s.return = r, s);
    }
    function o(r, s, v, g) {
      return s === null || s.tag !== 4 || s.stateNode.containerInfo !== v.containerInfo || s.stateNode.implementation !== v.implementation ? (s = ho(v, r.mode, g), s.return = r, s) : (s = n(s, v.children || []), s.return = r, s);
    }
    function d(r, s, v, g, z) {
      return s === null || s.tag !== 7 ? (s = Ra(
        v,
        r.mode,
        g,
        z
      ), s.return = r, s) : (s = n(s, v), s.return = r, s);
    }
    function y(r, s, v) {
      if (typeof s == "string" && s !== "" || typeof s == "number" || typeof s == "bigint")
        return s = mo(
          "" + s,
          r.mode,
          v
        ), s.return = r, s;
      if (typeof s == "object" && s !== null) {
        switch (s.$$typeof) {
          case Qi:
            return v = vc(
              s.type,
              s.key,
              s.props,
              null,
              r.mode,
              v
            ), Ue(v, s), v.return = r, v;
          case Bu:
            return s = ho(
              s,
              r.mode,
              v
            ), s.return = r, s;
          case qe:
            return s = Ca(s), y(r, s, v);
        }
        if (Uu(s) || Ou(s))
          return s = Ra(
            s,
            r.mode,
            v,
            null
          ), s.return = r, s;
        if (typeof s.then == "function")
          return y(r, Pi(s), v);
        if (s.$$typeof === Jl)
          return y(
            r,
            Ii(r, s),
            v
          );
        tc(r, s);
      }
      return null;
    }
    function m(r, s, v, g) {
      var z = s !== null ? s.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return z !== null ? null : c(r, s, "" + v, g);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Qi:
            return v.key === z ? f(r, s, v, g) : null;
          case Bu:
            return v.key === z ? o(r, s, v, g) : null;
          case qe:
            return v = Ca(v), m(r, s, v, g);
        }
        if (Uu(v) || Ou(v))
          return z !== null ? null : d(r, s, v, g, null);
        if (typeof v.then == "function")
          return m(
            r,
            s,
            Pi(v),
            g
          );
        if (v.$$typeof === Jl)
          return m(
            r,
            s,
            Ii(r, v),
            g
          );
        tc(r, v);
      }
      return null;
    }
    function h(r, s, v, g, z) {
      if (typeof g == "string" && g !== "" || typeof g == "number" || typeof g == "bigint")
        return r = r.get(v) || null, c(s, r, "" + g, z);
      if (typeof g == "object" && g !== null) {
        switch (g.$$typeof) {
          case Qi:
            return r = r.get(
              g.key === null ? v : g.key
            ) || null, f(s, r, g, z);
          case Bu:
            return r = r.get(
              g.key === null ? v : g.key
            ) || null, o(s, r, g, z);
          case qe:
            return g = Ca(g), h(
              r,
              s,
              v,
              g,
              z
            );
        }
        if (Uu(g) || Ou(g))
          return r = r.get(v) || null, d(s, r, g, z, null);
        if (typeof g.then == "function")
          return h(
            r,
            s,
            v,
            Pi(g),
            z
          );
        if (g.$$typeof === Jl)
          return h(
            r,
            s,
            v,
            Ii(s, g),
            z
          );
        tc(s, g);
      }
      return null;
    }
    function b(r, s, v, g) {
      for (var z = null, U = null, _ = s, N = s = 0, q = null; _ !== null && N < v.length; N++) {
        _.index > N ? (q = _, _ = null) : q = _.sibling;
        var R = m(
          r,
          _,
          v[N],
          g
        );
        if (R === null) {
          _ === null && (_ = q);
          break;
        }
        t && _ && R.alternate === null && l(r, _), s = u(R, s, N), U === null ? z = R : U.sibling = R, U = R, _ = q;
      }
      if (N === v.length)
        return e(r, _), j && me(r, N), z;
      if (_ === null) {
        for (; N < v.length; N++)
          _ = y(r, v[N], g), _ !== null && (s = u(
            _,
            s,
            N
          ), U === null ? z = _ : U.sibling = _, U = _);
        return j && me(r, N), z;
      }
      for (_ = a(_); N < v.length; N++)
        q = h(
          _,
          r,
          N,
          v[N],
          g
        ), q !== null && (t && (R = q.alternate, R !== null && _.delete(R.key === null ? N : R.key)), s = u(
          q,
          s,
          N
        ), U === null ? z = q : U.sibling = q, U = q);
      return t && _.forEach(function(rt) {
        return l(r, rt);
      }), j && me(r, N), z;
    }
    function w(r, s, v, g) {
      if (v == null) throw Error(S(151));
      for (var z = null, U = null, _ = s, N = s = 0, q = null, R = v.next(); _ !== null && !R.done; N++, R = v.next()) {
        _.index > N ? (q = _, _ = null) : q = _.sibling;
        var rt = m(r, _, R.value, g);
        if (rt === null) {
          _ === null && (_ = q);
          break;
        }
        t && _ && rt.alternate === null && l(r, _), s = u(rt, s, N), U === null ? z = rt : U.sibling = rt, U = rt, _ = q;
      }
      if (R.done)
        return e(r, _), j && me(r, N), z;
      if (_ === null) {
        for (; !R.done; N++, R = v.next())
          R = y(r, R.value, g), R !== null && (s = u(R, s, N), U === null ? z = R : U.sibling = R, U = R);
        return j && me(r, N), z;
      }
      for (_ = a(_); !R.done; N++, R = v.next())
        R = h(_, r, N, R.value, g), R !== null && (t && (q = R.alternate, q !== null && _.delete(
          q.key === null ? N : q.key
        )), s = u(R, s, N), U === null ? z = R : U.sibling = R, U = R);
      return t && _.forEach(function(Kt) {
        return l(r, Kt);
      }), j && me(r, N), z;
    }
    function D(r, s, v, g) {
      if (typeof v == "object" && v !== null && v.type === bn && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Qi:
            t: {
              for (var z = v.key; s !== null; ) {
                if (s.key === z) {
                  if (z = v.type, z === bn) {
                    if (s.tag === 7) {
                      e(
                        r,
                        s.sibling
                      ), g = n(
                        s,
                        v.props.children
                      ), Ue(g, v), g.return = r, r = g;
                      break t;
                    }
                  } else if (s.elementType === z || typeof z == "object" && z !== null && z.$$typeof === qe && Ca(z) === s.type) {
                    e(
                      r,
                      s.sibling
                    ), g = n(s, v.props), Ue(g, v), g.return = r, r = g;
                    break t;
                  }
                  e(r, s);
                  break;
                } else l(r, s);
                s = s.sibling;
              }
              v.type === bn ? (g = Ra(
                v.props.children,
                r.mode,
                g,
                v.key
              ), Ue(g, v), g.return = r, r = g) : (g = vc(
                v.type,
                v.key,
                v.props,
                null,
                r.mode,
                g
              ), Ue(g, v), g.return = r, r = g);
            }
            return i(r);
          case Bu:
            t: {
              for (z = v.key; s !== null; ) {
                if (s.key === z)
                  if (s.tag === 4 && s.stateNode.containerInfo === v.containerInfo && s.stateNode.implementation === v.implementation) {
                    e(
                      r,
                      s.sibling
                    ), g = n(s, v.children || []), g.return = r, r = g;
                    break t;
                  } else {
                    e(r, s);
                    break;
                  }
                else l(r, s);
                s = s.sibling;
              }
              g = ho(v, r.mode, g), g.return = r, r = g;
            }
            return i(r);
          case qe:
            return v = Ca(v), D(
              r,
              s,
              v,
              g
            );
        }
        if (Uu(v))
          return b(
            r,
            s,
            v,
            g
          );
        if (Ou(v)) {
          if (z = Ou(v), typeof z != "function") throw Error(S(150));
          return v = z.call(v), w(
            r,
            s,
            v,
            g
          );
        }
        if (typeof v.then == "function")
          return D(
            r,
            s,
            Pi(v),
            g
          );
        if (v.$$typeof === Jl)
          return D(
            r,
            s,
            Ii(r, v),
            g
          );
        tc(r, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, s !== null && s.tag === 6 ? (e(r, s.sibling), g = n(s, v), g.return = r, r = g) : (e(r, s), g = mo(v, r.mode, g), g.return = r, r = g), i(r)) : e(r, s);
    }
    return function(r, s, v, g) {
      try {
        ei = 0;
        var z = D(
          r,
          s,
          v,
          g
        );
        return Rn = null, z;
      } catch (_) {
        if (_ === lu || _ === hf) throw _;
        var U = al(29, _, null, r.mode);
        return U.lanes = g, U.return = r, U;
      }
    };
  }
  var ja = Zh(!0), Kh = Zh(!1), xe = !1;
  function cd(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function ls(t, l) {
    t = t.updateQueue, l.updateQueue === t && (l.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function Ke(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function Je(t, l, e) {
    var a = t.updateQueue;
    if (a === null) return null;
    if (a = a.shared, ($ & 2) !== 0) {
      var n = a.pending;
      return n === null ? l.next = l : (l.next = n.next, n.next = l), a.pending = l, l = qc(t), Yh(t, null, e), l;
    }
    return rf(t, a, l, e), qc(t);
  }
  function Gu(t, l, e) {
    if (l = l.updateQueue, l !== null && (l = l.shared, (e & 4194048) !== 0)) {
      var a = l.lanes;
      a &= t.pendingLanes, e |= a, l.lanes = e, sh(t, e);
    }
  }
  function yo(t, l) {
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
  var es = !1;
  function ju() {
    if (es) {
      var t = Un;
      if (t !== null) throw t;
    }
  }
  function Xu(t, l, e, a) {
    es = !1;
    var n = t.updateQueue;
    xe = !1;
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
        var m = c.lane & -536870913, h = m !== c.lane;
        if (h ? (K & m) === m : (a & m) === m) {
          m !== 0 && m === Ga && (es = !0), d !== null && (d = d.next = {
            lane: 0,
            tag: c.tag,
            payload: c.payload,
            callback: null,
            next: null
          });
          t: {
            var b = t, w = c;
            m = l;
            var D = e;
            switch (w.tag) {
              case 1:
                if (b = w.payload, typeof b == "function") {
                  y = b.call(D, y, m);
                  break t;
                }
                y = b;
                break t;
              case 3:
                b.flags = b.flags & -65537 | 128;
              case 0:
                if (b = w.payload, m = typeof b == "function" ? b.call(D, y, m) : b, m == null) break t;
                y = at({}, y, m);
                break t;
              case 2:
                xe = !0;
            }
          }
          m = c.callback, m !== null && (t.flags |= 64, h && (t.flags |= 8192), h = n.callbacks, h === null ? n.callbacks = [m] : h.push(m));
        } else
          h = {
            lane: m,
            tag: c.tag,
            payload: c.payload,
            callback: c.callback,
            next: null
          }, d === null ? (o = d = h, f = y) : d = d.next = h, i |= m;
        if (c = c.next, c === null) {
          if (c = n.shared.pending, c === null)
            break;
          h = c, c = h.next, h.next = null, n.lastBaseUpdate = h, n.shared.pending = null;
        }
      } while (!0);
      d === null && (f = y), n.baseState = f, n.firstBaseUpdate = o, n.lastBaseUpdate = d, u === null && (n.shared.lanes = 0), ua |= i, t.lanes = i, t.memoizedState = y;
    }
  }
  function Jh(t, l) {
    if (typeof t != "function")
      throw Error(S(191, t));
    t.call(l);
  }
  function $h(t, l) {
    var e = t.callbacks;
    if (e !== null)
      for (t.callbacks = null, t = 0; t < e.length; t++)
        Jh(e[t], l);
  }
  var aa = le(null), Gc = le(0);
  function Zm(t, l) {
    t = Ne, ot(Gc, t), ot(aa, l), Ne = t | l.baseLanes;
  }
  function as() {
    ot(Gc, Ne), ot(aa, aa.current);
  }
  function fd() {
    Ne = Gc.current, xt(aa), xt(Gc);
  }
  var Lt = le(null), Qt = null;
  function $e(t) {
    var l = t.alternate;
    ot(Yt, Yt.current & 1), ot(Lt, t), Qt === null && (l === null || aa.current !== null || l.memoizedState !== null) && (Qt = t);
  }
  function ns(t) {
    ot(Yt, Yt.current), ot(Lt, t), Qt === null && (Qt = t);
  }
  function Wh(t) {
    t.tag === 22 ? (ot(Yt, Yt.current), ot(Lt, t), Qt === null && (Qt = t)) : We();
  }
  function We() {
    ot(Yt, Yt.current), ot(Lt, Lt.current);
  }
  function ol(t) {
    xt(Lt), Qt === t && (Qt = null), xt(Yt);
  }
  var Yt = le(0);
  function ai(t, l) {
    ot(Lt, Lt.current), ot(Yt, l);
  }
  function od(t) {
    xt(Yt), xt(Lt), Qt === t && (Qt = null);
  }
  function jc(t) {
    for (var l = t; l !== null; ) {
      if (l.tag === 13) {
        var e = l.memoizedState;
        if (e !== null && (e = e.dehydrated, e === null || Ys(e) || qd(e)))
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
  var be = 0, k = null, lt = null, Nt = null, Xc = !1, Hn = !1, Xa = !1, Qc = 0, ni = 0, qn = null, eb = 0;
  function gt() {
    throw Error(S(321));
  }
  function sd(t, l) {
    if (l === null) return !1;
    for (var e = 0; e < l.length && e < t.length; e++)
      if (!yl(t[e], l[e])) return !1;
    return !0;
  }
  function dd(t, l, e, a, n, u) {
    return be = u, k = l, l.memoizedState = null, l.updateQueue = null, l.lanes = 0, H.H = t === null || t.memoizedState === null ? _v : Av, Xa = !1, u = e(a, n), Xa = !1, Hn && (u = Ih(
      l,
      e,
      a,
      n
    )), Fh(t), u;
  }
  function Fh(t) {
    H.H = Vc;
    var l = lt !== null && lt.next !== null;
    if (be = 0, Nt = lt = k = null, Xc = !1, ni = 0, qn = null, l) throw Error(S(300));
    t === null || zt || (t = t.dependencies, t !== null && kc(t) && (zt = !0));
  }
  function Ih(t, l, e, a) {
    k = t;
    var n = 0;
    do {
      if (Hn && (qn = null), ni = 0, Hn = !1, 25 <= n) throw Error(S(301));
      if (n += 1, Nt = lt = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      H.H = sb, u = l(e, a);
    } while (Hn);
    return u;
  }
  function ab() {
    var t = H.H, l = t.useState()[0];
    return l = typeof l.then == "function" ? bi(l) : l, t = t.useState()[0], (lt !== null ? lt.memoizedState : null) !== t && (k.flags |= 1024), l;
  }
  function rd() {
    var t = Qc !== 0;
    return Qc = 0, t;
  }
  function md(t, l, e) {
    l.updateQueue = t.updateQueue, l.flags &= -2053, t.lanes &= ~e;
  }
  function hd(t) {
    if (Xc) {
      for (t = t.memoizedState; t !== null; ) {
        var l = t.queue;
        l !== null && (l.pending = null), t = t.next;
      }
      Xc = !1;
    }
    be = 0, Nt = lt = k = null, Hn = !1, ni = Qc = 0, qn = null;
  }
  function It() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Nt === null ? k.memoizedState = Nt = t : Nt = Nt.next = t, Nt;
  }
  function St() {
    if (lt === null) {
      var t = k.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = lt.next;
    var l = Nt === null ? k.memoizedState : Nt.next;
    if (l !== null)
      Nt = l, lt = t;
    else {
      if (t === null)
        throw k.alternate === null ? Error(S(467)) : Error(S(310));
      lt = t, t = {
        memoizedState: lt.memoizedState,
        baseState: lt.baseState,
        baseQueue: lt.baseQueue,
        queue: lt.queue,
        next: null
      }, Nt === null ? k.memoizedState = Nt = t : Nt = Nt.next = t;
    }
    return Nt;
  }
  function vf() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function bi(t) {
    var l = ni;
    return ni += 1, qn === null && (qn = []), t = Vh(qn, t, l), l = k, (Nt === null ? l.memoizedState : Nt.next) === null && (l = l.alternate, H.H = l === null || l.memoizedState === null ? _v : Av), t;
  }
  function yf(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return bi(t);
      if (t.$$typeof === Y1) return;
      if (t.$$typeof === Jl) return qt(t);
    }
    throw Error(S(438, String(t)));
  }
  function vd(t) {
    var l = null, e = k.updateQueue;
    if (e !== null && (l = e.memoCache), l == null) {
      var a = k.alternate;
      a !== null && (a = a.updateQueue, a !== null && (a = a.memoCache, a != null && (l = {
        data: a.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (l == null && (l = { data: [], index: 0 }), e === null && (e = vf(), k.updateQueue = e), e.memoCache = l, e = l.data[l.index], e === void 0)
      for (e = l.data[l.index] = Array(t), a = 0; a < t; a++)
        e[a] = x1;
    return l.index++, e;
  }
  function Se(t, l) {
    return typeof l == "function" ? l(t) : l;
  }
  function pc(t) {
    var l = St();
    return yd(l, lt, t);
  }
  function yd(t, l, e) {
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
          var m = o.revertLane;
          if (m === 0)
            f !== null && (f = f.next = {
              lane: 0,
              revertLane: 0,
              gesture: null,
              action: o.action,
              hasEagerState: o.hasEagerState,
              eagerState: o.eagerState,
              next: null
            }), y === Ga && (d = !0);
          else if ((be & m) === m) {
            o = o.next, m === Ga && (d = !0);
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
            }, f === null ? (c = f = y, i = u) : f = f.next = y, k.lanes |= m, ua |= m;
          y = o.action, Xa && e(u, y), u = o.hasEagerState ? o.eagerState : e(u, y);
        } else
          m = {
            lane: y,
            revertLane: o.revertLane,
            gesture: o.gesture,
            action: o.action,
            hasEagerState: o.hasEagerState,
            eagerState: o.eagerState,
            next: null
          }, f === null ? (c = f = m, i = u) : f = f.next = m, k.lanes |= y, ua |= y;
        o = o.next;
      } while (o !== null && o !== l);
      if (f === null ? i = u : f.next = c, !yl(u, t.memoizedState) && (zt = !0, d && (e = Un, e !== null)))
        throw e;
      t.memoizedState = u, t.baseState = i, t.baseQueue = f, a.lastRenderedState = u;
    }
    return n === null && (a.lanes = 0), [t.memoizedState, a.dispatch];
  }
  function go(t) {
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
  function Ph(t, l, e) {
    var a = k, n = St(), u = j;
    if (u) {
      if (e === void 0) throw Error(S(407));
      e = e();
    } else e = l();
    var i = !yl(
      (lt || n).memoizedState,
      e
    );
    if (i && (n.memoizedState = e, zt = !0), n = n.queue, gd(ev.bind(null, a, n, t), [
      t
    ]), t = n.getSnapshot !== l || i || Nt !== null && (Nt.memoizedState.tag & 1) !== 0, Xn(
      t ? 9 : 8,
      { destroy: void 0 },
      lv.bind(null, a, n, e, l),
      null
    ), t) {
      if (a.flags |= 2048, et === null) throw Error(S(349));
      u || (be & 127) !== 0 || tv(a, l, e);
    }
    return e;
  }
  function tv(t, l, e) {
    t.flags |= 16384, t = { getSnapshot: l, value: e }, l = k.updateQueue, l === null ? (l = vf(), k.updateQueue = l, l.stores = [t]) : (e = l.stores, e === null ? l.stores = [t] : e.push(t));
  }
  function lv(t, l, e, a) {
    l.value = e, l.getSnapshot = a, av(l) && nv(t);
  }
  function ev(t, l, e) {
    return e(function() {
      av(l) && nv(t);
    });
  }
  function av(t) {
    var l = t.getSnapshot;
    t = t.value;
    try {
      var e = l();
      return !yl(t, e);
    } catch {
      return !0;
    }
  }
  function nv(t) {
    var l = $a(t, 2);
    l !== null && nl(l, t, 2);
  }
  function us(t) {
    var l = It();
    if (typeof t == "function") {
      var e = t;
      if (t = e(), Xa) {
        ke(!0);
        try {
          e();
        } finally {
          ke(!1);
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
  function uv(t, l, e, a) {
    return t.baseState = e, yd(
      t,
      lt,
      typeof a == "function" ? a : Se
    );
  }
  function nb(t, l, e, a, n) {
    if (pf(t)) throw Error(S(485));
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
      H.T !== null ? e(!0) : u.isTransition = !1, a(u), e = l.pending, e === null ? (u.next = l.pending = u, iv(l, u)) : (u.next = e.next, l.pending = e.next = u);
    }
  }
  function iv(t, l) {
    var e = l.action, a = l.payload, n = t.state;
    if (l.isTransition) {
      var u = H.T, i = {};
      i.types = u !== null ? u.types : null, H.T = i;
      try {
        var c = e(n, a), f = H.S;
        f !== null && f(i, c), Km(t, l, c);
      } catch (o) {
        is(t, l, o);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), H.T = u;
      }
    } else
      try {
        u = e(n, a), Km(t, l, u);
      } catch (o) {
        is(t, l, o);
      }
  }
  function Km(t, l, e) {
    e !== null && typeof e == "object" && typeof e.then == "function" ? e.then(
      function(a) {
        Jm(t, l, a);
      },
      function(a) {
        return is(t, l, a);
      }
    ) : Jm(t, l, e);
  }
  function Jm(t, l, e) {
    l.status = "fulfilled", l.value = e, cv(l), t.state = e, l = t.pending, l !== null && (e = l.next, e === l ? t.pending = null : (e = e.next, l.next = e, iv(t, e)));
  }
  function is(t, l, e) {
    var a = t.pending;
    if (t.pending = null, a !== null) {
      a = a.next;
      do
        l.status = "rejected", l.reason = e, cv(l), l = l.next;
      while (l !== a);
    }
    t.action = null;
  }
  function cv(t) {
    t = t.listeners;
    for (var l = 0; l < t.length; l++) (0, t[l])();
  }
  function fv(t, l) {
    return l;
  }
  function $m(t, l) {
    if (j) {
      var e = et.formState;
      if (e !== null) {
        t: {
          var a = k;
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
            ea(a);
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
      lastRenderedReducer: fv,
      lastRenderedState: l
    }, e.queue = a, e = zv.bind(
      null,
      k,
      a
    ), a.dispatch = e, a = us(!1), u = Td.bind(
      null,
      k,
      !1,
      a.queue
    ), a = It(), n = {
      state: l,
      dispatch: null,
      action: t,
      pending: null
    }, a.queue = n, e = nb.bind(
      null,
      k,
      n,
      u,
      e
    ), n.dispatch = e, a.memoizedState = t, [l, e, !1];
  }
  function Wm(t) {
    var l = St();
    return ov(l, lt, t);
  }
  function ov(t, l, e) {
    if (l = yd(
      t,
      l,
      fv
    )[0], t = pc(Se)[0], typeof l == "object" && l !== null && typeof l.then == "function")
      try {
        var a = bi(l);
      } catch (i) {
        throw i === lu ? hf : i;
      }
    else a = l;
    l = St();
    var n = l.queue, u = n.dispatch;
    return e !== l.memoizedState && (k.flags |= 2048, Xn(
      9,
      { destroy: void 0 },
      ub.bind(null, n, e),
      null
    )), [a, u, t];
  }
  function ub(t, l) {
    t.action = l;
  }
  function Fm(t) {
    var l = St(), e = lt;
    if (e !== null)
      return ov(l, e, t);
    St(), l = l.memoizedState, e = St();
    var a = e.queue.dispatch;
    return e.memoizedState = t, [l, a, !1];
  }
  function Xn(t, l, e, a) {
    return t = { tag: t, create: e, deps: a, inst: l, next: null }, l = k.updateQueue, l === null && (l = vf(), k.updateQueue = l), e = l.lastEffect, e === null ? l.lastEffect = t.next = t : (a = e.next, e.next = t, t.next = a, l.lastEffect = t), t;
  }
  function sv() {
    return St().memoizedState;
  }
  function bc(t, l, e, a) {
    var n = It();
    k.flags |= t, n.memoizedState = Xn(
      1 | l,
      { destroy: void 0 },
      e,
      a === void 0 ? null : a
    );
  }
  function gf(t, l, e, a) {
    var n = St();
    a = a === void 0 ? null : a;
    var u = n.memoizedState.inst;
    lt !== null && a !== null && sd(a, lt.memoizedState.deps) ? n.memoizedState = Xn(l, u, e, a) : (k.flags |= t, n.memoizedState = Xn(
      1 | l,
      u,
      e,
      a
    ));
  }
  function Im(t, l) {
    bc(8390656, 8, t, l);
  }
  function gd(t, l) {
    gf(2048, 8, t, l);
  }
  function ib(t) {
    k.flags |= 4;
    var l = k.updateQueue;
    if (l === null)
      l = vf(), k.updateQueue = l, l.events = [t];
    else {
      var e = l.events;
      e === null ? l.events = [t] : e.push(t);
    }
  }
  function dv(t) {
    var l = St().memoizedState;
    return ib({ ref: l, nextImpl: t }), function() {
      if (($ & 2) !== 0) throw Error(S(440));
      return l.impl.apply(void 0, arguments);
    };
  }
  function rv(t, l) {
    return gf(4, 2, t, l);
  }
  function mv(t, l) {
    return gf(4, 4, t, l);
  }
  function hv(t, l) {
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
  function vv(t, l, e) {
    e = e != null ? e.concat([t]) : null, gf(4, 4, hv.bind(null, l, t), e);
  }
  function pd() {
  }
  function yv(t, l) {
    var e = St();
    l = l === void 0 ? null : l;
    var a = e.memoizedState;
    return l !== null && sd(l, a[1]) ? a[0] : (e.memoizedState = [t, l], t);
  }
  function gv(t, l) {
    var e = St();
    l = l === void 0 ? null : l;
    var a = e.memoizedState;
    if (l !== null && sd(l, a[1]))
      return a[0];
    if (a = t(), Xa) {
      ke(!0);
      try {
        t();
      } finally {
        ke(!1);
      }
    }
    return e.memoizedState = [a, l], a;
  }
  function bd(t, l, e) {
    return e === void 0 || (be & 1073741824) !== 0 && (K & 261930) === 0 ? t.memoizedState = l : (t.memoizedState = e, t = oy(), k.lanes |= t, ua |= t, e);
  }
  function pv(t, l, e, a) {
    return yl(e, l) ? e : aa.current !== null ? (t = bd(t, e, a), yl(t, l) || (zt = !0), t) : (be & 106) === 0 || (be & 1073741824) !== 0 && (K & 261930) === 0 ? (zt = !0, t.memoizedState = e) : (t = oy(), k.lanes |= t, ua |= t, l);
  }
  function bv(t, l, e, a, n) {
    var u = W.p;
    W.p = u !== 0 && 8 > u ? u : 8;
    var i = H.T, c = {};
    c.types = i !== null ? i.types : null, H.T = c, Td(t, !1, l, e);
    try {
      var f = n(), o = H.S;
      if (o !== null && o(c, f), f !== null && typeof f == "object" && typeof f.then == "function") {
        var d = lb(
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
  function cb() {
  }
  function cs(t, l, e, a) {
    if (t.tag !== 5) throw Error(S(476));
    var n = Sv(t).queue;
    bv(
      t,
      n,
      l,
      Ua,
      e === null ? cb : function() {
        return Tv(t), e(a);
      }
    );
  }
  function Sv(t) {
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
  function Tv(t) {
    var l = Sv(t);
    l.next === null && (l = t.alternate.memoizedState), Qu(
      t,
      l.next.queue,
      {},
      vl()
    );
  }
  function Sd() {
    return qt(Wn);
  }
  function Nv() {
    return St().memoizedState;
  }
  function Ev() {
    return St().memoizedState;
  }
  function fb(t) {
    for (var l = t.return; l !== null; ) {
      switch (l.tag) {
        case 24:
        case 3:
          var e = vl();
          t = Ke(e);
          var a = Je(l, t, e);
          a !== null && (nl(a, l, e), Gu(a, l, e)), l = { cache: nd() }, t.payload = l;
          return;
      }
      l = l.return;
    }
  }
  function ob(t, l, e) {
    var a = vl();
    e = {
      lane: a,
      revertLane: 0,
      gesture: null,
      action: e,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, pf(t) ? wv(l, e) : (e = ld(t, l, e, a), e !== null && (nl(e, t, a), Ov(e, l, a)));
  }
  function zv(t, l, e) {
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
    if (pf(t)) wv(l, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = l.lastRenderedReducer, u !== null))
        try {
          var i = l.lastRenderedState, c = u(i, e);
          if (n.hasEagerState = !0, n.eagerState = c, yl(c, i))
            return rf(t, l, n, 0), et === null && df(), !1;
        } catch {
        }
      if (e = ld(t, l, n, a), e !== null)
        return nl(e, t, a), Ov(e, l, a), !0;
    }
    return !1;
  }
  function Td(t, l, e, a) {
    if (a = {
      lane: 2,
      revertLane: Bd(),
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, pf(t)) {
      if (l) throw Error(S(479));
    } else
      l = ld(
        t,
        e,
        a,
        2
      ), l !== null && nl(l, t, 2);
  }
  function pf(t) {
    var l = t.alternate;
    return t === k || l !== null && l === k;
  }
  function wv(t, l) {
    Hn = Xc = !0;
    var e = t.pending;
    e === null ? l.next = l : (l.next = e.next, e.next = l), t.pending = l;
  }
  function Ov(t, l, e) {
    if ((e & 4194048) !== 0) {
      var a = l.lanes;
      a &= t.pendingLanes, e |= a, l.lanes = e, sh(t, e);
    }
  }
  var Vc = {
    readContext: qt,
    use: yf,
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
  }, _v = {
    readContext: qt,
    use: yf,
    useCallback: function(t, l) {
      return It().memoizedState = [
        t,
        l === void 0 ? null : l
      ], t;
    },
    useContext: qt,
    useEffect: Im,
    useImperativeHandle: function(t, l, e) {
      e = e != null ? e.concat([t]) : null, bc(
        4194308,
        4,
        hv.bind(null, l, t),
        e
      );
    },
    useLayoutEffect: function(t, l) {
      return bc(4194308, 4, t, l);
    },
    useInsertionEffect: function(t, l) {
      bc(4, 2, t, l);
    },
    useMemo: function(t, l) {
      var e = It();
      l = l === void 0 ? null : l;
      var a = t();
      if (Xa) {
        ke(!0);
        try {
          t();
        } finally {
          ke(!1);
        }
      }
      return e.memoizedState = [a, l], a;
    },
    useReducer: function(t, l, e) {
      var a = It();
      if (e !== void 0) {
        var n = e(l);
        if (Xa) {
          ke(!0);
          try {
            e(l);
          } finally {
            ke(!1);
          }
        }
      } else n = l;
      return a.memoizedState = a.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, a.queue = t, t = t.dispatch = ob.bind(
        null,
        k,
        t
      ), [a.memoizedState, t];
    },
    useRef: function(t) {
      var l = It();
      return t = { current: t }, l.memoizedState = t;
    },
    useState: function(t) {
      t = us(t);
      var l = t.queue, e = zv.bind(null, k, l);
      return l.dispatch = e, [t.memoizedState, e];
    },
    useDebugValue: pd,
    useDeferredValue: function(t, l) {
      var e = It();
      return bd(e, t, l);
    },
    useTransition: function() {
      var t = us(!1);
      return t = bv.bind(
        null,
        k,
        t.queue,
        !0,
        !1
      ), It().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, l, e) {
      var a = k, n = It();
      if (j) {
        if (e === void 0)
          throw Error(S(407));
        e = e();
      } else {
        if (e = l(), et === null)
          throw Error(S(349));
        (K & 127) !== 0 || tv(a, l, e);
      }
      n.memoizedState = e;
      var u = { value: e, getSnapshot: l };
      return n.queue = u, Im(ev.bind(null, a, u, t), [
        t
      ]), a.flags |= 2048, Xn(
        9,
        { destroy: void 0 },
        lv.bind(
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
        e = (a & ~(1 << 32 - hl(a) - 1)).toString(32) + e, l = "_" + l + "R_" + e, e = Qc++, 0 < e && (l += "H" + e.toString(32)), l += "_";
      } else
        e = eb++, l = "_" + l + "r_" + e.toString(32) + "_";
      return t.memoizedState = l;
    },
    useHostTransitionStatus: Sd,
    useFormState: $m,
    useActionState: $m,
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
      return l.queue = e, l = Td.bind(
        null,
        k,
        !0,
        e
      ), e.dispatch = l, [t, l];
    },
    useMemoCache: vd,
    useCacheRefresh: function() {
      return It().memoizedState = fb.bind(
        null,
        k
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
  }, Av = {
    readContext: qt,
    use: yf,
    useCallback: yv,
    useContext: qt,
    useEffect: gd,
    useImperativeHandle: vv,
    useInsertionEffect: rv,
    useLayoutEffect: mv,
    useMemo: gv,
    useReducer: pc,
    useRef: sv,
    useState: function() {
      return pc(Se);
    },
    useDebugValue: pd,
    useDeferredValue: function(t, l) {
      var e = St();
      return pv(
        e,
        lt.memoizedState,
        t,
        l
      );
    },
    useTransition: function() {
      var t = pc(Se)[0], l = St().memoizedState;
      return [
        typeof t == "boolean" ? t : bi(t),
        l
      ];
    },
    useSyncExternalStore: Ph,
    useId: Nv,
    useHostTransitionStatus: Sd,
    useFormState: Wm,
    useActionState: Wm,
    useOptimistic: function(t, l) {
      var e = St();
      return uv(e, lt, t, l);
    },
    useMemoCache: vd,
    useCacheRefresh: Ev,
    useEffectEvent: dv
  }, sb = {
    readContext: qt,
    use: yf,
    useCallback: yv,
    useContext: qt,
    useEffect: gd,
    useImperativeHandle: vv,
    useInsertionEffect: rv,
    useLayoutEffect: mv,
    useMemo: gv,
    useReducer: go,
    useRef: sv,
    useState: function() {
      return go(Se);
    },
    useDebugValue: pd,
    useDeferredValue: function(t, l) {
      var e = St();
      return lt === null ? bd(e, t, l) : pv(
        e,
        lt.memoizedState,
        t,
        l
      );
    },
    useTransition: function() {
      var t = go(Se)[0], l = St().memoizedState;
      return [
        typeof t == "boolean" ? t : bi(t),
        l
      ];
    },
    useSyncExternalStore: Ph,
    useId: Nv,
    useHostTransitionStatus: Sd,
    useFormState: Fm,
    useActionState: Fm,
    useOptimistic: function(t, l) {
      var e = St();
      return lt !== null ? uv(e, lt, t, l) : (e.baseState = t, [t, e.queue.dispatch]);
    },
    useMemoCache: vd,
    useCacheRefresh: Ev,
    useEffectEvent: dv
  };
  function po(t, l, e, a) {
    l = t.memoizedState, e = e(a, l), e = e == null ? l : at({}, l, e), t.memoizedState = e, t.lanes === 0 && (t.updateQueue.baseState = e);
  }
  var fs = {
    enqueueSetState: function(t, l, e) {
      t = t._reactInternals;
      var a = vl(), n = Ke(a);
      n.payload = l, e != null && (n.callback = e), l = Je(t, n, a), l !== null && (nl(l, t, a), Gu(l, t, a));
    },
    enqueueReplaceState: function(t, l, e) {
      t = t._reactInternals;
      var a = vl(), n = Ke(a);
      n.tag = 1, n.payload = l, e != null && (n.callback = e), l = Je(t, n, a), l !== null && (nl(l, t, a), Gu(l, t, a));
    },
    enqueueForceUpdate: function(t, l) {
      t = t._reactInternals;
      var e = vl(), a = Ke(e);
      a.tag = 2, l != null && (a.callback = l), l = Je(t, a, e), l !== null && (nl(l, t, e), Gu(l, t, e));
    }
  };
  function Pm(t, l, e, a, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(a, u, i) : l.prototype && l.prototype.isPureReactComponent ? !Pu(e, a) || !Pu(n, u) : !0;
  }
  function t0(t, l, e, a) {
    t = l.state, typeof l.componentWillReceiveProps == "function" && l.componentWillReceiveProps(e, a), typeof l.UNSAFE_componentWillReceiveProps == "function" && l.UNSAFE_componentWillReceiveProps(e, a), l.state !== t && fs.enqueueReplaceState(l, l.state, null);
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
  function Cv(t) {
    Hc(t);
  }
  function Dv(t) {
    console.error(t);
  }
  function Mv(t) {
    Hc(t);
  }
  function Zc(t, l) {
    try {
      var e = t.onUncaughtError;
      e(l.value, { componentStack: l.stack });
    } catch (a) {
      setTimeout(function() {
        throw a;
      });
    }
  }
  function l0(t, l, e) {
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
  function os(t, l, e) {
    return e = Ke(e), e.tag = 3, e.payload = { element: null }, e.callback = function() {
      Zc(t, l);
    }, e;
  }
  function Bv(t) {
    return t = Ke(t), t.tag = 3, t;
  }
  function Uv(t, l, e, a) {
    var n = e.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = a.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        l0(l, e, a);
      };
    }
    var i = e.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      l0(l, e, a), typeof n != "function" && (Fe === null ? Fe = /* @__PURE__ */ new Set([this]) : Fe.add(this));
      var c = a.stack;
      this.componentDidCatch(a.value, {
        componentStack: c !== null ? c : ""
      });
    });
  }
  function db(t, l, e, a, n) {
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
            return Qt === null ? tf() : e.alternate === null && pt === 0 && (pt = 3), e.flags &= -257, e.flags |= 65536, e.lanes = n, a === Lc ? e.flags |= 16384 : (l = e.updateQueue, l === null ? e.updateQueue = /* @__PURE__ */ new Set([a]) : l.add(a), wo(t, a, n)), !1;
          case 22:
            return e.flags |= 65536, a === Lc ? e.flags |= 16384 : (l = e.updateQueue, l === null ? (l = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([a])
            }, e.updateQueue = l) : (e = l.retryQueue, e === null ? l.retryQueue = /* @__PURE__ */ new Set([a]) : e.add(a)), wo(t, a, n)), !1;
        }
        throw Error(S(435, e.tag));
      }
      return wo(t, a, n), tf(), !1;
    }
    if (j)
      return l = Lt.current, l !== null ? ((l.flags & 65536) === 0 && (l.flags |= 256), l.flags |= 65536, l.lanes = n, a !== Fo && (t = Error(S(422), { cause: a }), li(wl(t, e)))) : (a !== Fo && (l = Error(S(423), {
        cause: a
      }), li(
        wl(l, e)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, a = wl(a, e), n = os(
        t.stateNode,
        a,
        n
      ), yo(t, n), pt !== 4 && (pt = 2)), !1;
    var u = Error(S(520), { cause: a });
    if (u = wl(u, e), Ju === null ? Ju = [u] : Ju.push(u), pt !== 4 && (pt = 2), l === null) return !0;
    a = wl(a, e), e = l;
    do {
      switch (e.tag) {
        case 3:
          return e.flags |= 65536, t = n & -n, e.lanes |= t, t = os(e.stateNode, a, t), yo(e, t), !1;
        case 1:
          if (l = e.type, u = e.stateNode, (e.flags & 128) === 0 && (typeof l.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (Fe === null || !Fe.has(u))))
            return e.flags |= 65536, n &= -n, e.lanes |= n, n = Bv(n), Uv(
              n,
              t,
              e,
              a
            ), yo(e, n), !1;
          break;
        case 22:
          if (e.memoizedState !== null)
            return e.flags |= 65536, !1;
      }
      e = e.return;
    } while (e !== null);
    return !1;
  }
  var Nd = Error(S(461)), zt = !1;
  function wt(t, l, e, a) {
    l.child = t === null ? Kh(l, null, e, a) : ja(
      l,
      t.child,
      e,
      a
    );
  }
  function e0(t, l, e, a, n) {
    e = e.render;
    var u = l.ref;
    if ("ref" in a) {
      var i = {};
      for (var c in a)
        c !== "ref" && (i[c] = a[c]);
    } else i = a;
    return La(l), a = dd(
      t,
      l,
      e,
      i,
      u,
      n
    ), c = rd(), t !== null && !zt ? (md(t, l, n), Te(t, l, n)) : (j && c && mf(l), l.flags |= 1, wt(t, l, a, n), l.child);
  }
  function a0(t, l, e, a, n) {
    if (t === null) {
      var u = e.type;
      return typeof u == "function" && !ed(u) && u.defaultProps === void 0 && e.compare === null ? (l.tag = 15, l.type = u, Rv(
        t,
        l,
        u,
        a,
        n
      )) : (t = vc(
        e.type,
        null,
        a,
        l,
        l.mode,
        n
      ), t.ref = l.ref, t.return = l, l.child = t);
    }
    if (u = t.child, !zd(t, n)) {
      var i = u.memoizedProps;
      if (e = e.compare, e = e !== null ? e : Pu, e(i, a) && t.ref === l.ref)
        return Te(t, l, n);
    }
    return l.flags |= 1, t = ve(u, a), t.ref = l.ref, t.return = l, l.child = t;
  }
  function Rv(t, l, e, a, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (Pu(u, a) && t.ref === l.ref)
        if (zt = !1, l.pendingProps = a = u, zd(t, n))
          (t.flags & 131072) !== 0 && (zt = !0);
        else
          return l.lanes = t.lanes, Te(t, l, n);
    }
    return ss(
      t,
      l,
      e,
      a,
      n
    );
  }
  function Hv(t, l, e, a) {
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
        return n0(
          t,
          l,
          u,
          e,
          a
        );
      }
      if ((e & 536870912) !== 0)
        l.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && gc(
          l,
          u !== null ? u.cachePool : null
        ), u !== null ? Zm(l, u) : as(), Wh(l);
      else
        return a = l.lanes = 536870912, n0(
          t,
          l,
          u !== null ? u.baseLanes | e : e,
          e,
          a
        );
    } else
      u !== null ? (gc(l, u.cachePool), Zm(l, u), We(), l.memoizedState = null) : (t !== null && gc(l, null), as(), We());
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
  function n0(t, l, e, a, n) {
    var u = ud();
    return u = u === null ? null : { parent: Et._currentValue, pool: u }, l.memoizedState = {
      baseLanes: e,
      cachePool: u
    }, t !== null && gc(l, null), as(), Wh(l), t !== null && ka(t, l, a, !0), l.childLanes = n, null;
  }
  function Sc(t, l) {
    return l = bf(
      { mode: l.mode, children: l.children },
      t.mode
    ), l.ref = t.ref, t.child = l, l.return = t, l;
  }
  function u0(t, l, e) {
    return ja(l, t.child, null, e), t = Sc(l, l.pendingProps), t.flags |= 2, ol(l), l.memoizedState = null, t;
  }
  function rb(t, l, e) {
    var a = l.pendingProps, n = (l.flags & 128) !== 0;
    if (l.flags &= -129, t === null) {
      if (j) {
        if (a.mode === "hidden")
          return t = Sc(l, a), l.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, Vu(null, t);
        if (ns(l), (t = ft) ? (t = Hy(
          t,
          Ol
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (l.memoizedState = {
          dehydrated: t,
          treeContext: la !== null ? { id: Wl, overflow: Fl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, e = Lh(t), e.return = l, l.child = e, Bt = l, ft = null)) : t = null, t === null) throw ea(l);
        return l.lanes = 536870912, null;
      }
      return Sc(l, a);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (ns(l), n)
        if (l.flags & 256)
          l.flags &= -257, l = u0(
            t,
            l,
            e
          );
        else if (l.memoizedState !== null)
          l.child = t.child, l.flags |= 128, l = null;
        else throw Error(S(558));
      else if (zt || ka(t, l, e, !1), n = (e & t.childLanes) !== 0, zt || n) {
        if (aa.current === null) {
          if (a = et, a !== null && (i = dh(a, e), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, $a(t, i), nl(a, t, i), Nd;
          tf();
        }
        l = u0(
          t,
          l,
          e
        );
      } else
        t = u.treeContext, ft = _l(i.nextSibling), Bt = l, j = !0, Ze = null, Ol = !1, t !== null && jh(l, t), l = Sc(l, a), l.flags |= 134221824;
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
  function ss(t, l, e, a, n) {
    return La(l), e = dd(
      t,
      l,
      e,
      a,
      void 0,
      n
    ), a = rd(), t !== null && !zt ? (md(t, l, n), Te(t, l, n)) : (j && a && mf(l), l.flags |= 1, wt(t, l, e, n), l.child);
  }
  function i0(t, l, e, a, n, u) {
    return La(l), l.updateQueue = null, e = Ih(
      l,
      a,
      e,
      n
    ), Fh(t), a = rd(), t !== null && !zt ? (md(t, l, u), Te(t, l, u)) : (j && a && mf(l), l.flags |= 1, wt(t, l, e, u), l.child);
  }
  function c0(t, l, e, a, n) {
    if (La(l), l.stateNode === null) {
      var u = On, i = e.contextType;
      typeof i == "object" && i !== null && (u = qt(i)), u = new e(a, u), l.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = fs, l.stateNode = u, u._reactInternals = l, u = l.stateNode, u.props = a, u.state = l.memoizedState, u.refs = {}, cd(l), i = e.contextType, u.context = typeof i == "object" && i !== null ? qt(i) : On, u.state = l.memoizedState, i = e.getDerivedStateFromProps, typeof i == "function" && (po(
        l,
        e,
        i,
        a
      ), u.state = l.memoizedState), typeof e.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && fs.enqueueReplaceState(u, u.state, null), Xu(l, a, u, n), ju(), u.state = l.memoizedState), typeof u.componentDidMount == "function" && (l.flags |= 4194308), a = !0;
    } else if (t === null) {
      u = l.stateNode;
      var c = l.memoizedProps, f = Qa(e, c);
      u.props = f;
      var o = u.context, d = e.contextType;
      i = On, typeof d == "object" && d !== null && (i = qt(d));
      var y = e.getDerivedStateFromProps;
      d = typeof y == "function" || typeof u.getSnapshotBeforeUpdate == "function", c = l.pendingProps !== c, d || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (c || o !== i) && t0(
        l,
        u,
        a,
        i
      ), xe = !1;
      var m = l.memoizedState;
      u.state = m, Xu(l, a, u, n), ju(), o = l.memoizedState, c || m !== o || xe ? (typeof y == "function" && (po(
        l,
        e,
        y,
        a
      ), o = l.memoizedState), (f = xe || Pm(
        l,
        e,
        f,
        a,
        m,
        o,
        i
      )) ? (d || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (l.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (l.flags |= 4194308), l.memoizedProps = a, l.memoizedState = o), u.props = a, u.state = o, u.context = i, a = f) : (typeof u.componentDidMount == "function" && (l.flags |= 4194308), a = !1);
    } else {
      u = l.stateNode, ls(t, l), i = l.memoizedProps, d = Qa(e, i), u.props = d, y = l.pendingProps, m = u.context, o = e.contextType, f = On, typeof o == "object" && o !== null && (f = qt(o)), c = e.getDerivedStateFromProps, (o = typeof c == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== y || m !== f) && t0(
        l,
        u,
        a,
        f
      ), xe = !1, m = l.memoizedState, u.state = m, Xu(l, a, u, n), ju();
      var h = l.memoizedState;
      i !== y || m !== h || xe || t !== null && t.dependencies !== null && kc(t.dependencies) ? (typeof c == "function" && (po(
        l,
        e,
        c,
        a
      ), h = l.memoizedState), (d = xe || Pm(
        l,
        e,
        d,
        a,
        m,
        h,
        f
      ) || t !== null && t.dependencies !== null && kc(t.dependencies)) ? (o || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(a, h, f), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        a,
        h,
        f
      )), typeof u.componentDidUpdate == "function" && (l.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (l.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && m === t.memoizedState || (l.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && m === t.memoizedState || (l.flags |= 1024), l.memoizedProps = a, l.memoizedState = h), u.props = a, u.state = h, u.context = f, a = d) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && m === t.memoizedState || (l.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && m === t.memoizedState || (l.flags |= 1024), a = !1);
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
  function f0(t, l, e, a) {
    return Ya(), l.flags |= 256, wt(t, l, e, a), l.child;
  }
  var ds = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function rs(t) {
    return { baseLanes: t, cachePool: Qh() };
  }
  function ms(t, l, e) {
    return t = t !== null ? t.childLanes & ~e : 0, l && (t |= dl), t;
  }
  function qv(t, l, e) {
    var a = l.pendingProps, n = !1, u = (l.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (Yt.current & 2) !== 0), i && (n = !0, l.flags &= -129), i = (l.flags & 32) !== 0, l.flags &= -33, t === null) {
      if (j) {
        if (n ? $e(l) : We(), (t = ft) ? (t = Hy(
          t,
          Ol
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (l.memoizedState = {
          dehydrated: t,
          treeContext: la !== null ? { id: Wl, overflow: Fl } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, e = Lh(t), e.return = l, l.child = e, Bt = l, ft = null)) : t = null, t === null) throw ea(l);
        return qd(t) ? l.lanes = 32 : l.lanes = 536870912, null;
      }
      return u = a.children, a = a.fallback, n ? (We(), n = l.mode, u = bf(
        { mode: "hidden", children: u },
        n
      ), a = Ra(
        a,
        n,
        e,
        null
      ), u.return = l, a.return = l, u.sibling = a, l.child = u, a = l.child, a.memoizedState = rs(e), a.childLanes = ms(
        t,
        i,
        e
      ), l.memoizedState = ds, Vu(null, a)) : ($e(l), Ed(l, u));
    }
    var c = t.memoizedState;
    if (c !== null) {
      var f = c.dehydrated;
      if (f !== null)
        return mb(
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
    return n ? (We(), n = a.fallback, u = l.mode, c = t.child, f = c.sibling, a = ve(c, {
      mode: "hidden",
      children: a.children
    }), a.subtreeFlags = c.subtreeFlags & 1206910976, f !== null ? n = ve(f, n) : (n = Ra(
      n,
      u,
      e,
      null
    ), n.flags |= 2), n.return = l, a.return = l, a.sibling = n, l.child = a, Vu(null, a), a = l.child, n = t.child.memoizedState, n === null ? n = rs(e) : (u = n.cachePool, u !== null ? (c = Et._currentValue, u = u.parent !== c ? { parent: c, pool: c } : u) : u = Qh(), n = {
      baseLanes: n.baseLanes | e,
      cachePool: u
    }), a.memoizedState = n, a.childLanes = ms(
      t,
      i,
      e
    ), l.memoizedState = ds, Vu(t.child, a)) : ($e(l), e = t.child, t = e.sibling, e = ve(e, {
      mode: "visible",
      children: a.children
    }), e.return = l, e.sibling = null, t !== null && (i = l.deletions, i === null ? (l.deletions = [t], l.flags |= 16) : i.push(t)), l.child = e, l.memoizedState = null, e);
  }
  function Ed(t, l) {
    return l = bf(
      { mode: "visible", children: l },
      t.mode
    ), l.return = t, t.child = l;
  }
  function bf(t, l) {
    return t = al(22, t, null, l), t.lanes = 0, t;
  }
  function lc(t, l, e) {
    return ja(l, t.child, null, e), t = Ed(
      l,
      l.pendingProps.children
    ), t.flags |= 2, l.memoizedState = null, t;
  }
  function mb(t, l, e, a, n, u, i, c) {
    if (e)
      return l.flags & 256 ? ($e(l), l.flags &= -257, lc(
        t,
        l,
        c
      )) : l.memoizedState !== null ? (We(), l.child = t.child, l.flags |= 128, null) : (We(), u = n.fallback, i = l.mode, n = bf(
        { mode: "visible", children: n.children },
        i
      ), u = Ra(
        u,
        i,
        c,
        null
      ), u.flags |= 2, n.return = l, u.return = l, n.sibling = u, l.child = n, ja(l, t.child, null, c), n = l.child, n.memoizedState = rs(c), n.childLanes = ms(
        t,
        a,
        c
      ), l.memoizedState = ds, Vu(null, n));
    if ($e(l), qd(u)) {
      if (a = u.nextSibling && u.nextSibling.dataset, a) var f = a.dgst;
      return a = f, a !== "" && (n = Error(S(419)), n.stack = "", n.digest = a, li({ value: n, source: null, stack: null })), lc(
        t,
        l,
        c
      );
    }
    if (zt || ka(t, l, c, !1), a = (c & t.childLanes) !== 0, zt || a) {
      if (aa.current !== null)
        return lc(
          t,
          l,
          c
        );
      if (a = et, a !== null && (n = dh(
        a,
        c
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, $a(t, n), nl(a, t, n), Nd;
      return Ys(u) || tf(), lc(
        t,
        l,
        c
      );
    }
    return Ys(u) ? (l.flags |= 192, l.child = t.child, null) : (t = i.treeContext, ft = _l(u.nextSibling), Bt = l, j = !0, Ze = null, Ol = !1, t !== null && jh(l, t), l = Ed(
      l,
      n.children
    ), l.flags |= 134221824, l);
  }
  function o0(t, l, e) {
    t.lanes |= l;
    var a = t.alternate;
    a !== null && (a.lanes |= l), yc(t.return, l, e);
  }
  function s0(t) {
    for (var l = null; t !== null; ) {
      var e = t.alternate;
      e !== null && jc(e) === null && (l = t), t = t.sibling;
    }
    return l;
  }
  function ec(t, l, e, a, n, u) {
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
  function bo(t) {
    var l = t.child;
    for (t.child = null; l !== null; ) {
      var e = l.sibling;
      l.sibling = t.child, t.child = l, l = e;
    }
  }
  function hs(t, l, e) {
    var a = l.pendingProps, n = a.revealOrder, u = a.tail;
    a = a.children;
    var i = Yt.current;
    if (l.flags & 128)
      return ai(l, i), null;
    var c = (i & 2) !== 0;
    if (c ? (i = i & 1 | 2, l.flags |= 128) : i &= 1, ai(l, i), n === "backwards" && t !== null ? (bo(t), wt(t, l, a, e), bo(t)) : wt(t, l, a, e), a = j ? ti : 0, !c && t !== null && (t.flags & 128) !== 0)
      t: for (t = l.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && o0(t, e, l);
        else if (t.tag === 19)
          o0(t, e, l);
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
        e = s0(l.child), e === null ? (n = l.child, l.child = null) : (n = e.sibling, e.sibling = null, bo(l)), ec(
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
          if (t = n.alternate, t !== null && jc(t) === null) {
            l.child = n;
            break;
          }
          t = n.sibling, n.sibling = e, e = n, n = t;
        }
        ec(
          l,
          !0,
          e,
          null,
          u,
          a
        );
        break;
      case "together":
        ec(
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
        e = s0(l.child), e === null ? (n = l.child, l.child = null) : (n = e.sibling, e.sibling = null), ec(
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
  function d0(t, l, e) {
    var a = l.pendingProps;
    return Ge(l, l.type, a.value), wt(t, l, a.children, e), l.child;
  }
  function Te(t, l, e) {
    if (t !== null && (l.dependencies = t.dependencies), ua |= l.lanes, (e & l.childLanes) === 0)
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
  function zd(t, l) {
    return (t.lanes & l) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && kc(t)));
  }
  function hb(t, l, e) {
    switch (l.tag) {
      case 3:
        Mc(l, l.stateNode.containerInfo), Ge(l, Et, t.memoizedState.cache), Ya();
        break;
      case 27:
      case 5:
        Go(l);
        break;
      case 4:
        Mc(l, l.stateNode.containerInfo);
        break;
      case 10:
        Ge(
          l,
          l.type,
          l.memoizedProps.value
        );
        break;
      case 31:
        if (l.memoizedState !== null)
          return l.flags |= 128, ns(l), null;
        break;
      case 13:
        var a = l.memoizedState;
        if (a !== null) {
          if (a.dehydrated !== null)
            return $e(l), l.flags |= 128, null;
          a = ka(
            t,
            l,
            e,
            !1
          );
          var n = l.child.childLanes;
          return a || (e & n) !== 0 ? qv(t, l, e) : ($e(l), t = Te(
            t,
            l,
            e
          ), t !== null ? t.sibling : null);
        }
        $e(l);
        break;
      case 19:
        if (l.flags & 128)
          return hs(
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
            return hs(
              t,
              l,
              e
            );
          l.flags |= 128;
        }
        if (n = l.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), ai(l, Yt.current), a) break;
        return null;
      case 22:
        return l.lanes = 0, Hv(
          t,
          l,
          e,
          l.pendingProps
        );
      case 24:
        Ge(l, Et, t.memoizedState.cache);
    }
    return Te(t, l, e);
  }
  function xv(t, l, e) {
    if (t !== null)
      if (t.memoizedProps !== l.pendingProps)
        zt = !0;
      else {
        if (!zd(t, e) && (l.flags & 128) === 0)
          return zt = !1, hb(
            t,
            l,
            e
          );
        zt = (t.flags & 131072) !== 0;
      }
    else
      zt = !1, j && (l.flags & 1048576) !== 0 && Gh(l, ti, l.index);
    switch (l.lanes = 0, l.tag) {
      case 16:
        t: {
          var a = l.pendingProps;
          if (t = Ca(l.elementType), l.type = t, typeof t == "function")
            ed(t) ? (a = Qa(t, a), l.tag = 1, l = c0(
              null,
              l,
              t,
              a,
              e
            )) : (l.tag = 0, l = ss(
              null,
              l,
              t,
              a,
              e
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === Xs) {
                l.tag = 11, l = e0(
                  null,
                  l,
                  t,
                  a,
                  e
                );
                break t;
              } else if (n === Qs) {
                l.tag = 14, l = a0(
                  null,
                  l,
                  t,
                  a,
                  e
                );
                break t;
              } else if (n === Jl) {
                l.tag = 10, l.type = t, l = d0(
                  null,
                  l,
                  e
                );
                break t;
              }
            }
            throw l = ko(t) || t, Error(S(306, l, ""));
          }
        }
        return l;
      case 0:
        return ss(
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
        ), c0(
          t,
          l,
          a,
          n,
          e
        );
      case 3:
        t: {
          if (Mc(
            l,
            l.stateNode.containerInfo
          ), t === null) throw Error(S(387));
          a = l.pendingProps;
          var u = l.memoizedState;
          n = u.element, ls(t, l), Xu(l, a, null, e);
          var i = l.memoizedState;
          if (a = i.cache, Ge(l, Et, a), a !== u.cache && Po(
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
              l = f0(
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
              ), li(n), l = f0(
                t,
                l,
                a,
                e
              );
              break t;
            } else
              for (t = l.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, ft = _l(t.firstChild), Bt = l, j = !0, Ze = null, Ol = !0, e = Kh(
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
        return vn(t, l), t === null ? (e = Y0(
          l.type,
          null,
          l.pendingProps,
          null
        )) ? l.memoizedState = e : j || (l.stateNode = Oy(
          l.type,
          l.pendingProps,
          Ve.current,
          l
        )) : l.memoizedState = Y0(
          l.type,
          t.memoizedProps,
          l.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return Go(l), t === null && j && (a = l.stateNode = qy(
          l.type,
          l.pendingProps,
          Ve.current
        ), Bt = l, Ol = !0, n = ft, ca(l.type) ? (ks = n, ft = _l(a.firstChild)) : ft = n), wt(
          t,
          l,
          l.pendingProps.children,
          e
        ), vn(t, l), t === null && (l.flags |= 4194304), l.child;
      case 5:
        return t === null && j && ((n = a = ft) && (a = iS(
          a,
          l.type,
          l.pendingProps,
          Ol
        ), a !== null ? (l.stateNode = a, Bt = l, ft = _l(a.firstChild), Ol = !1, n = !0) : n = !1), n || ea(l)), Go(l), n = l.type, u = l.pendingProps, i = t !== null ? t.memoizedProps : null, a = u.children, Hs(n, u) ? a = null : i !== null && Hs(n, i) && (l.flags |= 32), l.memoizedState !== null && (n = dd(
          t,
          l,
          ab,
          null,
          null,
          e
        ), Wn._currentValue = n), vn(t, l), wt(t, l, a, e), l.child;
      case 6:
        return t === null && j && ((t = e = ft) && (e = cS(
          e,
          l.pendingProps,
          Ol
        ), e !== null ? (l.stateNode = e, Bt = l, ft = null, t = !0) : t = !1), t || ea(l)), null;
      case 13:
        return qv(t, l, e);
      case 4:
        return Mc(
          l,
          l.stateNode.containerInfo
        ), a = l.pendingProps, t === null ? l.child = ja(
          l,
          null,
          a,
          e
        ) : wt(t, l, a, e), l.child;
      case 11:
        return e0(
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
        return d0(t, l, e);
      case 9:
        return n = l.type._context, a = l.pendingProps.children, La(l), n = qt(n), a = a(n), l.flags |= 1, wt(t, l, a, e), l.child;
      case 14:
        return a0(
          t,
          l,
          l.type,
          l.pendingProps,
          e
        );
      case 15:
        return Rv(
          t,
          l,
          l.type,
          l.pendingProps,
          e
        );
      case 19:
        return hs(t, l, e);
      case 31:
        return rb(t, l, e);
      case 22:
        return Hv(
          t,
          l,
          e,
          l.pendingProps
        );
      case 24:
        return La(l), a = qt(Et), t === null ? (n = ud(), n === null && (n = et, u = nd(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= e), n = u), l.memoizedState = { parent: a, cache: n }, cd(l), Ge(l, Et, n)) : ((t.lanes & e) !== 0 && (ls(t, l), Xu(l, null, null, e), ju()), n = t.memoizedState, u = l.memoizedState, n.parent !== a ? (n = { parent: a, cache: a }, l.memoizedState = n, l.lanes === 0 && (l.memoizedState = l.updateQueue.baseState = n), Ge(l, Et, a)) : (a = u.cache, Ge(l, Et, a), a !== n.cache && Po(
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
        }), a = l.pendingProps, a.name != null && a.name !== "auto" ? l.flags |= t === null ? 18882560 : 18874368 : j && mf(l), t !== null && t.memoizedProps.name !== a.name ? l.flags |= 4194816 : vn(t, l), wt(t, l, a.children, e), l.child;
      case 29:
        throw l.pendingProps;
    }
    throw Error(S(156, l.tag));
  }
  function re(t) {
    t.flags |= 4;
  }
  function So(t, l, e, a, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = e === null ? G0(l, a) : G0(l, a) && (a.src !== e.src || a.srcSet !== e.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (ry()) t.flags |= 8192;
        else
          throw qa = Lc, id;
    } else t.flags &= -16777217;
  }
  function r0(t, l) {
    if (l.type !== "stylesheet" || (l.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !Ly(l))
      if (ry()) t.flags |= 8192;
      else
        throw qa = Lc, id;
  }
  function ac(t, l) {
    l !== null && (t.flags |= 4), t.flags & 16384 && (l = t.tag !== 22 ? fh() : 536870912, t.lanes |= l, Qn |= l);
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
  function vb(t, l, e) {
    var a = l.pendingProps;
    switch (ad(l), l.tag) {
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
        return e = l.stateNode, a = null, t !== null && (a = t.memoizedState.cache), l.memoizedState.cache !== a && (l.flags |= 2048), ye(Et), Ln(), e.pendingContext && (e.context = e.pendingContext, e.pendingContext = null), (t === null || t.child === null) && (mn(l) ? re(l) : t === null || t.memoizedState.isDehydrated && (l.flags & 256) === 0 || (l.flags |= 1024, vo())), ct(l), null;
      case 26:
        var n = l.type, u = l.memoizedState;
        return t === null ? (re(l), u !== null ? (ct(l), r0(l, u)) : (ct(l), So(
          l,
          n,
          null,
          a,
          e
        ))) : u ? u !== t.memoizedState ? (re(l), ct(l), r0(l, u)) : (ct(l), l.flags &= -16777217) : (t = t.memoizedProps, t !== a && re(l), ct(l), So(
          l,
          n,
          t,
          a,
          e
        )), null;
      case 27:
        if (Bc(l), e = Ve.current, n = l.type, t !== null && l.stateNode != null)
          t.memoizedProps !== a && re(l);
        else {
          if (!a) {
            if (l.stateNode === null)
              throw Error(S(166));
            return ct(l), l.subtreeFlags &= -33554433, null;
          }
          t = Il.current, mn(l) ? km(l, t) : (t = qy(n, a, e), l.stateNode = t, re(l));
        }
        return ct(l), l.subtreeFlags &= -33554433, null;
      case 5:
        if (Bc(l), n = l.type, t !== null && l.stateNode != null)
          t.memoizedProps !== a && re(l);
        else {
          if (!a) {
            if (l.stateNode === null)
              throw Error(S(166));
            return ct(l), l.subtreeFlags &= -33554433, null;
          }
          if (u = Il.current, mn(l))
            km(l, u);
          else {
            var i = ci(
              Ve.current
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
        return ct(l), l.subtreeFlags &= -33554433, So(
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
          if (t = Ve.current, mn(l)) {
            if (t = l.stateNode, e = l.memoizedProps, a = null, n = Bt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  a = n.memoizedProps;
              }
            t[Ht] = l, t = !!(t.nodeValue === e || a !== null && a.suppressHydrationWarning === !0 || zy(t.nodeValue, e)), t || ea(l, !0);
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
            e = vo(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = e), t = !0;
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
            n = vo(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return l.flags & 256 ? (ol(l), l) : (ol(l), null);
        }
        return ol(l), (l.flags & 128) !== 0 ? (l.lanes = e, l) : (e = a !== null, t = t !== null && t.memoizedState !== null, e && (a = l.child, n = null, a.alternate !== null && a.alternate.memoizedState !== null && a.alternate.memoizedState.cachePool !== null && (n = a.alternate.memoizedState.cachePool.pool), u = null, a.memoizedState !== null && a.memoizedState.cachePool !== null && (u = a.memoizedState.cachePool.pool), u !== n && (a.flags |= 2048)), e !== t && e && (l.child.flags |= 8192), ac(l, l.updateQueue), ct(l), null);
      case 4:
        return Ln(), t === null && Ud(l.stateNode.containerInfo), l.flags |= 67108864, ct(l), null;
      case 10:
        return ye(l.type), ct(l), null;
      case 19:
        if (od(l), a = l.memoizedState, a === null) return ct(l), null;
        if (n = (l.flags & 128) !== 0, u = a.rendering, u === null)
          if (n) Au(a, !1);
          else {
            if (pt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = l.child; t !== null; ) {
                if (u = jc(t), u !== null) {
                  for (l.flags |= 128, Au(a, !1), t = u.updateQueue, l.updateQueue = t, ac(l, t), l.subtreeFlags = 0, t = e, e = l.child; e !== null; )
                    kh(e, t), e = e.sibling;
                  return ai(
                    l,
                    Yt.current & 1 | 2
                  ), j && me(l, a.treeForkCount), l.child;
                }
                t = t.sibling;
              }
            a.tail !== null && rl() > Ic && (l.flags |= 128, n = !0, Au(a, !1), l.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = jc(u), t !== null) {
              if (l.flags |= 128, n = !0, t = t.updateQueue, l.updateQueue = t, ac(l, t), Au(a, !0), a.tail === null && a.tailMode !== "collapsed" && a.tailMode !== "visible" && !u.alternate && !j)
                return ct(l), null;
            } else
              2 * rl() - a.renderingStartTime > Ic && e !== 536870912 && (l.flags |= 128, n = !0, Au(a, !1), l.lanes = 4194304);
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
        return ol(l), fd(), a = l.memoizedState !== null, t !== null ? t.memoizedState !== null !== a && (l.flags |= 8192) : a && (l.flags |= 8192), a ? (e & 536870912) !== 0 && (l.flags & 128) === 0 && (ct(l), l.subtreeFlags & 6 && (l.flags |= 8192)) : ct(l), e = l.updateQueue, e !== null && ac(l, e.retryQueue), e = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (e = t.memoizedState.cachePool.pool), a = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (a = l.memoizedState.cachePool.pool), a !== e && (l.flags |= 2048), t !== null && xt(Ha), null;
      case 24:
        return e = null, t !== null && (e = t.memoizedState.cache), l.memoizedState.cache !== e && (l.flags |= 2048), ye(Et), ct(l), null;
      case 25:
        return null;
      case 30:
        return l.flags |= 33554432, ct(l), null;
    }
    throw Error(S(156, l.tag));
  }
  function yb(t, l) {
    switch (ad(l), l.tag) {
      case 1:
        return t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, l) : null;
      case 3:
        return ye(Et), Ln(), t = l.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (l.flags = t & -65537 | 128, l) : null;
      case 26:
      case 27:
      case 5:
        return Bc(l), null;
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
        return od(l), t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, t = l.memoizedState, t !== null && (t.rendering = null, t.tail = null), l.flags |= 4, l) : null;
      case 4:
        return Ln(), null;
      case 10:
        return ye(l.type), null;
      case 22:
      case 23:
        return ol(l), fd(), t !== null && xt(Ha), t = l.flags, t & 65536 ? (l.flags = t & -65537 | 128, l) : null;
      case 24:
        return ye(Et), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function Yv(t, l) {
    switch (ad(l), l.tag) {
      case 3:
        ye(Et), Ln();
        break;
      case 26:
      case 27:
      case 5:
        Bc(l);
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
        od(l);
        break;
      case 10:
        ye(l.type);
        break;
      case 22:
      case 23:
        ol(l), fd(), t !== null && xt(Ha);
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
  function na(t, l, e) {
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
  function kv(t) {
    var l = t.updateQueue;
    if (l !== null) {
      var e = t.stateNode;
      try {
        $h(l, e);
      } catch (a) {
        tt(t, t.return, a);
      }
    }
  }
  function Lv(t, l, e) {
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
            (n.ref === null || n.ref.name !== u) && (n.ref = Dy(u)), a = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new gl(t);
              ul(
                t.child,
                !1,
                nS,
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
  function Kc(t, l) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && l !== null)
      for (var e = 0; e < l.length; e++)
        Ry(
          t.stateNode,
          l[e]
        );
  }
  function m0(t) {
    for (var l = t.return; l !== null && (Od(l) && Ry(t.stateNode, l.stateNode), !wd(l)); )
      l = l.return;
  }
  function Zu(t) {
    for (var l = t.return; l !== null && (Od(l) && uS(t.stateNode, l.stateNode), !wd(l)); )
      l = l.return;
  }
  function wd(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function Od(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function vs(t) {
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
  function To(t, l, e) {
    try {
      var a = t.stateNode;
      Lb(a, t.type, e, l), a[il] = l;
    } catch (n) {
      tt(t, t.return, n);
    }
  }
  function Gv(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && ca(t.type) || t.tag === 4;
  }
  function No(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || Gv(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && ca(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function ys(t, l, e, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, l ? (e.nodeType === 9 ? e.body : e.nodeName === "HTML" ? e.ownerDocument.body : e).insertBefore(n, l) : (l = e.nodeType === 9 ? e.body : e.nodeName === "HTML" ? e.ownerDocument.body : e, l.appendChild(n), e = e._reactRootContainer, e != null || l.onclick !== null || (l.onclick = $l)), Kc(t, a), J = !0;
    else if (n !== 4 && (n === 27 && (Kc(t, a), a = null, ca(t.type) && (e = t.stateNode, l = null)), t = t.child, t !== null))
      for (ys(
        t,
        l,
        e,
        a
      ), t = t.sibling; t !== null; )
        ys(
          t,
          l,
          e,
          a
        ), t = t.sibling;
  }
  function Jc(t, l, e, a) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, l ? e.insertBefore(n, l) : e.appendChild(n), Kc(t, a), J = !0;
    else if (n !== 4 && (n === 27 && (Kc(t, a), a = null, ca(t.type) && (e = t.stateNode)), t = t.child, t !== null))
      for (Jc(
        t,
        l,
        e,
        a
      ), t = t.sibling; t !== null; )
        Jc(
          t,
          l,
          e,
          a
        ), t = t.sibling;
  }
  function jv(t) {
    var l = t.stateNode, e = t.memoizedProps;
    try {
      for (var a = t.type, n = l.attributes; n.length; )
        l.removeAttributeNode(n[0]);
      kt(l, a, e), l[Ht] = t, l[il] = e;
    } catch (u) {
      tt(t, t.return, u);
    }
  }
  var $c = !1, sl = null;
  function h0(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && ($c = !0);
  }
  var Kl = null;
  function v0() {
    var t = Kl;
    return Kl = null, t;
  }
  var el = 0;
  function eu(t, l, e, a, n) {
    return el = 0, Xv(
      t.child,
      l,
      e,
      a,
      n
    );
  }
  function Xv(t, l, e, a, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (a !== null) {
          var c = qs(i);
          a.push(c), c.view && (u = !0);
        } else
          u || qs(i).view && (u = !0);
        $c = !0, _y(
          i,
          el === 0 ? l : l + "_" + el,
          e
        ), el++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || Xv(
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
      t.tag === 5 ? Ay(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && l || te(
        t.child,
        l
      )), t = t.sibling;
  }
  function Tc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (Tc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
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
  function gs(t, l) {
    if (t.tag === 30) {
      var e = t.stateNode, a = t.memoizedProps, n = pe(a, e), u = ze(
        a.default,
        e.paired ? a.share : a.enter
      );
      u !== "none" ? eu(t, n, u, null, !1) ? (Tc(t), e.paired || l || Vn(t, a.onEnter)) : te(t.child, !1) : Tc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        gs(t, l), t = t.sibling;
    else Tc(t);
  }
  function ps(t) {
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
            ps(t);
          }
          t = t.sibling;
        }
    }
  }
  function bs(t) {
    if (t.tag === 30) {
      var l = t.memoizedProps, e = pe(l, t.stateNode), a = sl !== null ? sl.get(e) : void 0, n = ze(
        l.default,
        a !== void 0 ? l.share : l.exit
      );
      n !== "none" && (eu(t, e, n, null, !1) ? a !== void 0 ? (n = t.stateNode, a.paired = n, n.paired = a, sl.delete(e), Vn(t, l.onShare)) : Vn(t, l.onExit) : te(t.child, !1)), sl !== null && ps(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        bs(t), t = t.sibling;
    else
      sl !== null && ps(t);
  }
  function Qv(t) {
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
        (t.subtreeFlags & 33554432) !== 0 && Qv(t);
      t = t.sibling;
    }
  }
  function Ss(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var l = t.stateNode;
            l.paired !== null && (l.paired = null, te(t.child, !1));
          }
          Ss(t);
        }
        t = t.sibling;
      }
  }
  function Nc(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, te(t.child, !1), Ss(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Nc(t), t = t.sibling;
    else Ss(t);
  }
  function Vv(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? te(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && Vv(t), t = t.sibling;
  }
  function _d(t, l, e, a, n, u, i) {
    for (var c = !1; l !== null; ) {
      if (l.tag === 5) {
        var f = l.stateNode;
        if (u !== null && el < u.length) {
          var o = u[el], d = qs(f);
          (o.view || d.view) && (c = !0);
          var y;
          if (y = (t.flags & 4) === 0)
            if (d.clip) y = !0;
            else {
              y = o.rect;
              var m = d.rect;
              y = y.y !== m.y || y.x !== m.x || y.height !== m.height || y.width !== m.width;
            }
          y && (t.flags |= 4), d.abs ? d = !o.abs : (o = o.rect, d = d.rect, d = o.height !== d.height || o.width !== d.width), d && (t.flags |= 32);
        } else t.flags |= 32;
        (t.flags & 4) !== 0 && _y(
          f,
          el === 0 ? e : e + "_" + el,
          n
        ), c && (t.flags & 4) !== 0 || (Kl === null && (Kl = []), Kl.push(
          f,
          el === 0 ? a : a + "_" + el,
          l.memoizedProps
        )), el++;
      } else (l.tag !== 22 || l.memoizedState === null) && (l.tag === 30 && i ? t.flags |= l.flags & 32 : _d(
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
  function Zv(t, l) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, a = t.stateNode, n = pe(e, a), u = ze(e.default, e.update);
        if (l) {
          a = a.clones;
          var i = a === null ? null : a.map(Zb);
        } else
          i = t.memoizedState, t.memoizedState = null;
        a = t;
        var c = t.child;
        el = 0, n = _d(
          a,
          c,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (l || Vn(t, e.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && Zv(t, l);
      t = t.sibling;
    }
  }
  var Ct = !1, F = !1, Xl = !1, Eo = !1, y0 = typeof WeakSet == "function" ? WeakSet : Set, Dt = null, Ql = !1, qu = !1, Wc = !1, Ts = !1;
  function gb(t, l, e) {
    if (t = t.containerInfo, Us = Fn, t = Mh(t), Ps(t)) {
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
            var c = 0, f = -1, o = -1, d = 0, y = 0, m = t, h = null;
            l: for (; ; ) {
              for (var b; m !== a || u !== 0 && m.nodeType !== 3 || (f = c + u), m !== i || n !== 0 && m.nodeType !== 3 || (o = c + n), m.nodeType === 3 && (c += m.nodeValue.length), (b = m.firstChild) !== null; )
                h = m, m = b;
              for (; ; ) {
                if (m === t) break l;
                if (h === a && ++d === u && (f = c), h === i && ++y === n && (o = c), (b = m.nextSibling) !== null) break;
                m = h, h = m.parentNode;
              }
              m = b;
            }
            a = f === -1 || o === -1 ? null : { start: f, end: o };
          } else a = null;
        }
      a = a || { start: 0, end: 0 };
    } else a = null;
    for (Rs = { focusedElem: t, selectionRange: a }, Fn = !1, e = (e & 335544064) === e, Dt = l, l = e ? 9270 : 1024; Dt !== null; ) {
      if (t = Dt, e && (a = t.deletions, a !== null))
        for (u = 0; u < a.length; u++)
          e && bs(a[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        e && h0(t), nc(e);
      else {
        if (t.tag === 22) {
          if (a = t.alternate, t.memoizedState !== null) {
            a !== null && a.memoizedState === null && e && bs(a), nc(e);
            continue;
          } else if (a !== null && a.memoizedState !== null) {
            e && h0(t), nc(e);
            continue;
          }
        }
        a = t.child, (t.subtreeFlags & l) !== 0 && a !== null ? (a.return = t, Dt = a) : (e && Qv(t), nc(e));
      }
    }
    sl = null;
  }
  function nc(t) {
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
              xs(a);
            else if (e === 1)
              switch (a.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  xs(a);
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
  function Kv(t, l, e) {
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
        a & 64 && kv(e), a & 512 && Zl(e, e.return);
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
            $h(t, l);
          } catch (i) {
            tt(e, e.return, i);
          }
        }
        break;
      case 27:
        l === null && a & 4 && jv(e);
      case 26:
      case 5:
        Vl(t, e), l === null && a & 4 && vs(e), a & 512 && Zl(e, e.return);
        break;
      case 12:
        Vl(t, e);
        break;
      case 31:
        Vl(t, e), a & 4 && Fv(t, e);
        break;
      case 13:
        Vl(t, e), a & 4 && Iv(t, e), a & 64 && (t = e.memoizedState, t !== null && (t = t.dehydrated, t !== null && (e = Cb.bind(
          null,
          e
        ), fS(t, e))));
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
  function Ns(t, l) {
    for (t = t.child; t !== null; )
      Jv(t, l), t = t.sibling;
  }
  function Jv(t, l) {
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
        Es(t, l);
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
          l ? B0(c, !0) : B0(t.stateNode, !1);
        } catch (f) {
          tt(t, t.return, f);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && Ns(t, l);
        break;
      default:
        Ns(t, l);
    }
  }
  function Es(t, l) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var e = t, a = l;
          switch (e.tag) {
            case 4:
              Jv(e, a);
              break t;
            case 22:
              e.memoizedState === null && Es(e, a);
              break t;
            default:
              Es(e, a);
          }
        }
        t = t.sibling;
      }
  }
  function $v(t) {
    var l = t.alternate;
    l !== null && (t.alternate = null, $v(l)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (l = t.stateNode, l !== null && cf(l)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var ht = null, tl = !1;
  function Dl(t, l, e) {
    for (e = e.child; e !== null; )
      Wv(t, l, e), e = e.sibling;
  }
  function Wv(t, l, e) {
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
        ca(e.type) && (ht = e.stateNode, tl = !1), Dl(
          t,
          l,
          e
        ), xy(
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
        ht !== null && (tl ? (t = ht, M0(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          e.stateNode
        ), In(t)) : M0(ht, e.stateNode));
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
        na(2, e, l), F || na(4, e, l), Dl(
          t,
          l,
          e
        );
        break;
      case 1:
        F || (Rt(e, l), a = e.stateNode, typeof a.componentWillUnmount == "function" && Lv(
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
  function Fv(t, l) {
    if (l.memoizedState === null && (t = l.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        In(t);
      } catch (e) {
        tt(l, l.return, e);
      }
    }
  }
  function Iv(t, l) {
    if (l.memoizedState === null && (t = l.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        In(t);
      } catch (e) {
        tt(l, l.return, e);
      }
  }
  function pb(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var l = t.stateNode;
        return l === null && (l = t.stateNode = new y0()), l;
      case 22:
        return t = t.stateNode, l = t._retryCache, l === null && (l = t._retryCache = new y0()), l;
      default:
        throw Error(S(435, t.tag));
    }
  }
  function uc(t, l) {
    var e = pb(t);
    l.forEach(function(a) {
      if (!e.has(a)) {
        e.add(a);
        var n = Db.bind(null, t, a);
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
              if (ca(f.type)) {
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
        Wv(i, c, u), ht = null, tl = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (l.subtreeFlags & 13886)
      for (l = l.child; l !== null; )
        Pv(l, t, e), l = l.sibling;
  }
  var Bl = null;
  function Pv(t, l, e) {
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
        Wt(l, t, e), Ft(t), n & 4 && (na(3, t, t.return), Si(3, t), na(5, t, t.return));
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
                  t.stateNode = Oy(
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
                        if (u = L0(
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
                        if (u = L0(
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
                Ct || Ls(u, t.type, t.stateNode);
            else
              t.stateNode = k0(
                u,
                e,
                t.memoizedProps
              );
          else
            n !== e ? (n === null ? (l = a.stateNode, l === null || F || l.parentNode.removeChild(l)) : n.count--, e === null ? Ct || Ls(u, t.type, t.stateNode) : k0(u, e, t.memoizedProps)) : e === null && t.stateNode !== null && To(
              t,
              t.memoizedProps,
              a.memoizedProps
            );
        break;
      case 27:
        Wt(l, t, e), Ft(t), n & 512 && (F || a === null || Rt(a, a.return)), a !== null && n & 4 && To(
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
        n & 4 && t.stateNode != null && (l = t.memoizedProps, To(
          t,
          l,
          a !== null ? a.memoizedProps : l
        )), n & 1024 && (Eo = !0);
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
        if (J = !1, Oc = null, u = Bl, Bl = fi(l.containerInfo), Wt(l, t, e), Bl = u, Ft(t), n & 4 && a !== null && a.memoizedState.isDehydrated)
          try {
            In(l.containerInfo);
          } catch (d) {
            tt(t, t.return, d);
          }
        Eo && (Eo = !1, ty(t)), J = !1;
        break;
      case 4:
        n = Xl, Xl = Ct, a = Nm(), u = Bl, Bl = fi(
          t.stateNode.containerInfo
        ), Wt(l, t, e), Ft(t), Bl = u, J && qu && (Wc = !0), J = a, Xl = n;
        break;
      case 12:
        Wt(l, t, e), Ft(t);
        break;
      case 31:
        Wt(l, t, e), Ft(t), n & 4 && (l = t.updateQueue, l !== null && (t.updateQueue = null, uc(t, l)));
        break;
      case 13:
        Wt(l, t, e), Ft(t), t.child.flags & 8192 && t.memoizedState !== null != (a !== null && a.memoizedState !== null) && (Sf = rl()), n & 4 && (l = t.updateQueue, l !== null && (t.updateQueue = null, uc(t, l)));
        break;
      case 22:
        u = t.memoizedState !== null, i = a !== null && a.memoizedState !== null;
        var c = Ct, f = F, o = Xl;
        Ct = c || u, Xl = o || u, F = f || i, Wt(l, t, e), F = f, Xl = o, Ct = c, Ft(t), n & 8192 && (l = t.stateNode, l._visibility = u ? l._visibility & -2 : l._visibility | 1, !u || a === null || i || Ct || F || (l = i || F, e = Ct, a = F, Ct = u || Ct, F = l, He(t, 2), Ct = e, F = a), !u && Xl || Ns(t, u)), n & 4 && (l = t.updateQueue, l !== null && (e = l.retryQueue, e !== null && (l.retryQueue = null, uc(t, e))));
        break;
      case 19:
        Wt(l, t, e), Ft(t), n & 4 && (l = t.updateQueue, l !== null && (t.updateQueue = null, uc(t, l)));
        break;
      case 30:
        n & 512 && (F || a === null || Rt(a, a.return)), n = Nm(), u = qu, i = (e & 335544064) === e, c = t.memoizedProps, qu = i && ze(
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
          if (Gv(a)) {
            e = a;
            break;
          }
          a = a.return;
        }
        a = null;
        for (var n = t.return; n !== null; ) {
          if (Od(n)) {
            var u = n.stateNode;
            a === null ? a = [u] : a.push(u);
          }
          if (wd(n)) break;
          n = n.return;
        }
        var i = a;
        if (e == null) throw Error(S(160));
        switch (e.tag) {
          case 27:
            var c = e.stateNode, f = No(t);
            Jc(
              t,
              f,
              c,
              i
            );
            break;
          case 5:
            var o = e.stateNode;
            e.flags & 32 && (jn(o, ""), e.flags &= -33);
            var d = No(t);
            Jc(
              t,
              d,
              o,
              i
            );
            break;
          case 3:
          case 4:
            var y = e.stateNode.containerInfo, m = No(t);
            ys(
              t,
              m,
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
  function ty(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var l = t;
        ty(l), l.tag === 5 && l.flags & 1024 && (l = l.stateNode, Fn = !0, l.reset(), Fn = !1), t = t.sibling;
      }
  }
  function hn(t, l) {
    if (l.subtreeFlags & 9270)
      for (l = l.child; l !== null; )
        ly(l, t), l = l.sibling;
    else Zv(l, !1);
  }
  function ly(t, l) {
    var e = t.alternate;
    if (e === null) gs(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (Ts = Ql = !1, v0(), hn(l, t), !Ql && !Wc) {
            if (t = Kl, t !== null)
              for (var a = 0; a < t.length; a += 3) {
                e = t[a];
                var n = t[a + 1];
                Ay(e, t[a + 2]), e = e.ownerDocument.documentElement, e !== null && e.animate(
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
            )), Ts = !0;
          }
          Kl = null;
          break;
        case 5:
          hn(l, t);
          break;
        case 4:
          a = Ql, Ql = !1, hn(l, t), Ql && (Wc = !0), Ql = a;
          break;
        case 22:
          t.memoizedState === null && (e.memoizedState !== null ? gs(t, !1) : hn(l, t));
          break;
        case 30:
          a = Ql, n = v0(), Ql = !1, hn(l, t), Ql && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          l = pe(u, i), i = pe(e.memoizedProps, i);
          var c = ze(u.default, u.update);
          c === "none" ? l = !1 : (u = e.memoizedState, e.memoizedState = null, e = t.child, el = 0, l = _d(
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
        Kv(t, l.alternate, l), l = l.sibling;
  }
  function He(t, l) {
    for (t = t.child; t !== null; ) {
      var e = t, a = l;
      switch (e.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          na(4, e, e.return), He(
            e,
            a
          );
          break;
        case 1:
          Rt(e, e.return);
          var n = e.stateNode;
          typeof n.componentWillUnmount == "function" && Lv(
            e,
            e.return,
            n
          ), He(
            e,
            a
          );
          break;
        case 27:
          (a & 2) !== 0 && xy(
            e.stateNode,
            e.type,
            e.memoizedProps
          );
        case 5:
          Rt(e, e.return), e.tag !== 5 && e.tag !== 27 || Zu(e), He(
            e,
            a
          );
          break;
        case 6:
          Zu(e);
          break;
        case 26:
          Rt(e, e.return), n = e.stateNode, e.memoizedState !== null || n === null || F || n.parentNode.removeChild(n), He(
            e,
            a
          );
          break;
        case 22:
          e.memoizedState === null && He(
            e,
            a
          );
          break;
        case 30:
          Rt(e, e.return), He(
            e,
            a
          );
          break;
        case 7:
          Rt(e, e.return);
        default:
          He(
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
                  Jh(o[n], f);
            } catch (d) {
              tt(a, a.return, d);
            }
          }
          c && i & 64 && kv(u), Zl(u, u.return);
          break;
        case 27:
          (e & 2) !== 0 && jv(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || m0(u), Ml(
            n,
            u,
            e
          ), c && a === null && i & 4 && vs(u), Zl(u, u.return);
          break;
        case 6:
          m0(u);
          break;
        case 26:
          f = u.stateNode, u.memoizedState !== null || f === null || Ct || Ls(
            fi(f.ownerDocument),
            u.type,
            f
          ), Ml(
            n,
            u,
            e
          ), c && a === null && i & 4 && vs(u), Zl(u, u.return);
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
          ), c && i & 4 && Fv(n, u);
          break;
        case 13:
          Ml(
            n,
            u,
            e
          ), c && i & 4 && Iv(n, u);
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
  function Ad(t, l) {
    var e = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (e = t.memoizedState.cachePool.pool), t = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (t = l.memoizedState.cachePool.pool), t !== e && (t != null && t.refCount++, e != null && pi(e));
  }
  function Cd(t, l) {
    t = null, l.alternate !== null && (t = l.alternate.memoizedState.cache), l = l.memoizedState.cache, l !== t && (l.refCount++, t != null && pi(t));
  }
  function Sl(t, l, e, a) {
    var n = (e & 335544064) === e;
    if (l.subtreeFlags & (n ? 10262 : 10256))
      for (l = l.child; l !== null; )
        ey(
          t,
          l,
          e,
          a
        ), l = l.sibling;
    else n && Vv(l);
  }
  function ey(t, l, e, a) {
    var n = (e & 335544064) === e;
    n && l.alternate === null && l.return !== null && l.return.alternate !== null && Nc(l);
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
        ), n && Ts && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, l.alternate !== null && (u = l.alternate.memoizedState.cache), l = l.memoizedState.cache, l !== u && (l.refCount++, u != null && pi(u)));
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
        i = l.stateNode, c = l.alternate, l.memoizedState !== null ? (n && c !== null && c.memoizedState === null && Nc(c), i._visibility & 2 ? Sl(
          t,
          l,
          e,
          a
        ) : Ku(
          t,
          l
        )) : (n && c !== null && c.memoizedState !== null && Nc(l), i._visibility & 2 ? Sl(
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
        ))), u & 2048 && Ad(c, l);
        break;
      case 24:
        Sl(
          t,
          l,
          e,
          a
        ), u & 2048 && Cd(l.alternate, l);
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
          )), n && o & 2048 && Ad(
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
          ), n && o & 2048 && Cd(i.alternate, i);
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
            Ku(e, a), n & 2048 && Ad(
              a.alternate,
              a
            );
            break;
          case 24:
            Ku(e, a), n & 2048 && Cd(a.alternate, a);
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
        ay(
          t,
          l,
          e
        ), t = t.sibling;
  }
  function ay(t, l, e) {
    switch (t.tag) {
      case 26:
        _a(
          t,
          l,
          e
        ), t.flags & Da && (t.memoizedState !== null ? NS(
          e,
          Bl,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (l & 335544128) === l && j0(e, t)));
        break;
      case 5:
        _a(
          t,
          l,
          e
        ), t.flags & Da && (t = t.stateNode, (l & 335544128) === l && j0(e, t));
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
  function ny(t) {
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
          Dt = a, iy(
            a,
            t
          );
        }
      ny(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        uy(t), t = t.sibling;
  }
  function uy(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        Cu(t), t.flags & 2048 && na(9, t, t.return);
        break;
      case 3:
        Cu(t);
        break;
      case 12:
        Cu(t);
        break;
      case 22:
        var l = t.stateNode;
        t.memoizedState !== null && l._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (l._visibility &= -3, Ec(t)) : Cu(t);
        break;
      default:
        Cu(t);
    }
  }
  function Ec(t) {
    var l = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (l !== null)
        for (var e = 0; e < l.length; e++) {
          var a = l[e];
          Dt = a, iy(
            a,
            t
          );
        }
      ny(t);
    }
    for (t = t.child; t !== null; ) {
      switch (l = t, l.tag) {
        case 0:
        case 11:
        case 15:
          na(8, l, l.return), Ec(l);
          break;
        case 22:
          e = l.stateNode, e._visibility & 2 && (e._visibility &= -3, Ec(l));
          break;
        default:
          Ec(l);
      }
      t = t.sibling;
    }
  }
  function iy(t, l) {
    for (; Dt !== null; ) {
      var e = Dt;
      switch (e.tag) {
        case 0:
        case 11:
        case 15:
          na(8, e, l);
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
          if ($v(a), a === e) {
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
  var bb = {
    getCacheForType: function(t) {
      var l = qt(Et), e = l.data.get(t);
      return e === void 0 && (e = t(), l.data.set(t, e)), e;
    },
    cacheSignal: function() {
      return qt(Et).controller.signal;
    }
  }, Sb = typeof WeakMap == "function" ? WeakMap : Map, $ = 0, et = null, Z = null, K = 0, I = 0, cl = null, je = !1, au = !1, Dd = !1, Ne = 0, pt = 0, ua = 0, xa = 0, Fc = 0, dl = 0, Qn = 0, Ju = null, ll = null, zs = !1, Sf = 0, cy = 0, Ic = 1 / 0, Pc = null, Fe = null, vt = 0, Rl = null, Va = null, Pl = 0, ws = 0, Os = null, fy = null, xn = null, Yn = null, kn = null, $u = 0, zc = null;
  function vl() {
    return ($ & 2) !== 0 && K !== 0 ? K & -K : H.T !== null ? Bd() : rh();
  }
  function oy() {
    if (dl === 0)
      if ((K & 536870912) === 0 || j) {
        var t = Zi;
        Zi <<= 1, (Zi & 3932160) === 0 && (Zi = 262144), dl = t;
      } else dl = 536870912;
    return t = Lt.current, t !== null && (t.flags |= 32), dl;
  }
  function Vn(t, l) {
    if (l != null) {
      var e = t.stateNode, a = e.ref;
      a === null && (a = e.ref = Dy(
        pe(t.memoizedProps, e)
      )), Yn === null && (Yn = []), Yn.push(l.bind(null, a));
    }
  }
  function nl(t, l, e) {
    (t === et && (I === 2 || I === 9) || t.cancelPendingCommit !== null) && (Zn(t, 0), Xe(
      t,
      K,
      dl,
      !1
    )), vi(t, e), (($ & 2) === 0 || t !== et) && (t === et && (($ & 2) === 0 && (xa |= e), pt === 4 && Xe(
      t,
      K,
      dl,
      !1
    )), ee(t));
  }
  function sy(t, l, e) {
    if (($ & 6) !== 0) throw Error(S(327));
    var a = !e && (l & 127) === 0 && (l & t.expiredLanes) === 0 || hi(t, l), n = a ? Eb(t, l) : zo(t, l, !0), u = a;
    do {
      if (n === 0) {
        au && !a && Xe(t, l, 0, !1);
        break;
      } else {
        if (e = t.current.alternate, u && !Tb(e)) {
          n = zo(t, l, !1), u = !1;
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
              if (f && (Zn(c, i).flags |= 256), i = zo(
                c,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (Dd && !f) {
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
          Zn(t, 0), Xe(t, l, 0, !0);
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
              Xe(
                a,
                l,
                dl,
                !je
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
          if ((l & 62914560) === l && (n = Sf + 300 - rl(), 10 < n)) {
            if (Xe(
              a,
              l,
              dl,
              !je
            ), uf(a, 0, !0) !== 0) break t;
            Pl = l, a.timeoutHandle = Rd(
              g0.bind(
                null,
                a,
                e,
                ll,
                Pc,
                zs,
                l,
                dl,
                xa,
                Qn,
                je,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          g0(
            a,
            e,
            ll,
            Pc,
            zs,
            l,
            dl,
            xa,
            Qn,
            je,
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
  function g0(t, l, e, a, n, u, i, c, f, o, d, y, m, h) {
    t.timeoutHandle = -1;
    var b = l.subtreeFlags, w = (u & 335544064) === u;
    if (y = null, (w || b & 8192 || (b & 16785408) === 16785408) && (y = {
      stylesheets: null,
      count: 0,
      imgCount: 0,
      imgBytes: 0,
      suspenseyImages: [],
      waitingForImages: !0,
      waitingForViewTransition: !1,
      unsuspend: $l
    }, sl = null, ay(
      l,
      u,
      y
    ), w && (b = y, w = t.containerInfo, w = (w.nodeType === 9 ? w : w.ownerDocument).__reactViewTransition, w != null && (b.count++, b.waitingForViewTransition = !0, b = oi.bind(b), w.finished.then(b, b))), b = (u & 62914560) === u ? Sf - rl() : (u & 4194048) === u ? cy - rl() : 0, b = ES(
      y,
      b
    ), b !== null)) {
      Pl = u, t.cancelPendingCommit = b(
        b0.bind(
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
          m,
          h
        )
      ), Xe(t, u, i, !o);
      return;
    }
    b0(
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
  function Tb(t) {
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
  function Xe(t, l, e, a) {
    l = ch(t, l), l &= ~Fc, l &= ~xa, t.suspendedLanes |= l, t.pingedLanes &= ~l, a && (t.warmLanes |= l), a = t.expirationTimes;
    for (var n = l; 0 < n; ) {
      var u = 31 - hl(n), i = 1 << u;
      a[u] = -1, n &= ~i;
    }
    e !== 0 && oh(t, e, l);
  }
  function Tf() {
    return ($ & 6) === 0 ? (Ti(0, !1), !1) : !0;
  }
  function Md() {
    if (Z !== null) {
      if (I === 0)
        var t = Z.return;
      else
        t = Z, he = Wa = null, hd(t), Rn = null, ei = 0, t = Z;
      for (; t !== null; )
        Yv(t.alternate, t), t = t.return;
      Z = null;
    }
  }
  function Zn(t, l) {
    var e = t.timeoutHandle;
    return e !== -1 && (t.timeoutHandle = -1, Xb(e)), e = t.cancelPendingCommit, e !== null && (t.cancelPendingCommit = null, e()), Pl = 0, Md(), et = t, Z = e = ve(t.current, null), K = l, I = 0, cl = null, je = !1, au = hi(t, l), Dd = !1, Qn = dl = Fc = xa = ua = pt = 0, ll = Ju = null, zs = !1, Ne = ch(t, l), df(), e;
  }
  function dy(t, l) {
    k = null, H.H = Vc, l === lu || l === hf ? (l = Qm(), I = 3) : l === id ? (l = Qm(), I = 4) : I = l === Nd ? 8 : l !== null && typeof l == "object" && typeof l.then == "function" ? 6 : 1, cl = l, Z === null && (pt = 1, Zc(
      t,
      wl(l, t.current)
    ));
  }
  function ry() {
    var t = Lt.current;
    return t === null ? !0 : (K & 4194048) === K ? Qt === null : (K & 62914560) === K || (K & 536870912) !== 0 ? t === Qt : !1;
  }
  function my() {
    var t = H.H;
    return H.H = Vc, t === null ? Vc : t;
  }
  function hy() {
    var t = H.A;
    return H.A = bb, t;
  }
  function tf() {
    pt = 4, je || (K & 4194048) !== K && Lt.current !== null || (au = !0), (ua & 134217727) === 0 && (xa & 134217727) === 0 || et === null || Xe(
      et,
      K,
      dl,
      !1
    );
  }
  function zo(t, l, e) {
    var a = $;
    $ |= 2;
    var n = my(), u = hy();
    (et !== t || K !== l) && (Pc = null, Zn(t, l)), l = !1;
    var i = pt;
    t: do
      try {
        if (I !== 0 && Z !== null) {
          var c = Z, f = cl;
          switch (I) {
            case 8:
              Md(), i = 6;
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
        Nb(), i = pt;
        break;
      } catch (d) {
        dy(t, d);
      }
    while (!0);
    return l && t.shellSuspendCounter++, he = Wa = null, $ = a, H.H = n, H.A = u, Z === null && (et = null, K = 0, df()), i;
  }
  function Nb() {
    for (; Z !== null; ) vy(Z);
  }
  function Eb(t, l) {
    var e = $;
    $ |= 2;
    var a = my(), n = hy();
    et !== t || K !== l ? (Pc = null, Ic = rl() + 500, Zn(t, l)) : au = hi(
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
              if (Xm(u)) {
                I = 0, cl = null, p0(l);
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
              Xm(u) ? (I = 0, cl = null, p0(l)) : (I = 0, cl = null, Cn(t, l, u, 7));
              break;
            case 5:
              var i = null;
              switch (Z.tag) {
                case 26:
                  i = Z.memoizedState;
                case 5:
                case 27:
                  var c = Z;
                  if (i ? Ly(i) : c.stateNode.complete) {
                    I = 0, cl = null;
                    var f = c.sibling;
                    if (f !== null) Z = f;
                    else {
                      var o = c.return;
                      o !== null ? (Z = o, Nf(o)) : Z = null;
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
              Md(), pt = 6;
              break t;
            default:
              throw Error(S(462));
          }
        }
        zb();
        break;
      } catch (d) {
        dy(t, d);
      }
    while (!0);
    return he = Wa = null, H.H = a, H.A = n, $ = e, Z !== null ? 0 : (et = null, K = 0, df(), pt);
  }
  function zb() {
    for (; Z !== null && !G1(); )
      vy(Z);
  }
  function vy(t) {
    var l = xv(t.alternate, t, Ne);
    t.memoizedProps = t.pendingProps, l === null ? Nf(t) : Z = l;
  }
  function p0(t) {
    var l = t, e = l.alternate;
    switch (l.tag) {
      case 15:
      case 0:
        l = i0(
          e,
          l,
          l.pendingProps,
          l.type,
          void 0,
          K
        );
        break;
      case 11:
        l = i0(
          e,
          l,
          l.pendingProps,
          l.type.render,
          l.ref,
          K
        );
        break;
      case 5:
        hd(l);
        var a = l;
        a === Bt && (j ? (Yc(a), a.tag === 5 && a.stateNode != null && (ft = a.stateNode)) : (Yc(a), j = !0));
      default:
        Yv(e, l), l = Z = kh(l, Ne), l = xv(e, l, Ne);
    }
    t.memoizedProps = t.pendingProps, l === null ? Nf(t) : Z = l;
  }
  function Cn(t, l, e, a) {
    he = Wa = null, hd(l), Rn = null, ei = 0;
    var n = l.return;
    try {
      if (db(
        t,
        n,
        l,
        e,
        K
      )) {
        pt = 1, Zc(
          t,
          wl(e, t.current)
        ), Z = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw Z = n, u;
      pt = 1, Zc(
        t,
        wl(e, t.current)
      ), Z = null;
      return;
    }
    l.flags & 32768 ? (j || a === 1 ? t = !0 : au || (K & 536870912) !== 0 ? t = !1 : (je = t = !0, (a === 2 || a === 9 || a === 3 || a === 6) && (a = Lt.current, a !== null && a.tag === 13 && (a.flags |= 16384))), yy(l, t)) : Nf(l);
  }
  function Nf(t) {
    var l = t;
    do {
      if ((l.flags & 32768) !== 0) {
        yy(
          l,
          je
        );
        return;
      }
      t = l.return;
      var e = vb(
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
  function yy(t, l) {
    do {
      var e = yb(t.alternate, t);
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
  function b0(t, l, e, a, n, u, i, c, f, o, d, y) {
    t.cancelPendingCommit = null;
    do
      Ef();
    while (vt !== 0);
    if (($ & 6) !== 0) throw Error(S(327));
    if (l !== null) {
      if (l === t.current) throw Error(S(177));
      t === et && (Z = et = null, K = 0), Va = l, Rl = t, Pl = e, Os = n, fy = a, wb(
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
  function wb(t, l, e, a, n, u, i) {
    var c = l.lanes | l.childLanes;
    if (ws = c, c |= td, F1(
      t,
      e,
      c,
      a,
      n,
      u
    ), Yn = null, (e & 335544064) === e ? (kn = Pp(t), a = 10262) : (kn = null, a = 10256), (l.subtreeFlags & a) !== 0 || (l.flags & a) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, Mb(Uc, function() {
      return Ds(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), $c = !1, a = (l.flags & 13878) !== 0, (l.subtreeFlags & 13878) !== 0 || a) {
      a = H.T, H.T = null, n = W.p, W.p = 2, u = $, $ |= 4;
      try {
        gb(t, l, e);
      } finally {
        $ = u, W.p = n, H.T = a;
      }
    }
    vt = 1, $c ? xn = $b(
      i,
      t.containerInfo,
      kn,
      _s,
      As,
      _b,
      Cs,
      Ds,
      Ob,
      null,
      null
    ) : (_s(), As(), Cs());
  }
  function Ob(t) {
    if (vt !== 0) {
      var l = Rl.onRecoverableError;
      l(t, { componentStack: null });
    }
  }
  function _b() {
    vt === 3 && (vt = 0, ly(Va, Rl), vt = 4);
  }
  function _s() {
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
          qu = Wc = !1, Pv(l, t, e), e = Rs;
          var i = Mh(t.containerInfo), c = e.focusedElem, f = e.selectionRange;
          if (i !== c && c && c.ownerDocument && Dh(
            c.ownerDocument.documentElement,
            c
          )) {
            if (f !== null && Ps(c)) {
              var o = f.start, d = f.end;
              if (d === void 0 && (d = o), "selectionStart" in c)
                c.selectionStart = o, c.selectionEnd = Math.min(
                  d,
                  c.value.length
                );
              else {
                var y = c.ownerDocument || document, m = y && y.defaultView || window;
                if (m.getSelection) {
                  var h = m.getSelection(), b = c.textContent.length, w = Math.min(f.start, b), D = f.end === void 0 ? w : Math.min(f.end, b);
                  !h.extend && w > D && (i = D, D = w, w = i);
                  var r = Hm(
                    c,
                    w
                  ), s = Hm(
                    c,
                    D
                  );
                  if (r && s && (h.rangeCount !== 1 || h.anchorNode !== r.node || h.anchorOffset !== r.offset || h.focusNode !== s.node || h.focusOffset !== s.offset)) {
                    var v = y.createRange();
                    v.setStart(r.node, r.offset), h.removeAllRanges(), w > D ? (h.addRange(v), h.extend(s.node, s.offset)) : (v.setEnd(s.node, s.offset), h.addRange(v));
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
          Fn = !!Us, Rs = Us = null;
        } finally {
          $ = u, W.p = n, H.T = a;
        }
      }
      t.current = l, vt = 2;
    }
  }
  function As() {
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
          Kv(t, l.alternate, l);
        } finally {
          $ = n, W.p = a, H.T = e;
        }
      }
      vt = 3;
    }
  }
  function Cs() {
    if (vt === 4 || vt === 3) {
      vt = 0;
      var t = xn;
      xn = null, j1();
      var l = Rl, e = Va, a = Pl, n = fy, u = (a & 335544064) === a ? 10262 : 10256;
      if ((e.subtreeFlags & u) !== 0 || (e.flags & u) !== 0 ? vt = 5 : (vt = 0, Va = Rl = null, gy(l, l.pendingLanes)), u = l.pendingLanes, u === 0 && (Fe = null), Ks(a), e = e.stateNode, ml && typeof ml.onCommitFiberRoot == "function")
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
      (Pl & 3) !== 0 && Ef(), ee(l), u = l.pendingLanes, (a & 261930) !== 0 && (u & 42) !== 0 ? l === zc ? $u++ : ($u = 0, zc = l) : ($u = 0, zc = null), Ti(0, !1);
    }
  }
  function gy(t, l) {
    (t.pooledCacheLanes &= l) === 0 && (l = t.pooledCache, l != null && (t.pooledCache = null, pi(l)));
  }
  function Ef() {
    return xn !== null && (xn.skipTransition(), xn = null), _s(), As(), Cs(), Ds();
  }
  function Ds() {
    if (vt !== 5) return !1;
    var t = Rl, l = ws;
    ws = 0;
    var e = Ks(Pl), a = H.T, n = W.p;
    try {
      W.p = 32 > e ? 32 : e, H.T = null, e = Os, Os = null;
      var u = Rl, i = Pl;
      if (vt = 0, Va = Rl = null, Pl = 0, ($ & 6) !== 0) throw Error(S(331));
      var c = $;
      if ($ |= 4, uy(u.current), ey(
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
      W.p = n, H.T = a, gy(t, l);
    }
  }
  function S0(t, l, e) {
    l = wl(e, l), l = os(t.stateNode, l, 2), t = Je(t, l, 2), t !== null && (vi(t, 2), ee(t));
  }
  function tt(t, l, e) {
    if (t.tag === 3)
      S0(t, t, e);
    else
      for (; l !== null; ) {
        if (l.tag === 3) {
          S0(
            l,
            t,
            e
          );
          break;
        } else if (l.tag === 1) {
          var a = l.stateNode;
          if (typeof l.type.getDerivedStateFromError == "function" || typeof a.componentDidCatch == "function" && (Fe === null || !Fe.has(a))) {
            t = wl(e, t), e = Bv(2), a = Je(l, e, 2), a !== null && (Uv(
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
  function wo(t, l, e) {
    var a = t.pingCache;
    if (a === null) {
      a = t.pingCache = new Sb();
      var n = /* @__PURE__ */ new Set();
      a.set(l, n);
    } else
      n = a.get(l), n === void 0 && (n = /* @__PURE__ */ new Set(), a.set(l, n));
    n.has(e) || (Dd = !0, n.add(e), t = Ab.bind(null, t, l, e), l.then(t, t));
  }
  function Ab(t, l, e) {
    var a = t.pingCache;
    a !== null && a.delete(l), t.pingedLanes |= t.suspendedLanes & e, t.warmLanes &= ~e, et === t && (K & e) === e && ((pt === 4 || pt === 3 && (K & 62914560) === K && 300 > rl() - Sf) && ($ & 2) === 0 ? Zn(t, 0) : Fc |= e, Qn === K && (Qn = 0)), ee(t);
  }
  function py(t, l) {
    l === 0 && (l = fh()), t = $a(t, l), t !== null && (vi(t, l), ee(t));
  }
  function Cb(t) {
    var l = t.memoizedState, e = 0;
    l !== null && (e = l.retryLane), py(t, e);
  }
  function Db(t, l) {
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
    a !== null && a.delete(l), py(t, e);
  }
  function Mb(t, l) {
    return Vs(t, l);
  }
  var Kn = null, gn = null, Ms = !1, lf = !1, Oo = !1, Qe = 0;
  function ee(t) {
    t !== gn && t.next === null && (gn === null ? Kn = gn = t : gn = gn.next = t), lf = !0, Ms || (Ms = !0, Ub());
  }
  function Ti(t, l) {
    if (!Oo && lf) {
      Oo = !0;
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
              u !== 0 && (e = !0, T0(a, u));
            } else
              u = K, u = uf(
                a,
                a === et ? u : 0,
                a.cancelPendingCommit !== null || a.timeoutHandle !== -1
              ), (u & 3) === 0 || hi(a, u) || (e = !0, T0(a, u));
          a = a.next;
        }
      while (e);
      Oo = !1;
    }
  }
  function Bb() {
    by();
  }
  function by() {
    lf = Ms = !1;
    var t = 0;
    Qe !== 0 && jb() && (t = Qe);
    for (var l = rl(), e = null, a = Kn; a !== null; ) {
      var n = a.next, u = Sy(a, l);
      u === 0 ? (a.next = null, e === null ? Kn = n : e.next = n, n === null && (gn = e)) : (e = a, (t !== 0 || (u & 3) !== 0) && (lf = !0)), a = n;
    }
    vt !== 0 && vt !== 5 || Ti(t, !1), Qe !== 0 && (Qe = 0);
  }
  function Sy(t, l) {
    for (var e = t.suspendedLanes, a = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - hl(u), c = 1 << i, f = n[i];
      f === -1 ? ((c & e) === 0 || (c & a) !== 0) && (n[i] = W1(c, l)) : f <= l && (t.expiredLanes |= c), u &= ~c;
    }
    if (l = et, e = K, e = uf(
      t,
      t === l ? e : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a = t.callbackNode, e === 0 || t === l && (I === 2 || I === 9) || t.cancelPendingCommit !== null)
      return a !== null && a !== null && ao(a), t.callbackNode = null, t.callbackPriority = 0;
    if ((e & 3) === 0 || hi(t, e)) {
      if (l = e & -e, l === t.callbackPriority) return l;
      switch (a !== null && ao(a), Ks(e)) {
        case 2:
        case 8:
          e = uh;
          break;
        case 32:
          e = Uc;
          break;
        case 268435456:
          e = ih;
          break;
        default:
          e = Uc;
      }
      return a = Ty.bind(null, t), e = Vs(e, a), t.callbackPriority = l, t.callbackNode = e, l;
    }
    return a !== null && a !== null && ao(a), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function Ty(t, l) {
    if (vt !== 0 && vt !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var e = t.callbackNode;
    if (Ef() && t.callbackNode !== e)
      return null;
    var a = K;
    return a = uf(
      t,
      t === et ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), a === 0 ? null : (sy(t, a, l), Sy(t, rl()), t.callbackNode != null && t.callbackNode === e ? Ty.bind(null, t) : null);
  }
  function T0(t, l) {
    if (Ef()) return null;
    sy(t, l, !0);
  }
  function Ub() {
    Qb(function() {
      ($ & 6) !== 0 ? Vs(
        nh,
        Bb
      ) : by();
    });
  }
  function Bd() {
    if (Qe === 0) {
      var t = Ga;
      t === 0 && (t = Vi, Vi <<= 1, (Vi & 261888) === 0 && (Vi = 256)), Qe = t;
    }
    return Qe;
  }
  function N0(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : rc(t);
  }
  function Rb(t, l, e, a, n) {
    if (l === "submit" && e && e.stateNode === n) {
      var u = N0(
        (n[il] || null).action
      ), i = a.submitter;
      i && (l = (l = i[il] || null) ? N0(l.formAction) : i.getAttribute("formAction"), l !== null && (u = l, i = null));
      var c = new ff(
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
                if (Qe !== 0) {
                  var f = new FormData(n, i);
                  cs(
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
                typeof u == "function" && (c.preventDefault(), f = new FormData(n, i), cs(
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
  for (ic = 0; ic < Wo.length; ic++)
    cc = Wo[ic], E0 = cc.toLowerCase(), z0 = cc[0].toUpperCase() + cc.slice(1), Hl(
      E0,
      "on" + z0
    );
  var cc, E0, z0, ic;
  Hl(Uh, "onAnimationEnd");
  Hl(Rh, "onAnimationIteration");
  Hl(Hh, "onAnimationStart");
  Hl("dblclick", "onDoubleClick");
  Hl("focusin", "onFocus");
  Hl("focusout", "onBlur");
  Hl(Vp, "onTransitionRun");
  Hl(Zp, "onTransitionStart");
  Hl(Kp, "onTransitionCancel");
  Hl(qh, "onTransitionEnd");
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
  ), Hb = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(ui)
  );
  function Ny(t, l) {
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
              Hc(d);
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
              Hc(d);
            }
            n.currentTarget = null, u = f;
          }
      }
    }
  }
  function V(t, l) {
    var e = l[pm];
    e === void 0 && (e = l[pm] = /* @__PURE__ */ new Set());
    var a = t + "__bubble";
    e.has(a) || (Ey(l, t, 2, !1), e.add(a));
  }
  function _o(t, l, e) {
    var a = 0;
    l && (a |= 4), Ey(
      e,
      t,
      a,
      l
    );
  }
  var fc = "_reactListening" + Math.random().toString(36).slice(2);
  function Ud(t) {
    if (!t[fc]) {
      t[fc] = !0, hh.forEach(function(e) {
        e !== "selectionchange" && (Hb.has(e) || _o(e, !1, t), _o(e, !0, t));
      });
      var l = t.nodeType === 9 ? t : t.ownerDocument;
      l === null || l[fc] || (l[fc] = !0, _o("selectionchange", !1, l));
    }
  }
  function Ey(t, l, e, a) {
    switch (Ky(l)) {
      case 2:
        var n = _S;
        break;
      case 8:
        n = AS;
        break;
      default:
        n = Ld;
    }
    e = n.bind(
      null,
      l,
      e,
      t
    ), n = void 0, !Zo || l !== "touchstart" && l !== "touchmove" && l !== "wheel" || (n = !0), a ? n !== void 0 ? t.addEventListener(l, e, {
      capture: !0,
      passive: n
    }) : t.addEventListener(l, e, !0) : n !== void 0 ? t.addEventListener(l, e, {
      passive: n
    }) : t.addEventListener(l, e, !1);
  }
  function Ao(t, l, e, a, n) {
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
    Nh(function() {
      var o = u, d = $s(e), y = [];
      t: {
        var m = xh.get(t);
        if (m !== void 0) {
          var h = ff, b = t;
          switch (t) {
            case "keypress":
              if (hc(e) === 0) break t;
            case "keydown":
            case "keyup":
              h = Tp;
              break;
            case "focusin":
              b = "focus", h = oo;
              break;
            case "focusout":
              b = "blur", h = oo;
              break;
            case "beforeblur":
            case "afterblur":
              h = oo;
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
              h = Om;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              h = op;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              h = Op;
              break;
            case Uh:
            case Rh:
            case Hh:
              h = rp;
              break;
            case qh:
              h = Ap;
              break;
            case "scroll":
            case "scrollend":
              h = cp;
              break;
            case "wheel":
              h = Dp;
              break;
            case "copy":
            case "cut":
            case "paste":
              h = hp;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              h = Am;
              break;
            case "submit":
              h = zp;
              break;
            case "toggle":
            case "beforetoggle":
              h = Bp;
          }
          var w = (l & 4) !== 0, D = !w && (t === "scroll" || t === "scrollend"), r = w ? m !== null ? m + "Capture" : null : m;
          w = [];
          for (var s = o, v; s !== null; ) {
            var g = s;
            if (v = g.stateNode, g = g.tag, g !== 5 && g !== 26 && g !== 27 || v === null || r === null || (g = Fu(s, r), g != null && w.push(
              ii(s, g, v)
            )), D) break;
            s = s.return;
          }
          0 < w.length && (m = new h(
            m,
            b,
            null,
            e,
            d
          ), y.push({ event: m, listeners: w }));
        }
      }
      if ((l & 7) === 0) {
        t: {
          if (h = t === "mouseover" || t === "pointerover", m = t === "mouseout" || t === "pointerout", h && e !== Vo && (b = e.relatedTarget || e.fromElement) && (Ma(b) || b[Pn]))
            break t;
          (m || h) && (b = d.window === d ? d : (h = d.ownerDocument) ? h.defaultView || h.parentWindow : window, m ? (h = e.relatedTarget || e.toElement, m = o, h = h ? Ma(h) : null, h !== null && (D = ri(h), w = h.tag, h !== D || w !== 5 && w !== 27 && w !== 6) && (h = null)) : (m = null, h = o), m !== h && (w = Om, g = "onMouseLeave", r = "onMouseEnter", s = "mouse", (t === "pointerout" || t === "pointerover") && (w = Am, g = "onPointerLeave", r = "onPointerEnter", s = "pointer"), D = m == null ? b : Ru(m), v = h == null ? b : Ru(h), b = new w(
            g,
            s + "leave",
            m,
            e,
            d
          ), b.target = D, b.relatedTarget = v, g = null, Ma(d) === o && (w = new w(
            r,
            s + "enter",
            h,
            e,
            d
          ), w.target = v, w.relatedTarget = D, g = w), D = g, w = m && h ? Uo(
            m,
            h,
            qb
          ) : null, m !== null && w0(
            y,
            b,
            m,
            w,
            !1
          ), h !== null && D !== null && w0(
            y,
            D,
            h,
            w,
            !0
          )));
        }
        t: {
          if (m = o ? Ru(o) : window, h = m.nodeName && m.nodeName.toLowerCase(), h === "select" || h === "input" && m.type === "file")
            var z = Bm;
          else if (Mm(m))
            if (Ah)
              z = jp;
            else {
              z = Lp;
              var U = kp;
            }
          else
            h = m.nodeName, !h || h.toLowerCase() !== "input" || m.type !== "checkbox" && m.type !== "radio" ? o && Js(o.elementType) && (z = Bm) : z = Gp;
          if (z && (z = z(t, o))) {
            _h(
              y,
              z,
              e,
              d
            );
            break t;
          }
          U && U(t, m, o);
        }
        switch (U = o ? Ru(o) : window, t) {
          case "focusin":
            (Mm(U) || U.contentEditable === "true") && (En = U, Jo = o, ku = null);
            break;
          case "focusout":
            ku = Jo = En = null;
            break;
          case "mousedown":
            $o = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            $o = !1, qm(y, e, d);
            break;
          case "selectionchange":
            if (Qp) break;
          case "keydown":
          case "keyup":
            qm(y, e, d);
        }
        var _;
        if (Is)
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
          Nn ? wh(t, e) && (N = "onCompositionEnd") : t === "keydown" && e.keyCode === 229 && (N = "onCompositionStart");
        N && (zh && e.locale !== "ko" && (Nn || N !== "onCompositionStart" ? N === "onCompositionEnd" && Nn && (_ = Eh()) : (Le = d, Ws = "value" in Le ? Le.value : Le.textContent, Nn = !0)), U = ef(o, N), 0 < U.length && (N = new _m(
          N,
          t,
          null,
          e,
          d
        ), y.push({ event: N, listeners: U }), _ ? N.data = _ : (_ = Oh(e), _ !== null && (N.data = _)))), (_ = Rp ? Hp(t, e) : qp(t, e)) && (N = ef(o, "onBeforeInput"), 0 < N.length && (U = new _m(
          "onBeforeInput",
          "beforeinput",
          null,
          e,
          d
        ), y.push({
          event: U,
          listeners: N
        }), U.data = _)), Rb(
          y,
          t,
          o,
          e,
          d
        );
      }
      Ny(y, l);
    });
  }
  function ii(t, l, e) {
    return {
      instance: t,
      listener: l,
      currentTarget: e
    };
  }
  function ef(t, l) {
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
  function qb(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function w0(t, l, e, a, n) {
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
  var xb = /\r\n?/g, Yb = /\u0000|\uFFFD/g;
  function O0(t) {
    return (typeof t == "string" ? t : "" + t).replace(xb, `
`).replace(Yb, "");
  }
  function zy(t, l) {
    return l = O0(l), O0(t) === l;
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
        Ji(t, "class", a);
        break;
      case "tabIndex":
        Ji(t, "tabindex", a);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        Ji(t, e, a);
        break;
      case "style":
        Th(t, a, u);
        return;
      case "data":
        if (l !== "object") {
          Ji(t, "data", a);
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
        a = rc(a), t.setAttribute(e, a);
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
        a = rc(a), t.setAttribute(e, a);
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
        e = rc(a), t.setAttributeNS(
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
        V("beforetoggle", t), V("toggle", t), dc(t, "popover", a);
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
        dc(t, "is", a);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < e.length) || e[0] !== "o" && e[0] !== "O" || e[1] !== "n" && e[1] !== "N")
          e = up.get(e) || e, dc(t, e, a);
        else return;
    }
    J = !0;
  }
  function Bs(t, l, e, a, n, u) {
    switch (e) {
      case "style":
        Th(t, a, u);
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
        if (!vh.hasOwnProperty(e))
          t: {
            if (e[0] === "o" && e[1] === "n" && (n = e.endsWith("Capture"), u = e.slice(2, n ? e.length - 7 : void 0), l = t[il] || null, l = l != null ? l[e] : null, typeof l == "function" && t.removeEventListener(u, l, n), typeof a == "function")) {
              typeof l != "function" && l !== null && (e in t ? t[e] = null : t.hasAttribute(e) && t.removeAttribute(e)), t.addEventListener(u, a, n);
              break t;
            }
            J = !0, e in t ? t[e] = a : a === !0 ? t.setAttribute(e, "") : dc(t, e, a);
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
        ph(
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
        Sh(t, a, n, u);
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
        if (Js(l)) {
          for (d in e)
            e.hasOwnProperty(d) && (a = e[d], a !== void 0 && Bs(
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
  var kb = {};
  function Lb(t, l, e, a) {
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
        for (var m in a) {
          var h = a[m];
          if (y = e[m], a.hasOwnProperty(m) && (h != null || y != null))
            switch (m) {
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
                  m,
                  h,
                  a,
                  y
                );
            }
        }
        Qo(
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
        h = i = c = m = null;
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
                u !== f && (J = !0), m = u;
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
        l = c, e = i, a = h, m != null ? Mn(t, !!e, m, !1) : !!a != !!e && (l != null ? Mn(t, !!e, l, !0) : Mn(t, !!e, e ? [] : "", !1));
        return;
      case "textarea":
        h = m = null;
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
                n !== u && (J = !0), m = n;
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
        bh(t, m, h);
        return;
      case "option":
        for (var b in e)
          m = e[b], e.hasOwnProperty(b) && m != null && !a.hasOwnProperty(b) && (b === "selected" ? t.selected = !1 : P(
            t,
            l,
            b,
            null,
            a,
            m
          ));
        for (f in a)
          m = a[f], h = e[f], a.hasOwnProperty(f) && m !== h && (m != null || h != null) && (f === "selected" ? (m !== h && (J = !0), t.selected = m && typeof m != "function" && typeof m != "symbol") : P(
            t,
            l,
            f,
            m,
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
          m = e[w], e.hasOwnProperty(w) && m != null && !a.hasOwnProperty(w) && P(t, l, w, null, a, m);
        for (o in a)
          if (m = a[o], h = e[o], a.hasOwnProperty(o) && m !== h && (m != null || h != null))
            switch (o) {
              case "children":
              case "dangerouslySetInnerHTML":
                if (m != null)
                  throw Error(S(137, l));
                break;
              default:
                P(
                  t,
                  l,
                  o,
                  m,
                  a,
                  h
                );
            }
        return;
      default:
        if (Js(l)) {
          for (var D in e)
            m = e[D], e.hasOwnProperty(D) && m !== void 0 && !a.hasOwnProperty(D) && Bs(
              t,
              l,
              D,
              void 0,
              a,
              m
            );
          for (d in a)
            m = a[d], h = e[d], !a.hasOwnProperty(d) || m === h || m === void 0 && h === void 0 || Bs(
              t,
              l,
              d,
              m,
              a,
              h
            );
          return;
        }
    }
    for (var r in e)
      m = e[r], e.hasOwnProperty(r) && m != null && !a.hasOwnProperty(r) && P(t, l, r, null, a, m);
    for (y in a)
      m = a[y], h = e[y], !a.hasOwnProperty(y) || m === h || m == null && h == null || P(t, l, y, m, a, h);
  }
  function _0(t) {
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
  function Gb() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, l = 0, e = performance.getEntriesByType("resource"), a = 0; a < e.length; a++) {
        var n = e[a], u = n.transferSize, i = n.initiatorType, c = n.duration;
        if (u && c && _0(i)) {
          for (i = 0, c = n.responseEnd, a += 1; a < e.length; a++) {
            var f = e[a], o = f.startTime;
            if (o > c) break;
            var d = f.transferSize, y = f.initiatorType;
            d && _0(y) && (f = f.responseEnd, i += d * (f < c ? 1 : (c - o) / (f - o)));
          }
          if (--a, l += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return l / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var Us = null, Rs = null;
  function ci(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function A0(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function wy(t, l) {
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
  function Oy(t, l, e, a) {
    return e = ci(
      e
    ).createElement(t), e[Ht] = a, e[il] = l, kt(e, t, l), Mt(e), e;
  }
  function Hs(t, l) {
    return t === "textarea" || t === "noscript" || typeof l.children == "string" || typeof l.children == "number" || typeof l.children == "bigint" || typeof l.dangerouslySetInnerHTML == "object" && l.dangerouslySetInnerHTML !== null && l.dangerouslySetInnerHTML.__html != null;
  }
  var Co = null;
  function jb() {
    var t = window.event;
    return t && t.type === "popstate" ? t === Co ? !1 : (Co = t, !0) : (Co = null, !1);
  }
  var Rd = typeof setTimeout == "function" ? setTimeout : void 0, Xb = typeof clearTimeout == "function" ? clearTimeout : void 0, C0 = typeof Promise == "function" ? Promise : void 0, D0 = typeof requestAnimationFrame == "function" ? requestAnimationFrame : Rd, Qb = typeof queueMicrotask == "function" ? queueMicrotask : typeof C0 < "u" ? function(t) {
    return C0.resolve(null).then(t).catch(Vb);
  } : Rd;
  function Vb(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function ca(t) {
    return t === "head";
  }
  function M0(t, l) {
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
          Mo(
            t.ownerDocument.documentElement
          );
        else if (e === "head") {
          e = t.ownerDocument.head, Mo(e);
          for (var u = e.firstChild; u; ) {
            var i = u.nextSibling, c = u.nodeName;
            u[yi] || c === "SCRIPT" || c === "STYLE" || c === "LINK" && u.rel.toLowerCase() === "stylesheet" || e.removeChild(u), u = i;
          }
        } else
          e === "body" && Mo(t.ownerDocument.body);
      e = n;
    } while (e);
    In(l);
  }
  function B0(t, l) {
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
  function _y(t, l, e) {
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
  function Ay(t, l) {
    t = t.style, l = l.style;
    var e = l != null ? l.hasOwnProperty("viewTransitionName") ? l.viewTransitionName : l.hasOwnProperty("view-transition-name") ? l["view-transition-name"] : null : null;
    t.viewTransitionName = e == null || typeof e == "boolean" ? "" : ("" + e).trim(), e = l != null ? l.hasOwnProperty("viewTransitionClass") ? l.viewTransitionClass : l.hasOwnProperty("view-transition-class") ? l["view-transition-class"] : null : null, t.viewTransitionClass = e == null || typeof e == "boolean" ? "" : ("" + e).trim(), t.display === "inline-block" && (l == null ? t.display = t.margin = "" : (e = l.display, t.display = e == null || typeof e == "boolean" ? "" : e, e = l.margin, e != null ? t.margin = e : (e = l.hasOwnProperty("marginTop") ? l.marginTop : l["margin-top"], t.marginTop = e == null || typeof e == "boolean" ? "" : e, l = l.hasOwnProperty("marginBottom") ? l.marginBottom : l["margin-bottom"], t.marginBottom = l == null || typeof l == "boolean" ? "" : l)));
  }
  function Cy(t, l, e) {
    return e = e.ownerDocument.defaultView, {
      rect: t,
      abs: l.position === "absolute" || l.position === "fixed",
      clip: l.clipPath !== "none" || l.overflow !== "visible" || l.filter !== "none" || l.mask !== "none" || l.mask !== "none" || l.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= e.innerHeight && t.left <= e.innerWidth
    };
  }
  function qs(t) {
    var l = t.getBoundingClientRect(), e = getComputedStyle(t);
    return Cy(l, e, t);
  }
  function Zb(t) {
    var l = t.getBoundingClientRect();
    l = new DOMRect(
      l.x + 2e4,
      l.y + 2e4,
      l.width,
      l.height
    );
    var e = getComputedStyle(t);
    return Cy(l, e, t);
  }
  function Kb(t) {
    return t.documentElement.clientHeight;
  }
  function Jb(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function $b(t, l, e, a, n, u, i, c, f) {
    var o = l.nodeType === 9 ? l : l.ownerDocument;
    try {
      var d = o.startViewTransition({
        update: function() {
          var m = o.defaultView, h = m.navigation && m.navigation.transition, b = o.fonts.status;
          a();
          var w = [];
          if (b === "loaded" && (Kb(o), o.fonts.status === "loading" && w.push(o.fonts.ready)), b = w.length, t !== null)
            for (var D = t.suspenseyImages, r = 0, s = 0; s < D.length; s++) {
              var v = D[s];
              if (!v.complete) {
                var g = v.getBoundingClientRect();
                if (0 < g.bottom && 0 < g.right && g.top < m.innerHeight && g.left < m.innerWidth) {
                  if (r += Gy(v), r > _c) {
                    w.length = b;
                    break;
                  }
                  v = new Promise(
                    Jb.bind(v)
                  ), w.push(v);
                }
              }
            }
          if (0 < w.length)
            return m = Promise.race([
              Promise.all(w),
              new Promise(function(z) {
                return setTimeout(z, 500);
              })
            ]).then(n, n), (h ? Promise.allSettled([h.finished, m]) : m).then(u, u);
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
          for (var m = o.documentElement.getAnimations({
            subtree: !0
          }), h = 0; h < m.length; h++) {
            var b = m[h], w = b.effect, D = w.pseudoElement;
            if (D != null && D.startsWith("::view-transition")) {
              y.push(b), b = w.getKeyframes();
              for (var r = D = void 0, s = !0, v = 0; v < b.length; v++) {
                var g = b[v], z = g.width;
                if (D === void 0) D = z;
                else if (D !== z) {
                  s = !1;
                  break;
                }
                if (z = g.height, r === void 0) r = z;
                else if (r !== z) {
                  s = !1;
                  break;
                }
                delete g.width, delete g.height, g.transform === "none" && delete g.transform;
              }
              s && D !== void 0 && r !== void 0 && (w.setKeyframes(b), s = getComputedStyle(
                w.target,
                w.pseudoElement
              ), s.width !== D || s.height !== r) && (s = b[0], s.width = D, s.height = r, s = b[b.length - 1], s.width = D, s.height = r, w.setKeyframes(b));
            }
          }
          i();
        },
        function(m) {
          o.__reactViewTransition === d && (o.__reactViewTransition = null);
          try {
            typeof m == "object" && m !== null && m.name === "InvalidStateError" && (m.message === "View transition was skipped because document visibility state is hidden." || m.message === "Skipping view transition because document visibility state has become hidden." || m.message === "Skipping view transition because viewport size changed." || m.message === "Transition was aborted because of invalid state") && (m = null), m !== null && f(m);
          } finally {
            a(), n(), i();
          }
        }
      ), d.finished.finally(function() {
        for (var m = 0; m < y.length; m++)
          y[m].cancel();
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
  function Dy(t) {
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
      if (My(u, t, l, e) === -1) {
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
          Wb,
          t,
          c,
          a
        );
      }
      this._eventListeners = u;
    }
  };
  function Wb(t, l, e, a) {
    return Ot(t).addEventListener(
      l,
      e,
      a
    ), !1;
  }
  gl.prototype.removeEventListener = function(t, l, e) {
    var a = this._eventListeners;
    if (a !== null && (l = My(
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
        Fb,
        t,
        e,
        n
      ), a.splice(l, 1), u !== null && u();
    }
  };
  function Fb(t, l, e, a) {
    return Ot(t).removeEventListener(
      l,
      e,
      a
    ), !1;
  }
  function Jn(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function U0(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function My(t, l, e, a) {
    if (t.length === 0) return -1;
    a = U0(a);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === l && u.listener === e && U0(u.optionsOrUseCapture) === a)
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
      By,
      t,
      void 0,
      void 0
    );
  };
  function By(t, l) {
    return t.tag === 6 ? !1 : (t = Ot(t), oS(t, l));
  }
  gl.prototype.focusLast = function(t) {
    var l = [];
    ul(
      this._fragmentFiber.child,
      !0,
      Hd,
      l,
      void 0,
      void 0
    );
    for (var e = l.length - 1; 0 <= e && !By(l[e], t); e--) ;
  };
  function Hd(t, l) {
    return l.push(t), !1;
  }
  gl.prototype.blur = function() {
    var t = Za(
      this._fragmentFiber
    );
    t !== null && (t = Ot(t), t = ci(t).activeElement, t !== null && ul(
      this._fragmentFiber.child,
      !1,
      Ib,
      t,
      void 0,
      void 0
    ));
  };
  function Ib(t, l) {
    return t.tag === 6 ? !1 : (t = Ot(t), t === l || t.contains(l) ? (l.blur(), !0) : !1);
  }
  gl.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), ul(
      this._fragmentFiber.child,
      !1,
      Pb,
      t,
      void 0,
      void 0
    );
  };
  function Pb(t, l) {
    return t.tag === 6 || (t = Ot(t), l.observe(t)), !1;
  }
  gl.prototype.unobserveUsing = function(t) {
    var l = this._observers;
    if (l !== null && l.has(t)) {
      l.delete(t), ul(
        this._fragmentFiber.child,
        !1,
        tS,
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
  function tS(t, l) {
    return t.tag === 6 || (t = Ot(t), l.unobserve(t)), !1;
  }
  var Ul = [], Do = !1;
  function lS(t, l, e) {
    Ul.push({
      fragmentInstance: t,
      observer: l,
      instance: e
    }), Do || (Do = !0, sS(function() {
      Do = !1;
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
      eS,
      t,
      void 0,
      void 0
    ), t;
  };
  function eS(t, l) {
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
      Hd,
      e,
      void 0,
      void 0
    );
    var a = Ot(l);
    if (e.length === 0) {
      if (e = a, rm(this._fragmentFiber)) {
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
      return e === t ? n = Node.DOCUMENT_POSITION_CONTAINS : a & Node.DOCUMENT_POSITION_CONTAINED_BY && (e = th(l)[1], e === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = Ot(e).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    l = Ot(e[0]), n = Ot(e[e.length - 1]);
    var u = rm(this._fragmentFiber) ? l.parentElement : a;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    a = u.compareDocumentPosition(l) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = l.compareDocumentPosition(t), c = n.compareDocumentPosition(t), f = i & Node.DOCUMENT_POSITION_CONTAINED_BY || c & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return c = a && u && i & Node.DOCUMENT_POSITION_FOLLOWING && c & Node.DOCUMENT_POSITION_PRECEDING, l = a && l === t || u && n === t || f || c ? Node.DOCUMENT_POSITION_CONTAINED_BY : !a && l === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, l & Node.DOCUMENT_POSITION_DISCONNECTED || l & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || aS(
      l,
      this._fragmentFiber,
      e[0],
      e[e.length - 1],
      t
    ) ? l : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function aS(t, l, e, a, n) {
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
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((l = !!u) && !(l = u === e) && (l = Uo(
      e,
      u,
      mm
    ), l === null ? l = !1 : (ul(
      l,
      !0,
      U1,
      u,
      e
    ), u = pn, pn = null, l = u !== null)), l) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((l = !!u) && !(l = u === a) && (l = Uo(
      a,
      u,
      mm
    ), l === null ? l = !1 : (ul(
      l,
      !0,
      R1,
      u,
      a
    ), u = pn, Bo = pn = null, l = u !== null)), l) : !1;
  }
  function R0(t, l) {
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
      Hd,
      l,
      void 0,
      void 0
    );
    var e = t !== !1;
    if (l.length === 0) {
      var a = th(
        this._fragmentFiber
      );
      if (a = e ? a[1] || a[0] || Za(this._fragmentFiber) : a[0] || a[1], a === null) return;
      if (a.tag === 6) {
        t = Ot(a), R0(t, e);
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
      n.tag === 6 ? (n = Ot(n), R0(n, e)) : Ot(n).scrollIntoView(t), a += e ? -1 : 1;
    }
  };
  function nS(t, l) {
    return t = Ot(t), Uy(t, l), !1;
  }
  function Uy(t, l) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(l);
  }
  function Ry(t, l) {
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
    }), Uy(t, l));
  }
  function uS(t, l) {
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
      typeof u.rootMargin == "string" ? lS(
        l,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(l));
  }
  function xs(t) {
    var l = t.firstChild;
    for (l && l.nodeType === 10 && (l = l.nextSibling); l; ) {
      var e = l;
      switch (l = l.nextSibling, e.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          xs(e), cf(e);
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
  function iS(t, l, e, a) {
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
  function cS(t, l, e) {
    if (l === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = _l(t.nextSibling), t === null)) return null;
    return t;
  }
  function Hy(t, l) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !l || (t = _l(t.nextSibling), t === null)) return null;
    return t;
  }
  function Ys(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function qd(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function fS(t, l) {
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
  var ks = null;
  function H0(t) {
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
  function q0(t) {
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
  function oS(t, l) {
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
  function sS(t) {
    D0(function() {
      D0(function(l) {
        return t(l);
      });
    });
  }
  function qy(t, l, e) {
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
  function xy(t, l, e) {
    for (var a in e) {
      var n = e[a];
      e.hasOwnProperty(a) && n != null && P(t, l, a, null, kb, n);
    }
    e.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === $l && (t.onclick = null), cf(t);
  }
  function Mo(t) {
    for (var l = t.attributes; l.length; )
      t.removeAttributeNode(l[0]);
    cf(t);
  }
  var Al = /* @__PURE__ */ new Map(), x0 = /* @__PURE__ */ new Set();
  function fi(t) {
    if (typeof t.getRootNode == "function") {
      var l = t.getRootNode();
      if (l.nodeType === 9 || l.nodeType === 11) return l;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var we = W.d;
  W.d = {
    f: dS,
    r: rS,
    D: mS,
    C: hS,
    L: vS,
    m: yS,
    X: pS,
    S: gS,
    M: bS
  };
  function dS() {
    var t = we.f(), l = Tf();
    return t || l;
  }
  function rS(t) {
    var l = tu(t);
    l !== null && l.tag === 5 && l.type === "form" ? Tv(l) : we.r(t);
  }
  var nu = typeof document > "u" ? null : document;
  function Yy(t, l, e) {
    var a = nu;
    if (a && typeof l == "string" && l) {
      var n = zl(l);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof e == "string" && (n += '[crossorigin="' + e + '"]'), x0.has(n) || (x0.add(n), t = { rel: t, crossOrigin: e, href: l }, a.querySelector(n) === null && (l = a.createElement("link"), kt(l, "link", t), Mt(l), a.head.appendChild(l)));
    }
  }
  function mS(t) {
    we.D(t), Yy("dns-prefetch", t, null);
  }
  function hS(t, l) {
    we.C(t, l), Yy("preconnect", t, l);
  }
  function vS(t, l, e) {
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
        kt(i, "link", t), l === "style" && (i[Rc] = !0, i.onload = i.onerror = function() {
          mh(i);
        }), Mt(i), a.head.appendChild(i);
      }
    }
  }
  function yS(t, l) {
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
  function gS(t, l, e) {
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
          ), (e = Al.get(u)) && xd(t, e);
          var f = i = a.createElement("link");
          Mt(f), kt(f, "link", t), f._p = new Promise(function(o, d) {
            f.onload = o, f.onerror = d;
          }), f.addEventListener("load", function() {
            c.loading |= 1;
          }), f.addEventListener("error", function() {
            c.loading |= 2;
          }), c.loading |= 4, wc(i, l, a);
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
  function pS(t, l) {
    we.X(t, l);
    var e = nu;
    if (e && t) {
      var a = Dn(e).hoistableScripts, n = uu(t), u = a.get(n);
      u || (u = e.querySelector(Ei(n)), u || (t = at({ src: t, async: !0 }, l), (l = Al.get(n)) && Yd(t, l), u = e.createElement("script"), Mt(u), kt(u, "link", t), e.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function bS(t, l) {
    we.M(t, l);
    var e = nu;
    if (e && t) {
      var a = Dn(e).hoistableScripts, n = uu(t), u = a.get(n);
      u || (u = e.querySelector(Ei(n)), u || (t = at({ src: t, async: !0, type: "module" }, l), (l = Al.get(n)) && Yd(t, l), u = e.createElement("script"), Mt(u), kt(u, "link", t), e.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, a.set(n, u));
    }
  }
  function Y0(t, l, e, a) {
    var n = (n = Ve.current) ? fi(n) : null;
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
          }, Al.set(t, u)), SS(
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
  function ky(t) {
    return at({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function SS(t, l, e, a) {
    if (l = t.querySelector(
      'link[rel="preload"][as="style"][' + l + "]"
    )) {
      if (l[Rc] !== !0) {
        a.loading = 1;
        return;
      }
    } else
      l = t.createElement("link"), l[Rc] = !0, l.onload = l.onerror = mh.bind(null, l), kt(l, "link", e), Mt(l), t.head.appendChild(l);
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
  function k0(t, l, e) {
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
          ), Mt(a), kt(a, "style", n), wc(a, e.precedence, t), l.instance = a;
        case "stylesheet":
          n = $n(e.href);
          var u = t.querySelector(
            Ni(n)
          );
          if (u)
            return l.state.loading |= 4, l.instance = u, Mt(u), u;
          a = ky(e), (n = Al.get(n)) && xd(a, n), u = (t.ownerDocument || t).createElement("link"), Mt(u);
          var i = u;
          return i._p = new Promise(function(c, f) {
            i.onload = c, i.onerror = f;
          }), kt(u, "link", a), l.state.loading |= 4, wc(u, e.precedence, t), l.instance = u;
        case "script":
          return u = uu(e.src), (n = t.querySelector(
            Ei(u)
          )) ? (l.instance = n, Mt(n), n) : (a = e, (n = Al.get(u)) && (a = at({}, e), Yd(a, n)), t = t.ownerDocument || t, n = t.createElement("script"), Mt(n), kt(n, "link", a), t.head.appendChild(n), l.instance = n);
        case "void":
          return null;
        default:
          throw Error(S(443, l.type));
      }
    else
      l.type === "stylesheet" && (l.state.loading & 4) === 0 && (a = l.instance, l.state.loading |= 4, wc(a, e.precedence, t));
    return l.instance;
  }
  function wc(t, l, e) {
    for (var a = e.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = a.length ? a[a.length - 1] : null, u = n, i = 0; i < a.length; i++) {
      var c = a[i];
      if (c.dataset.precedence === l) u = c;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (l = e.nodeType === 9 ? e.head : e, l.insertBefore(t, l.firstChild));
  }
  function xd(t, l) {
    t.crossOrigin == null && (t.crossOrigin = l.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = l.referrerPolicy), t.title == null && (t.title = l.title);
  }
  function Yd(t, l) {
    t.crossOrigin == null && (t.crossOrigin = l.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = l.referrerPolicy), t.integrity == null && (t.integrity = l.integrity);
  }
  var Oc = null;
  function L0(t, l, e) {
    if (Oc === null) {
      var a = /* @__PURE__ */ new Map(), n = Oc = /* @__PURE__ */ new Map();
      n.set(e, a);
    } else
      n = Oc, a = n.get(e), a || (a = /* @__PURE__ */ new Map(), n.set(e, a));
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
  function Ls(t, l, e) {
    t = t.ownerDocument || t, t.head.insertBefore(
      e,
      l === "title" ? t.querySelector("head > title") : null
    );
  }
  function TS(t, l, e) {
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
  function G0(t, l) {
    return t === "img" && l.src != null && l.src !== "" && l.onLoad == null && l.loading !== "lazy";
  }
  function Ly(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function Gy(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function j0(t, l) {
    typeof l.decode == "function" && (t.imgCount++, l.complete || (t.imgBytes += Gy(l), t.suspenseyImages.push(l)), t = zS.bind(t), l.decode().then(t, t));
  }
  function NS(t, l, e, a) {
    if (e.type === "stylesheet" && (typeof a.media != "string" || matchMedia(a.media).matches !== !1) && (e.state.loading & 4) === 0) {
      if (e.instance === null) {
        var n = $n(a.href), u = l.querySelector(
          Ni(n)
        );
        if (u) {
          l = u._p, l !== null && typeof l == "object" && typeof l.then == "function" && (t.count++, t = oi.bind(t), l.then(t, t)), e.state.loading |= 4, e.instance = u, Mt(u);
          return;
        }
        u = l.ownerDocument || l, a = ky(a), (n = Al.get(n)) && xd(a, n), u = u.createElement("link"), Mt(u);
        var i = u;
        i._p = new Promise(function(c, f) {
          i.onload = c, i.onerror = f;
        }), kt(u, "link", a), e.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(e, l), (l = e.state.preload) && (e.state.loading & 3) === 0 && (t.count++, e = oi.bind(t), l.addEventListener("load", e), l.addEventListener("error", e));
    }
  }
  var _c = 0;
  function ES(t, l) {
    return t.stylesheets && t.count === 0 && Ac(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(e) {
      var a = setTimeout(function() {
        if (t.stylesheets && Ac(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + l);
      0 < t.imgBytes && _c === 0 && (_c = 62500 * Gb());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && Ac(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > _c ? 50 : 800) + l
      );
      return t.unsuspend = e, function() {
        t.unsuspend = null, clearTimeout(a), clearTimeout(n);
      };
    } : null;
  }
  function jy(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) Ac(t, t.stylesheets);
      else if (t.unsuspend) {
        var l = t.unsuspend;
        t.unsuspend = null, l();
      }
    }
  }
  function oi() {
    this.count--, jy(this);
  }
  function zS() {
    this.imgCount--, jy(this);
  }
  var af = null;
  function Ac(t, l) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, af = /* @__PURE__ */ new Map(), l.forEach(wS, t), af = null, oi.call(t));
  }
  function wS(t, l) {
    if (!(l.state.loading & 4)) {
      var e = af.get(t);
      if (e) var a = e.get(null);
      else {
        e = /* @__PURE__ */ new Map(), af.set(t, e);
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
  function OS(t, l, e, a, n, u, i, c, f) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = no(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = no(0), this.hiddenUpdates = no(null), this.identifierPrefix = a, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = f, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function Xy(t, l, e, a, n, u, i, c, f, o, d, y) {
    return t = new OS(
      t,
      l,
      e,
      i,
      f,
      o,
      d,
      y,
      c
    ), l = 1, u === !0 && (l |= 24), u = al(3, null, null, l), t.current = u, u.stateNode = t, l = nd(), l.refCount++, t.pooledCache = l, l.refCount++, u.memoizedState = {
      element: a,
      isDehydrated: e,
      cache: l
    }, cd(u), t;
  }
  function Qy(t) {
    return t ? (t = On, t) : On;
  }
  function Vy(t, l, e, a, n, u) {
    n = Qy(n), a.context === null ? a.context = n : a.pendingContext = n, a = Ke(l), a.payload = { element: e }, u = u === void 0 ? null : u, u !== null && (a.callback = u), e = Je(t, a, l), e !== null && (nl(e, t, l), Gu(e, t, l));
  }
  function X0(t, l) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var e = t.retryLane;
      t.retryLane = e !== 0 && e < l ? e : l;
    }
  }
  function kd(t, l) {
    X0(t, l), (t = t.alternate) && X0(t, l);
  }
  function Zy(t) {
    if (t.tag === 13 || t.tag === 31) {
      var l = $a(t, 67108864);
      l !== null && nl(l, t, 67108864), kd(t, 67108864);
    }
  }
  function Q0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var l = vl();
      l = Zs(l);
      var e = $a(t, l);
      e !== null && nl(e, t, l), kd(t, l);
    }
  }
  var Fn = !0;
  function _S(t, l, e, a) {
    var n = H.T;
    H.T = null;
    var u = W.p;
    try {
      W.p = 2, Ld(t, l, e, a);
    } finally {
      W.p = u, H.T = n;
    }
  }
  function AS(t, l, e, a) {
    var n = H.T;
    H.T = null;
    var u = W.p;
    try {
      W.p = 8, Ld(t, l, e, a);
    } finally {
      W.p = u, H.T = n;
    }
  }
  function Ld(t, l, e, a) {
    if (Fn) {
      var n = Gs(a);
      if (n === null)
        Ao(
          t,
          l,
          a,
          nf,
          e
        ), V0(t, a);
      else if (DS(
        n,
        t,
        l,
        e,
        a
      ))
        a.stopPropagation();
      else if (V0(t, a), l & 4 && -1 < CS.indexOf(t)) {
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
                    ee(u), ($ & 6) === 0 && (Ic = rl() + 500, Ti(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                c = $a(u, 2), c !== null && nl(c, u, 2), Tf(), kd(u, 2);
            }
          if (u = Gs(a), u === null && Ao(
            t,
            l,
            a,
            nf,
            e
          ), u === n) break;
          n = u;
        }
        n !== null && a.stopPropagation();
      } else
        Ao(
          t,
          l,
          a,
          null,
          e
        );
    }
  }
  function Gs(t) {
    return t = $s(t), Gd(t);
  }
  var nf = null;
  function Gd(t) {
    if (nf = null, t = Ma(t), t !== null) {
      var l = ri(t);
      if (l === null) t = null;
      else {
        var e = l.tag;
        if (e === 13) {
          if (t = F0(l), t !== null) return t;
          t = null;
        } else if (e === 31) {
          if (t = I0(l), t !== null) return t;
          t = null;
        } else if (e === 3) {
          if (l.stateNode.current.memoizedState.isDehydrated)
            return l.tag === 3 ? l.stateNode.containerInfo : null;
          t = null;
        } else l !== t && (t = null);
      }
    }
    return nf = t, null;
  }
  function Ky(t) {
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
        switch (X1()) {
          case nh:
            return 2;
          case uh:
            return 8;
          case Uc:
          case Q1:
            return 32;
          case ih:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var js = !1, Ie = null, Pe = null, ta = null, si = /* @__PURE__ */ new Map(), di = /* @__PURE__ */ new Map(), Ye = [], CS = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function V0(t, l) {
    switch (t) {
      case "focusin":
      case "focusout":
        Ie = null;
        break;
      case "dragenter":
      case "dragleave":
        Pe = null;
        break;
      case "mouseover":
      case "mouseout":
        ta = null;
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
    }, l !== null && (l = tu(l), l !== null && Zy(l)), t) : (t.eventSystemFlags |= a, l = t.targetContainers, n !== null && l.indexOf(n) === -1 && l.push(n), t);
  }
  function DS(t, l, e, a, n) {
    switch (l) {
      case "focusin":
        return Ie = Du(
          Ie,
          t,
          l,
          e,
          a,
          n
        ), !0;
      case "dragenter":
        return Pe = Du(
          Pe,
          t,
          l,
          e,
          a,
          n
        ), !0;
      case "mouseover":
        return ta = Du(
          ta,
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
  function Jy(t) {
    var l = Ma(t.target);
    if (l !== null) {
      var e = ri(l);
      if (e !== null) {
        if (l = e.tag, l === 13) {
          if (l = F0(e), l !== null) {
            t.blockedOn = l, gm(t.priority, function() {
              Q0(e);
            });
            return;
          }
        } else if (l === 31) {
          if (l = I0(e), l !== null) {
            t.blockedOn = l, gm(t.priority, function() {
              Q0(e);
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
  function Cc(t) {
    if (t.blockedOn !== null) return !1;
    for (var l = t.targetContainers; 0 < l.length; ) {
      var e = Gs(t.nativeEvent);
      if (e === null) {
        e = t.nativeEvent;
        var a = new e.constructor(
          e.type,
          e
        );
        Vo = a, e.target.dispatchEvent(a), Vo = null;
      } else
        return l = tu(e), l !== null && Zy(l), t.blockedOn = e, !1;
      l.shift();
    }
    return !0;
  }
  function Z0(t, l, e) {
    Cc(t) && e.delete(l);
  }
  function MS() {
    js = !1, Ie !== null && Cc(Ie) && (Ie = null), Pe !== null && Cc(Pe) && (Pe = null), ta !== null && Cc(ta) && (ta = null), si.forEach(Z0), di.forEach(Z0);
  }
  function oc(t, l) {
    t.blockedOn === l && (t.blockedOn = null, js || (js = !0, _t.unstable_scheduleCallback(
      _t.unstable_NormalPriority,
      MS
    )));
  }
  var sc = null;
  function K0(t) {
    sc !== t && (sc = t, _t.unstable_scheduleCallback(
      _t.unstable_NormalPriority,
      function() {
        sc === t && (sc = null);
        for (var l = 0; l < t.length; l += 3) {
          var e = t[l], a = t[l + 1], n = t[l + 2];
          if (typeof a != "function") {
            if (Gd(a || e) === null)
              continue;
            break;
          }
          var u = tu(e);
          u !== null && (t.splice(l, 3), l -= 3, cs(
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
      return oc(f, t);
    }
    Ie !== null && oc(Ie, t), Pe !== null && oc(Pe, t), ta !== null && oc(ta, t), si.forEach(l), di.forEach(l);
    for (var e = 0; e < Ye.length; e++) {
      var a = Ye[e];
      a.blockedOn === t && (a.blockedOn = null);
    }
    for (; 0 < Ye.length && (e = Ye[0], e.blockedOn === null); )
      Jy(e), e.blockedOn === null && Ye.shift();
    if (e = (t.ownerDocument || t).$$reactFormReplay, e != null)
      for (a = 0; a < e.length; a += 3) {
        var n = e[a], u = e[a + 1], i = n[il] || null;
        if (typeof u == "function")
          i || K0(e);
        else if (i) {
          var c = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[il] || null)
              c = i.formAction;
            else if (Gd(n) !== null) continue;
          } else c = i.action;
          typeof c == "function" ? e[a + 1] = c : (e.splice(a, 3), a -= 3), K0(e);
        }
      }
  }
  function $y() {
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
  function jd(t) {
    this._internalRoot = t;
  }
  zf.prototype.render = jd.prototype.render = function(t) {
    var l = this._internalRoot;
    if (l === null) throw Error(S(409));
    var e = l.current, a = vl();
    Vy(e, a, t, l, null, null);
  };
  zf.prototype.unmount = jd.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var l = t.containerInfo;
      Vy(t.current, 2, null, t, null, null), Tf(), l[Pn] = null;
    }
  };
  function zf(t) {
    this._internalRoot = t;
  }
  zf.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var l = rh();
      t = { blockedOn: null, target: t, priority: l };
      for (var e = 0; e < Ye.length && l !== 0 && l < Ye[e].priority; e++) ;
      Ye.splice(e, 0, t), e === 0 && Jy(t);
    }
  };
  var J0 = $0.version;
  if (J0 !== "19.3.1")
    throw Error(
      S(
        527,
        J0,
        "19.3.1"
      )
    );
  W.findDOMNode = function(t) {
    var l = t._reactInternals;
    if (l === void 0)
      throw typeof t.render == "function" ? Error(S(188)) : (t = Object.keys(t).join(","), Error(S(268, t)));
    return t = B1(l), t = t !== null ? P0(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var BS = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: H,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (Mu = __REACT_DEVTOOLS_GLOBAL_HOOK__, !Mu.isDisabled && Mu.supportsFiber))
    try {
      mi = Mu.inject(
        BS
      ), ml = Mu;
    } catch {
    }
  var Mu;
  wf.createRoot = function(t, l) {
    if (!W0(t)) throw Error(S(299));
    var e = !1, a = "", n = Cv, u = Dv, i = Mv;
    return l != null && (l.unstable_strictMode === !0 && (e = !0), l.identifierPrefix !== void 0 && (a = l.identifierPrefix), l.onUncaughtError !== void 0 && (n = l.onUncaughtError), l.onCaughtError !== void 0 && (u = l.onCaughtError), l.onRecoverableError !== void 0 && (i = l.onRecoverableError)), l = Xy(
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
      $y
    ), t[Pn] = l.current, Ud(t), new jd(l);
  };
  wf.hydrateRoot = function(t, l, e) {
    if (!W0(t)) throw Error(S(299));
    var a = !1, n = "", u = Cv, i = Dv, c = Mv, f = null;
    return e != null && (e.unstable_strictMode === !0 && (a = !0), e.identifierPrefix !== void 0 && (n = e.identifierPrefix), e.onUncaughtError !== void 0 && (u = e.onUncaughtError), e.onCaughtError !== void 0 && (i = e.onCaughtError), e.onRecoverableError !== void 0 && (c = e.onRecoverableError), e.formState !== void 0 && (f = e.formState)), l = Xy(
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
      $y
    ), l.context = Qy(null), e = l.current, a = vl(), a = Zs(a), n = Ke(a), n.callback = null, Je(e, n, a), e = a, l.current.lanes = e, vi(l, e), ee(l), t[Pn] = l.current, Ud(t), new zf(l);
  };
  wf.version = "19.3.1";
});

// node_modules/react-dom/client.js
var Py = Gl(($2, Iy) => {
  "use strict";
  function Fy() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Fy);
      } catch (t) {
        console.error(t);
      }
  }
  Fy(), Iy.exports = Wy();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var lg = Gl((Of) => {
  "use strict";
  var US = /* @__PURE__ */ Symbol.for("react.transitional.element"), RS = /* @__PURE__ */ Symbol.for("react.fragment");
  function tg(t, l, e) {
    var a = null;
    if (e !== void 0 && (a = "" + e), l.key !== void 0 && (a = "" + l.key), "key" in l) {
      e = {};
      for (var n in l)
        n !== "key" && (e[n] = l[n]);
    } else e = l;
    return l = e.ref, {
      $$typeof: US,
      type: t,
      key: a,
      ref: l !== void 0 ? l : null,
      props: e
    };
  }
  Of.Fragment = RS;
  Of.jsx = tg;
  Of.jsxs = tg;
});

// node_modules/react/jsx-runtime.js
var x = Gl((I2, eg) => {
  "use strict";
  eg.exports = lg();
});

// screens/index.jsx
var Ig = A(Li(), 1), Pg = A(Py(), 1);

// screens/decided.jsx
import * as dr from "../../api.js";
import { draft as jS, drafts as XS } from "../../kit.js";
import * as Ae from "../now-rules.js";

// design/react/kit/build.jsx
var Mf = A(Jt(), 1);

// design/react/kit/pane.jsx
var Jd = A(Jt(), 1);

// design/react/kit/names.js
var nt = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var ae = A(x(), 1);
function fa({ small: t, children: l }) {
  return /* @__PURE__ */ (0, ae.jsx)("svg", { className: nt("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: l });
}
var ag = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function oa({ state: t, label: l }) {
  return /* @__PURE__ */ (0, ae.jsx)("svg", { className: nt("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...l ? { role: "img", "aria-label": l } : { "aria-hidden": !0 }, children: ag[t] ? /* @__PURE__ */ (0, ae.jsx)("path", { d: ag[t] }) : /* @__PURE__ */ (0, ae.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var Fa = ({ label: t }) => /* @__PURE__ */ (0, ae.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function Ia() {
  return /* @__PURE__ */ (0, ae.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, ae.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var sa = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, ae.jsx)("span", { className: "dot", role: "img", "aria-label": t }), Pa = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, ae.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var ng = A(Jt(), 1), _f = (0, ng.createContext)(null);

// design/react/kit/sizes.jsx
var Vt = A(Jt(), 1), Xd = A(Li(), 1);
var ql = A(x(), 1), Af = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, Cf = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, HS = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, qS = 1100, Oe = (0, Vt.createContext)(null), Qd = /* @__PURE__ */ new Map(), xS = (t) => {
  try {
    return Qd.get(t) || localStorage.getItem(`design-size:${t}`) || Cf[t];
  } catch {
    return Qd.get(t) || Cf[t];
  }
}, ug = (t, l) => {
  Qd.set(t, l);
  try {
    localStorage.setItem(`design-size:${t}`, l);
  } catch {
  }
};
function Vd(t, l) {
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
    q && globalThis.redraw ? globalThis.redraw.around(q, () => (0, Xd.flushSync)(N)) : (0, Xd.flushSync)(N);
  }
  let y = e.width < 900, m = !!t && !y, h = t === "build", b = h ? ["contracted", "standard", "expanded"] : e.width >= qS ? ["narrow", "half", "full"] : ["narrow", "full"], w = (N) => b.includes(N) ? N : b[0], D = m ? n?.size || w(xS(t)) : null, r = (N) => {
    if (h) return N === "contracted" ? 45 : N === "standard" ? Math.max(264, Math.round(e.zone / 2)) : e.zone - e.below;
    let q = e.width - (l.current.querySelector(".side")?.offsetWidth || 0);
    return N === "narrow" ? e.width < 1200 ? 300 : 372 : N === "half" ? Math.round(q / 2) : q;
  }, s = (N) => l.current.matches(N) ? l.current : l.current.querySelector(N), v = () => s(h ? ".buildpart" : ".sized"), g = (N) => h ? { height: `${N.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(N).gridTemplateColumns }, z = (N) => {
    let q = v(), R = matchMedia("(prefers-reduced-motion: reduce)").matches, rt = q && !R && g(q);
    if (d(N), !rt) return;
    let Kt = getComputedStyle(q);
    q.animate([rt, g(q)], { duration: parseFloat(Kt.getPropertyValue("--t-regular")) || 0, easing: Kt.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, U = (N) => {
    !b.includes(N) || N === D || z(() => {
      ug(t, N), i((q) => q + 1);
    });
  };
  return {
    active: m,
    phone: y,
    build: h,
    size: D,
    ladder: b,
    drag: n,
    extent: r,
    set: U,
    start: (N) => {
      if (N.button || f.current) return;
      N.preventDefault(), N.currentTarget.focus({ preventScroll: !0 });
      let q = s(h ? ".zone" : ".sized").getBoundingClientRect(), R = { x: N.clientX, y: N.clientY }, rt = null, Kt = (wa) => {
        if (!rt && Math.abs(wa.clientX - R.x) + Math.abs(wa.clientY - R.y) < 3) return;
        let t1 = h ? wa.clientY - q.top : q.right - wa.clientX, kf = Math.round(Math.min(Math.max(t1, r(b[0])), r(b.at(-1)))), l1 = b.reduce((Br, Ur) => Math.abs(r(Ur) - kf) < Math.abs(r(Br) - kf) ? Ur : Br);
        rt = { px: kf, size: l1 }, d(() => u(rt));
      }, Ll = () => {
        removeEventListener("pointermove", Kt), removeEventListener("pointerup", xi), removeEventListener("pointercancel", za), removeEventListener("keydown", Mr, !0), f.current = null;
      }, xi = () => {
        Ll(), rt && z(() => {
          ug(t, rt.size), u(null);
        });
      }, za = () => {
        Ll(), rt && z(() => u(null));
      }, Mr = (wa) => {
        wa.key === "Escape" && (wa.preventDefault(), za());
      };
      addEventListener("pointermove", Kt), addEventListener("pointerup", xi), addEventListener("pointercancel", za), addEventListener("keydown", Mr, !0), f.current = Ll;
    },
    usual: () => U(b.includes(Cf[t]) ? Cf[t] : b[0]),
    step: (N) => U(b[b.indexOf(D) + N]),
    /* Where a build is low, a question takes one line in Standard. */
    short: h && D === "standard" && e.zone > 0 && e.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => U(b.at(-2)),
    talk: () => {
      D === b.at(-1) && (h || D === "full") && U(b.at(-2)), l.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function Zd() {
  let { size: t, ladder: l, build: e, step: a } = (0, Vt.useContext)(Oe), n = l.indexOf(t), u = (f, o) => {
    let d = l[n + f], y = d ? `${f > 0 ? "Expand" : "Contract"} to ${Af[d]}` : `Already the ${f > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, ql.jsx)("button", { type: "button", className: "icon-btn", "data-f": f > 0 ? "bigger" : "smaller", "aria-disabled": !d, "aria-label": y, title: d ? y : void 0, onClick: () => a(f), children: /* @__PURE__ */ (0, ql.jsx)(fa, { children: /* @__PURE__ */ (0, ql.jsx)("path", { d: HS[o] }) }) });
  }, i = u(-1, e ? "up" : "right"), c = u(1, e ? "down" : "left");
  return /* @__PURE__ */ (0, ql.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    e ? i : c,
    /* @__PURE__ */ (0, ql.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: Af[t] }),
    e ? c : i
  ] });
}
function Kd() {
  let { size: t, build: l, start: e, step: a, set: n, ladder: u, usual: i } = (0, Vt.useContext)(Oe), c = (f) => {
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
      "aria-label": `Size: ${Af[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: e,
      onKeyDown: c,
      onDoubleClick: i
    }
  );
}
function Df({ sizes: t }) {
  let { drag: l, ladder: e, extent: a, build: n, size: u } = t;
  return l ? /* @__PURE__ */ (0, ql.jsx)("div", { className: "stops", "aria-hidden": "true", children: e.map((i) => {
    let c = a(i), f = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${c}` : "Expanded \xB7 all but the box" : `${Af[i]} \xB7 ${c}`;
    return /* @__PURE__ */ (0, ql.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: c } : { left: `calc(100% - ${c}px)` }, children: /* @__PURE__ */ (0, ql.jsx)("span", { children: f }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var Gt = A(x(), 1);
function ne({ label: t, title: l, aside: e, actions: a, onClose: n, foot: u, children: i, prose: c }) {
  let f = (0, Jd.useContext)(_f), o = (0, Jd.useContext)(Oe);
  return /* @__PURE__ */ (0, Gt.jsxs)("aside", { className: "pane", "aria-label": t || l, children: [
    /* @__PURE__ */ (0, Gt.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, Gt.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, Gt.jsx)("h2", { className: "title", children: l }),
      e && o?.size !== "narrow" && /* @__PURE__ */ (0, Gt.jsx)("span", { className: "aside", children: e }),
      o && /* @__PURE__ */ (0, Gt.jsx)("span", { className: "spacer" }),
      a,
      n && (o ? /* @__PURE__ */ (0, Gt.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, Gt.jsx)(fa, { children: /* @__PURE__ */ (0, Gt.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, Gt.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      o && /* @__PURE__ */ (0, Gt.jsx)(Zd, {})
    ] }),
    f && /* @__PURE__ */ (0, Gt.jsx)("div", { className: "narrow-only", children: f }),
    /* @__PURE__ */ (0, Gt.jsx)("div", { className: c ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, Gt.jsx)("div", { className: "foot", children: u }),
    o && /* @__PURE__ */ (0, Gt.jsx)(Kd, {})
  ] });
}

// design/react/kit/build.jsx
var $d = A(x(), 1);

// design/react/kit/composer.jsx
var ig = A(Jt(), 1);
var ue = A(x(), 1);
function Wd({ label: t = "Message", placeholder: l, value: e, onChange: a, onSend: n, disabled: u, to: i, tools: c, about: f, onDropAbout: o, className: d }) {
  let y = (0, ig.useRef)(null), m = (b) => {
    b.preventDefault();
    let w = e.trim();
    w && !u && n(w);
  }, h = (b) => {
    b.key !== "Enter" || b.shiftKey || b.nativeEvent.isComposing || b.currentTarget.closest(".app")?.clientWidth < 900 || (b.preventDefault(), y.current.requestSubmit());
  };
  return /* @__PURE__ */ (0, ue.jsxs)("form", { ref: y, className: nt("composer", d), onSubmit: m, children: [
    f && /* @__PURE__ */ (0, ue.jsxs)("div", { className: "about-line", children: [
      /* @__PURE__ */ (0, ue.jsx)("span", { children: f }),
      o && /* @__PURE__ */ (0, ue.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: o, children: "\xD7" })
    ] }),
    /* @__PURE__ */ (0, ue.jsx)("textarea", { rows: 1, "aria-label": t, placeholder: l, value: e, onChange: (b) => a(b.target.value), onKeyDown: h }),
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
var Id = A(Jt(), 1);

// design/react/kit/button.jsx
var Fd = A(x(), 1);
function C({ variant: t, type: l = "button", className: e, ...a }) {
  return /* @__PURE__ */ (0, Fd.jsx)("button", { type: l, className: nt("btn", t, e), ...a });
}
function Ut({ muted: t, type: l = "button", className: e, ...a }) {
  return /* @__PURE__ */ (0, Fd.jsx)("button", { type: l, className: nt("link", t && "muted", e), ...a });
}

// design/react/kit/cover.jsx
var cg = A(x(), 1);

// design/react/kit/field.jsx
var YS = A(Jt(), 1);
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
function ie({ id: t, name: l, why: e, mark: a, num: n, tone: u, picked: i, onPick: c, pickLabel: f, grip: o, current: d, onOpen: y, end: m, inside: h, className: b, ...w }) {
  return /* @__PURE__ */ (0, bt.jsxs)(bt.Fragment, { children: [
    /* @__PURE__ */ (0, bt.jsxs)("li", { className: nt("line-item", b), "data-row": t, children: [
      c && /* @__PURE__ */ (0, bt.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, bt.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": f || `Pick ${l}`, onChange: (D) => c(D.target.checked) }) }),
      o && /* @__PURE__ */ (0, bt.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, bt.jsxs)("button", { type: "button", className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": d ? "true" : void 0, onClick: y, ...w, children: [
        /* @__PURE__ */ (0, bt.jsx)("span", { className: "mark", children: a }),
        /* @__PURE__ */ (0, bt.jsx)("span", { className: "name", children: l }),
        /* @__PURE__ */ (0, bt.jsx)("span", { className: nt("why", u), children: e }),
        n && /* @__PURE__ */ (0, bt.jsx)("span", { className: "num", children: n })
      ] }),
      m
    ] }),
    h && /* @__PURE__ */ (0, bt.jsx)("li", { className: "inside", children: h })
  ] });
}

// design/react/kit/layout.jsx
var iu = A(Jt(), 1);

// design/react/kit/kept.js
var fg = A(Jt(), 1), Bf = "foot", Pd = /* @__PURE__ */ new Map();
function tr(t, l) {
  return (0, fg.useCallback)((e) => {
    if (!e) return;
    let a = !1, n = () => e.scrollHeight - e.clientHeight, u = () => {
      if (a || !e.clientHeight) return;
      let d = Pd.has(t) ? Pd.get(t) : l ? Bf : 0;
      (d === Bf ? n() <= 0 : n() < d) || (e.scrollTop = d === Bf ? e.scrollHeight : d, f());
    }, i = new ResizeObserver(() => u()), c = new MutationObserver(() => u()), f = () => {
      a = !0, i.disconnect(), c.disconnect();
    }, o = () => {
      e.scrollTop && f(), a && e.clientHeight && Pd.set(t, l && n() - e.scrollTop < 1 ? Bf : e.scrollTop);
    };
    return i.observe(e), c.observe(e, { childList: !0, subtree: !0 }), u(), e.addEventListener("scroll", o, { passive: !0 }), () => {
      f(), e.removeEventListener("scroll", o);
    };
  }, [t, l]);
}

// design/react/kit/layout.jsx
var X = A(x(), 1), lr = (t) => t.closest(".app")?.clientWidth < 900;
function kS() {
  let t = (0, iu.useRef)(null);
  return (0, iu.useLayoutEffect)(() => {
    let l = t.current.parentElement, e = l.querySelector(":scope > .pane"), a = document.activeElement, n = lr(l) ? "pushes-in" : "slides-in";
    e.classList.add(n);
    let u = () => e.classList.remove(n);
    return e.addEventListener("animationend", u), lr(l) && e.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      e.removeEventListener("animationend", u);
      let i = l.querySelector(":scope > .pane"), c = i?.contains(document.activeElement), f = l.querySelector(':scope > .screen > .scroll [aria-current="true"]') || a;
      if (i && l.isConnected && lr(l) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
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
var er = (t, l) => typeof t == "function" ? t(l) : t, og = (t) => ({ size: t.size, short: t.short, talk: t.talk }), sg = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function ln({ name: t, side: l, head: e, banner: a, children: n, foot: u, opened: i, bar: c, cover: f, scrollClass: o, kind: d }) {
  let y = tr(t), m = (0, iu.useRef)(null), h = Vd(d, m), b = er(i, og(h)), w = !!b && h.active;
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("div", { ref: m, className: nt("frame", b && "opened", w && `sized size-${h.size}`, h.drag && "dragging"), style: sg(h.drag), inert: !!f, children: [
      l,
      /* @__PURE__ */ (0, X.jsxs)("section", { className: nt("screen", c && "with-bar"), children: [
        /* @__PURE__ */ (0, X.jsx)("header", { className: "head", children: e }),
        a,
        /* @__PURE__ */ (0, X.jsx)("div", { ref: y, className: nt("scroll", o), children: n }, t),
        u
      ] }),
      b && /* @__PURE__ */ (0, X.jsx)(kS, {}),
      /* @__PURE__ */ (0, X.jsx)(_f.Provider, { value: a || null, children: /* @__PURE__ */ (0, X.jsx)(Oe.Provider, { value: w ? h : null, children: b }) }),
      w && /* @__PURE__ */ (0, X.jsx)(Df, { sizes: h }),
      c
    ] }),
    f
  ] });
}
var LS = { narrow: "narrow-pane", wide: "wide" };
function ar({ name: t, side: l, title: e, from: a, tabs: n, actions: u, onBack: i, banner: c, top: f, children: o, below: d, pane: y, size: m = "narrow", onPane: h, onTurn: b, paneNames: w, answering: D, cover: r, kind: s }) {
  let v = tr(`talk:${t}`, !0), g = (0, iu.useRef)(null), z = Vd(s, g), U = og(z), _ = er(y, U), N = !!_ && z.active, q = N && z.build, R = /* @__PURE__ */ (0, X.jsx)("div", { ref: v, className: "talk", children: /* @__PURE__ */ (0, X.jsx)("div", { className: "column", children: o }) }, t), rt = /* @__PURE__ */ (0, X.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, X.jsx)(Oe.Provider, { value: N ? z : null, children: er(d, U) }) }), Kt = /* @__PURE__ */ (0, X.jsx)(Oe.Provider, { value: N ? z : null, children: _ }), Ll = q ? `build size-${z.size}` : nt(_ && "with-pane", _ && (N ? `sized size-${z.size}` : LS[z.build ? "wide" : m]), _ && h && "on-pane", _ && D && "answering");
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("div", { ref: g, className: "frame", inert: !!r, children: [
      l,
      /* @__PURE__ */ (0, X.jsxs)("section", { className: nt("chat", Ll, z.drag && "dragging"), style: sg(z.drag), children: [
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
          _ && w && /* @__PURE__ */ (0, X.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: w.map((xi, za) => /* @__PURE__ */ (0, X.jsx)("button", { type: "button", "aria-pressed": !!h == !!za, onClick: () => b(!!za), children: xi }, za)) })
        ] }),
        q ? /* @__PURE__ */ (0, X.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, X.jsx)(Df, { sizes: z }),
          Kt,
          R,
          rt
        ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
          R,
          rt,
          Kt,
          N && /* @__PURE__ */ (0, X.jsx)(Df, { sizes: z })
        ] })
      ] })
    ] }),
    r
  ] });
}

// design/react/kit/menu.jsx
var en = A(Jt(), 1);
var st = A(x(), 1), GS = /* @__PURE__ */ (0, st.jsx)(fa, { children: /* @__PURE__ */ (0, st.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), nr = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function ur({ item: t }) {
  let { label: l, run: e, href: a, icon: n, tail: u, danger: i, disabled: c, menu: f, className: o, ...d } = t, y = /* @__PURE__ */ (0, st.jsxs)(st.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, st.jsx)("span", { className: "name", children: l }),
    u && /* @__PURE__ */ (0, st.jsx)("span", { className: "tail", children: u })
  ] }), m = { className: nt("nav", i && "danger", o), onClick: e, ...d };
  return a ? /* @__PURE__ */ (0, st.jsx)("a", { href: a, ...m, children: y }) : /* @__PURE__ */ (0, st.jsx)("button", { type: "button", disabled: c, ...m, ...f ? { "data-menu": "" } : {}, children: y });
}
var dg = (t, l) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((e) => dg(e, t.label)) : [{ ...t, label: l ? t.wide || `${l} ${t.label.toLowerCase()}` : t.label }], ir = (t) => t.key ?? t.label;
function rg({ items: t }) {
  return /* @__PURE__ */ (0, st.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((l, e) => {
    if (l === "-") return [/* @__PURE__ */ (0, st.jsx)("li", { role: "separator" }, `-${e}`)];
    let { items: a, wide: n, key: u, ...i } = l;
    return a ? [
      ...dg(l).map((c, f) => {
        if (c === "-") return /* @__PURE__ */ (0, st.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${ir(l)}-${f}`);
        let { items: o, wide: d, key: y, ...m } = c;
        return /* @__PURE__ */ (0, st.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, st.jsx)(ur, { item: m }) }, `wide:${m.label}`);
      }),
      /* @__PURE__ */ (0, st.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, st.jsx)(ur, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, st.jsx)(rg, { items: a })
      ] }, ir(l))
    ] : [/* @__PURE__ */ (0, st.jsx)("li", { children: /* @__PURE__ */ (0, st.jsx)(ur, { item: i }) }, ir(l))];
  }) });
}
function an({ label: t, items: l, className: e = "icon-btn", children: a = GS, ...n }) {
  let u = (0, en.useRef)(null), i = (0, en.useRef)(null), c = l.filter(Boolean), f = (o) => o?.getAttribute("aria-expanded") === "true";
  return (0, en.useLayoutEffect)(() => {
    let o = i.current, d = u.current;
    i.current = d, f(d) ? nr(d) : !d && f(o) && nr(document);
  }), (0, en.useEffect)(() => () => {
    let o = i.current;
    f(o) && queueMicrotask(() => nr(document));
  }, []), c.length ? /* @__PURE__ */ (0, st.jsxs)(st.Fragment, { children: [
    /* @__PURE__ */ (0, st.jsx)("button", { ref: u, type: "button", className: e, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: a }),
    /* @__PURE__ */ (0, st.jsx)(rg, { items: c })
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
function cr({ title: t, className: l, children: e }) {
  return /* @__PURE__ */ (0, Cl.jsxs)("div", { className: nt("empty", l), children: [
    /* @__PURE__ */ (0, Cl.jsx)("h2", { children: t }),
    e
  ] });
}
function fr({ count: t, said: l = `${t} picked`, onClear: e, children: a }) {
  return /* @__PURE__ */ (0, Cl.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, Cl.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, Cl.jsx)("span", { className: "said", role: "status", children: t ? l : "" }),
    /* @__PURE__ */ (0, Cl.jsxs)("div", { className: "acts", children: [
      a,
      e && /* @__PURE__ */ (0, Cl.jsx)("button", { type: "button", className: "link", onClick: e, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var mg = A(x(), 1);

// design/react/kit/steps.jsx
var or = A(x(), 1);

// screens/shell.jsx
var ou = A(x(), 1), ra = /* @__PURE__ */ (0, ou.jsx)("div", { className: "side", "aria-hidden": "true" }), cu = /* @__PURE__ */ (0, ou.jsx)("span", {}), nn = () => matchMedia("(max-width: 899px)").matches, ma = (t) => t.down && /* @__PURE__ */ (0, ou.jsxs)(Oi, { children: [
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
var Q = A(x(), 1), va = { kept: 0, undone: 0 }, su = [], _e = null, _i = "#decided", sr = (t) => `${_i}/${encodeURIComponent(t)}`;
function hg() {
  va.kept = va.undone = su.length = 0, _e = null;
}
function vg({ context: t, at: l }) {
  let { now: e, kept: a } = t, n = t.down, u = e?.decided || [], i = u.find((s) => s.id === l.id);
  i && _e?.id !== i.id && (_e = { id: i.id, since: Date.now() }), l.id && e && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((s) => s.id === l.id) && location.hash === sr(l.id) && ha(t, _i);
  });
  let c = () => !n && (!_e || Ae.settled(_e.since, Date.now())), f = (s) => {
    s.repeat && (s.key === "Enter" || s.key === " ") && s.preventDefault();
  }, o = (s) => () => {
    c() && (_e && (_e.since = Date.now()), t.tell(s));
  }, d = (s) => fu(t, _i, sr(s)), y = (s, v) => o(async () => {
    let g = u.map((N) => N.id), z = g.indexOf(s[0].id);
    for (let N of s)
      await dr.post("look_over", { decided: N.id, how: v }), va[v] += 1, v === "kept" && su.push(N.id);
    if (!l.id || location.hash !== sr(l.id)) return;
    let U = new Set(s.map((N) => N.id)), _ = [...g.slice(z + 1), ...g.slice(0, z)].find((N) => !U.has(N));
    _ ? d(_) : ha(t, _i);
  }), m = o(async () => {
    let s = su[su.length - 1];
    await dr.post("look_over", { decided: s, how: "again" }), su.pop(), va.kept -= 1, d(s);
  }), h = (s, v, g, z) => /* @__PURE__ */ (0, Q.jsx)(C, { "data-f": s, variant: v, disabled: n, onKeyDown: f, onClick: z, children: g }), b = su.length > 0 && /* @__PURE__ */ (0, Q.jsx)(Ut, { "data-f": "oneBack", disabled: n, onKeyDown: f, onClick: m, children: "Back to the one before" }), w = u.filter((s) => !s.undoing), D = va.kept + va.undone, r = null;
  if (i) {
    let s = Ae.preview(e, i), v = a.projects.get(i.project)?.name || "", g = i.chat ? /* @__PURE__ */ (0, Q.jsx)("a", { className: "btn", href: Ae.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => jS(i.chat, Ae.aboutDecided(i.what, XS[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      c() && (_e && (_e.since = Date.now()), t.start(i.project, e.opens[i.stream] ? i.stream : void 0, { words: Ae.aboutDecided(i.what) }));
    });
    r = /* @__PURE__ */ (0, Q.jsxs)(
      ne,
      {
        title: i.what,
        onClose: () => ha(t, _i),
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
      kind: "ticket",
      banner: ma(t),
      opened: r,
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
          b
        ] })
      ]
    }
  );
}

// screens/health.jsx
var gg = A(Jt(), 1);
import { about as VS, facts as ZS, hundredths as pg, limitOf as KS, PARTS as Rf, roughly as rr, SAYS as bg, sizeOf as JS, WRONG_LIMIT as yg } from "../../health-rules.js";
import * as B from "../health.js";
import { say as $S } from "../../kit.js";
import { many as cn } from "../../rules.js";
var p = A(x(), 1), mr = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, hr = (t, l) => `#health/${encodeURIComponent(t)}${l ? `/${l}` : ""}`, ya = (t) => /* @__PURE__ */ (0, p.jsx)("p", { className: "muted", children: t }), Uf = (t) => /* @__PURE__ */ (0, p.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, p.jsx)(Fa, {}),
  " ",
  t
] });
function WS({ all: t }, l) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, p.jsx)(Pa, {}) } : t.says?.length ? { why: bg[t.says[0].what](t.says[0], t, B.took)[0], mark: /* @__PURE__ */ (0, p.jsx)(Pa, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${B.took(t.middle)} in the middle of the last ${cn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: l ? "ae isn't running." : "Working it out.", mark: l ? null : /* @__PURE__ */ (0, p.jsx)(Fa, {}) };
}
function FS({ all: t }) {
  let l = t && !t.wrong ? Object.values(t.share).reduce((a, n) => a + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !l) return { why: "Nothing merged here yet" };
  let e = pg(Rf.map(([a]) => t.share[a]), l);
  return { why: Rf.map(([, a], n) => [a, e[n]]).sort((a, n) => n[1] - a[1]).slice(0, 2).map(([a, n]) => `${a} ${n}%`).join(", ") };
}
function IS({ trees: t, clearing: l }) {
  if (l) return { why: `Clearing ${cn(l, "worktree")}.`, mark: /* @__PURE__ */ (0, p.jsx)(Fa, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, p.jsx)(Pa, {}) };
  let e = t.worktrees.filter((a) => !a.why).length;
  return { why: t.worktrees.length ? `${cn(t.worktrees.length, "worktree")}, ${e} can go` : "None" };
}
var PS = { tests: WS, time: FS, trees: IS }, du = 320, ru = 56, un = 5;
function t2({ runs: t, limit: l }) {
  let e = t.map((c) => c.seconds), a = Math.max(...e, l || 0) || 1, n = (du - 2 * un) / Math.max(1, t.length - 1), u = (c) => (un + (t.length > 1 ? c * n : du - 2 * un)).toFixed(1), i = (c) => (ru - un - c / a * (ru - 2 * un)).toFixed(1);
  return /* @__PURE__ */ (0, p.jsxs)("svg", { className: "spark", viewBox: `0 0 ${du} ${ru}`, role: "img", "aria-label": `${cn(t.length, "run")}, from ${B.took(Math.min(...e))} to ${B.took(Math.max(...e))}. The last took ${B.took(e.at(-1))}.`, children: [
    /* @__PURE__ */ (0, p.jsx)("line", { className: "floor", x1: "0", x2: du, y1: ru - un, y2: ru - un }),
    l > 0 && /* @__PURE__ */ (0, p.jsx)("line", { className: "limit", x1: "0", x2: du, y1: i(l), y2: i(l) }),
    /* @__PURE__ */ (0, p.jsx)("polyline", { points: e.map((c, f) => `${u(f)},${i(c)}`).join(" ") }),
    /* @__PURE__ */ (0, p.jsx)("circle", { cx: u(t.length - 1), cy: i(e.at(-1)), r: "4" }),
    e.map((c, f) => /* @__PURE__ */ (0, p.jsx)("rect", { className: "hit", x: (u(f) - n / 2).toFixed(1), y: "0", width: Math.min(n, du).toFixed(1), height: ru, children: /* @__PURE__ */ (0, p.jsx)("title", { children: `${B.took(c)}, run ${f + 1} of ${t.length}` }) }, f))
  ] });
}
function l2({ context: t, project: l, limit: e, typed: a }) {
  let n = a ?? (e || "");
  return /* @__PURE__ */ (0, p.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = KS(String(n).trim());
    i ? B.setLimit(l, i) : (B.ui.limitWrong = l, $S(yg), t.draw());
  }, children: [
    /* @__PURE__ */ (0, p.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, p.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      B.type(l, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, p.jsx)(C, { type: "submit", disabled: t.down, children: e ? "Change it" : "Set it" }),
    e > 0 && /* @__PURE__ */ (0, p.jsx)(C, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => B.setLimit(l, 0), children: "No limit" }),
    B.ui.limitWrong === l && /* @__PURE__ */ (0, p.jsx)("p", { className: "trouble", role: "alert", children: yg })
  ] });
}
function e2({ context: t, project: l, all: e, typed: a }) {
  let { runs: n, limit: u } = e, i = n.map((f) => f.seconds), c = B.ui.shownRuns === l;
  return /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
    e.says?.length > 0 && /* @__PURE__ */ (0, p.jsxs)("div", { className: "lp-says", children: [
      e.says.map((f) => {
        let [o, d] = bg[f.what](f, e, B.took);
        return /* @__PURE__ */ (0, p.jsxs)("p", { children: [
          /* @__PURE__ */ (0, p.jsx)("b", { children: o }),
          d
        ] }, f.what);
      }),
      /* @__PURE__ */ (0, p.jsx)(C, { "data-f": "askhealth", disabled: t.down, onClick: () => B.haveLookedInto(l, e), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
      /* @__PURE__ */ (0, p.jsxs)("p", { children: [
        /* @__PURE__ */ (0, p.jsx)("b", { children: B.took(e.middle) }),
        ` is the middle of the last ${cn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, p.jsx)("b", { children: B.took(e.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, p.jsx)(t2, { runs: n, limit: u }),
      ya(`First ${B.took(i[0])}, last ${B.took(i.at(-1))}, fastest ${B.took(Math.min(...i))}, slowest ${B.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${B.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, p.jsxs)("div", { children: [
        /* @__PURE__ */ (0, p.jsxs)(Ut, { muted: !0, "data-f": "eachrun", "aria-expanded": c, onClick: () => {
          B.ui.shownRuns = c ? "" : l, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, p.jsx)(Ia, {})
        ] }),
        c && /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
          ya("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, p.jsx)("ul", { className: "runs", children: [...i].reverse().map((f, o) => /* @__PURE__ */ (0, p.jsxs)("li", { children: [
            /* @__PURE__ */ (0, p.jsx)("span", { children: o ? `${o + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, p.jsx)("span", { children: B.took(f) })
          ] }, o)) })
        ] })
      ] })
    ] }) : ya("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, p.jsx)(l2, { context: t, project: l, limit: u, typed: a })
  ] });
}
function a2({ all: { share: t, pieces: l } }) {
  let e = Object.values(t).reduce((n, u) => n + u, 0);
  if (!l || !e) return ya("Nothing was merged here yet that ae kept all the times of.");
  let a = pg(Rf.map(([n]) => t[n]), e);
  return /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
    /* @__PURE__ */ (0, p.jsx)("p", { children: l > 1 ? `The last ${l} merged pieces of work, from proposed to merged. They took ${rr(e / l)} on average.` : `The one merged piece of work, from proposed to merged. It took ${rr(e)}.` }),
    /* @__PURE__ */ (0, p.jsx)("ul", { className: "shares", children: Rf.map(([n, u], i) => /* @__PURE__ */ (0, p.jsxs)("li", { children: [
      /* @__PURE__ */ (0, p.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, p.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, p.jsx)("i", { style: { width: `${t[n] / e * 100}%` } }) }),
      /* @__PURE__ */ (0, p.jsx)("span", { children: `${a[i]}%` }),
      /* @__PURE__ */ (0, p.jsx)("span", { className: "muted", children: rr(t[n] / l) })
    ] }, n)) }),
    ya("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function n2({ context: t, project: l, one: e, on: a, looking: n }) {
  let u = /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
    /* @__PURE__ */ (0, p.jsx)("small", { children: ZS(e) }),
    /* @__PURE__ */ (0, p.jsx)("small", { id: `about-${e.id}`, children: e.why || VS(e) })
  ] });
  return e.why ? /* @__PURE__ */ (0, p.jsxs)("li", { children: [
    /* @__PURE__ */ (0, p.jsx)("b", { children: e.name }),
    u
  ] }) : /* @__PURE__ */ (0, p.jsxs)("li", { children: [
    /* @__PURE__ */ (0, p.jsx)(
      da,
      {
        "data-f": `tree${e.id}`,
        "aria-describedby": `about-${e.id}`,
        checked: a.has(e.id),
        disabled: t.down || B.ui.sure === l || n,
        onChange: (i) => B.tick(l, e, i),
        children: /* @__PURE__ */ (0, p.jsx)("b", { children: e.name })
      }
    ),
    u
  ] });
}
function u2({ context: t, project: l, going: e }) {
  let a = e.length === 1, n = e.filter((c) => c.branch_goes), u = e.some((c) => c.origin_goes), i = n.length ? ` ${a ? "Its branch goes" : n.length < e.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, p.jsxs)(ce, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, p.jsxs)("p", { children: [
      /* @__PURE__ */ (0, p.jsx)("b", { children: `Delete ${a ? "this folder" : `these ${e.length} folders`} for good? ` }),
      `${e.map((c) => c.name).join(", ")}, with all that's in ${a ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, p.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, p.jsx)(C, { "data-f": "nevermind", onClick: () => {
        B.ui.sure = "", t.draw(), B.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, p.jsx)(C, { "data-f": "clearsure", disabled: t.down, onClick: () => B.clear(l, e.map((c) => c.id)), children: a ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function i2({ context: t, project: l, trees: e, looking: a, clearing: n, came: u, ticked: i }) {
  let c = u && /* @__PURE__ */ (0, p.jsx)("ul", { className: "bullets", children: u.map((r) => /* @__PURE__ */ (0, p.jsx)("li", { children: r }, r)) });
  if (n) return Uf(`Clearing ${cn(n, "worktree")}. ae looks at each again first.`);
  if (!e) return /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
    c,
    Uf("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let f = a ? Uf("Looking again.") : /* @__PURE__ */ (0, p.jsx)("p", { children: /* @__PURE__ */ (0, p.jsx)(Ut, { "data-f": "treesagain", disabled: t.down, onClick: () => B.lookAgain(l), children: "Look again" }) });
  if (e.wrong) return /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
    c,
    /* @__PURE__ */ (0, p.jsx)("p", { children: `They couldn't be looked at. ${e.wrong}` }),
    f
  ] });
  let { worktrees: o, problems: d } = e, y = o.filter((r) => !r.why), m = o.filter((r) => r.why), h = o.reduce((r, s) => r + s.size, 0), b = o.every((r) => r.whole), w = y.filter((r) => i.has(r.id)), D = (r) => /* @__PURE__ */ (0, p.jsx)(n2, { context: t, project: l, one: r, on: i, looking: a }, r.id);
  return /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
    c,
    /* @__PURE__ */ (0, p.jsx)("p", { children: o.length ? /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
      /* @__PURE__ */ (0, p.jsx)("b", { children: cn(o.length, "worktree") }),
      `, ${JS(h, b)}${b || h >= 1e6 ? " together" : ""}. ${y.length ? `${y.length} can go.` : "None can go now."}`
    ] }) : d.length ? "ae could look at none of them." : "There are none of this project in your projects folder." }),
    o.length + d.length > 0 && f,
    d.length > 0 && /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
      /* @__PURE__ */ (0, p.jsx)("h3", { className: "sub", children: "ae couldn't look at these" }),
      /* @__PURE__ */ (0, p.jsx)("ul", { className: "removable", children: d.map((r) => /* @__PURE__ */ (0, p.jsxs)("li", { children: [
        /* @__PURE__ */ (0, p.jsx)("b", { children: r.name }),
        /* @__PURE__ */ (0, p.jsx)("small", { children: r.why })
      ] }, r.name)) })
    ] }),
    y.length > 0 && /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
      /* @__PURE__ */ (0, p.jsx)("ul", { className: "removable", children: y.map(D) }),
      B.ui.sure === l && w.length ? /* @__PURE__ */ (0, p.jsx)(u2, { context: t, project: l, going: w }) : /* @__PURE__ */ (0, p.jsx)("p", { children: /* @__PURE__ */ (0, p.jsx)(C, { "data-f": "cleartrees", disabled: t.down || !w.length || a, onClick: () => {
        B.ui.sure = l, t.draw(), B.focus("nevermind");
      }, children: w.length ? `Clear the ${w.length} ticked` : "Nothing is ticked" }) }),
      ya("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    m.length > 0 && /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
      /* @__PURE__ */ (0, p.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, p.jsx)("ul", { className: "removable", children: m.map(D) })
    ] })
  ] });
}
function Sg({ context: t, at: l, back: e }) {
  let a = t.kept.projects.get(l.project), n = [...t.kept.projects.values()].filter((o) => B.withRepo(o) || o.id === l.project), u = a && mr[l.open] ? l.open : "";
  a && queueMicrotask(() => B.wanted(l.project, !0));
  let i = () => ha(t, hr(l.project));
  (0, gg.useEffect)(() => {
    u || document.querySelector(`#screens [data-row="${l.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [l.project, !!a]);
  let c = u && B.of(l.project), f = null;
  if (u) {
    let { all: o } = c, d = u === "trees" ? /* @__PURE__ */ (0, p.jsx)(i2, { context: t, project: l.project, ...c }) : t.down && (!o || o.wrong) ? ya("ae isn't running.") : o ? o.wrong ? /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
      /* @__PURE__ */ (0, p.jsx)("p", { children: `It couldn't be worked out. ${o.wrong}` }),
      /* @__PURE__ */ (0, p.jsx)(C, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => B.again(l.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, p.jsx)(e2, { context: t, project: l.project, all: o, typed: c.typed }) : /* @__PURE__ */ (0, p.jsx)(a2, { all: o }) : Uf("Working it out.");
    f = /* @__PURE__ */ (0, p.jsxs)(ne, { title: mr[u], aside: a.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, p.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      d
    ] }, `${l.project}/${u}`);
  }
  return /* @__PURE__ */ (0, p.jsxs)(
    ln,
    {
      name: "health",
      side: ra,
      bar: cu,
      kind: "ticket",
      banner: ma(t),
      opened: f,
      head: /* @__PURE__ */ (0, p.jsxs)(p.Fragment, { children: [
        /* @__PURE__ */ (0, p.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: e, children: "\u2039" }),
        /* @__PURE__ */ (0, p.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !a && t.ready && ya("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, p.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((o) => {
          let d = B.of(o.id);
          return /* @__PURE__ */ (0, p.jsx)(wi, { title: o.name, children: Object.entries(mr).map(([y, m]) => {
            let h = PS[y](d, t.down);
            return /* @__PURE__ */ (0, p.jsx)(
              ie,
              {
                id: `${o.id}/${y}`,
                name: m,
                why: h.why,
                tone: h.tone || "muted",
                mark: h.mark,
                "data-f": `health:${o.id}:${y}`,
                current: o.id === l.project && y === u,
                onOpen: () => fu(t, hr(l.project), hr(o.id, y))
              },
              y
            );
          }) }, o.id);
        })
      ]
    }
  );
}

// screens/new.jsx
import * as Eg from "../../api.js";
import { draft as Yl, drafts as Zt, say as zg } from "../../kit.js";
import { route as c2 } from "../chat-rules.js";
import { talk as f2 } from "../now-rules.js";
var L = A(x(), 1), Ci = "new", Hf = "new:where", Ai = "new:tries", mu = "new:for", vr = "new:mode", pa = {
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
}, o2 = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], xl = !1, ga = "", Di = !1, ba = "", Mi = "", yr = !1;
async function wg(t, l, e, a, n) {
  xl = !0, t.draw();
  let u = JSON.stringify(a), i = Zt[Ai]?.[u] || crypto.randomUUID();
  Yl(Ai, { ...Zt[Ai], [u]: i });
  let c, f = await t.tell(async () => {
    c = await Eg.post(l, { ...e, once: i }), t.merge({ conversations: [c] });
  });
  if (xl = !1, f) {
    let { [u]: o, ...d } = Zt[Ai] || {};
    Yl(Ai, Object.keys(d).length ? d : ""), n();
  }
  t.draw(), f && c2(location.hash).view === "new" && (location.hash = f2(c.id));
}
var Og = (t) => t.kept.projects.has(Zt[Hf]) ? Zt[Hf] : [...t.kept.projects.keys()][0] || "";
async function Tg(t) {
  let l = String(Zt[Ci] || "").trim(), e = Og(t);
  if (!(xl || !e)) {
    if (Mi = "words", Di = !l, Di) {
      t.draw(), zg("There's nothing in it yet."), gr();
      return;
    }
    Yl(Hf, e), await wg(t, "start_chat", { project: e, words: l }, [e, l], () => Yl(Ci, ""));
  }
}
async function Ng(t, l) {
  let e = String(Zt[pa[l].words] || "").trim() || pa[l].otherwise || "", a = t.kept.projects.has(Zt[mu]) ? Zt[mu] : "", n = l === "bug" && Zt[vr] || "prove";
  if (!xl) {
    if (Mi = l, ba = !a && "Choose a project." || !e && pa[l].none || "", ba) {
      t.draw(), zg(ba), document.getElementById(`new-${a ? "what" : "project"}-${l}`)?.focus();
      return;
    }
    await wg(t, "start_flow", { project: a, kind: l, words: e, mode: n }, l === "bug" ? [l, n, a, e] : [l, a, e], () => {
      Yl(pa[l].words, ""), Yl(mu, ""), ga = "";
    });
  }
}
function s2({ context: t, kind: l, told: e }) {
  let a = pa[l], n = Zt[vr] || "prove", u = t.kept.projects.has(Zt[mu]) ? Zt[mu] : "", i = (c, f, o) => /* @__PURE__ */ (0, L.jsx)(da, { radio: !0, name: "new-mode", value: c, hint: o, checked: n === c, disabled: xl, onChange: () => {
    Yl(vr, c), t.draw();
  }, children: f });
  return /* @__PURE__ */ (0, L.jsxs)("form", { className: "setup", onSubmit: (c) => {
    c.preventDefault(), Ng(t, l);
  }, children: [
    /* @__PURE__ */ (0, L.jsx)("label", { htmlFor: `new-project-${l}`, children: "Project" }),
    /* @__PURE__ */ (0, L.jsxs)("select", { className: "field", id: `new-project-${l}`, value: u, disabled: xl, onChange: (c) => {
      Yl(mu, c.target.value), ba = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, L.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((c) => /* @__PURE__ */ (0, L.jsx)("option", { value: c.id, children: c.name }, c.id))
    ] }),
    /* @__PURE__ */ (0, L.jsx)("label", { htmlFor: `new-what-${l}`, children: a.ask }),
    /* @__PURE__ */ (0, L.jsx)(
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
          c.key !== "Enter" || c.shiftKey || c.nativeEvent?.isComposing || nn() || (c.preventDefault(), c.repeat || Ng(t, l));
        }
      }
    ),
    l === "bug" && /* @__PURE__ */ (0, L.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, L.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, L.jsx)("p", { className: "muted", children: `Steps: ${a.steps}.` }),
    e && /* @__PURE__ */ (0, L.jsx)("p", { className: "trouble", role: "alert", children: e }),
    /* @__PURE__ */ (0, L.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, L.jsx)(C, { type: "submit", variant: "go", "aria-disabled": xl, children: "Start" }) })
  ] });
}
function _g({ context: t }) {
  let l = [...t.kept.projects.values()], e = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), a = !!ga && Mi === ga, n = Di && "There's nothing in it yet." || (a ? "" : e), u = /* @__PURE__ */ (0, L.jsx)(ne, { title: "Flows", children: o2.map(([i, c]) => /* @__PURE__ */ (0, L.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, L.jsx)("h2", { children: i }),
    /* @__PURE__ */ (0, L.jsx)("div", { children: c.length ? c.map(([f, o, d]) => /* @__PURE__ */ (0, L.jsxs)("div", { children: [
      /* @__PURE__ */ (0, L.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${f}`,
          disabled: !(f in pa) || !l.length,
          "aria-expanded": f in pa ? ga === f : void 0,
          onClick: () => {
            ga = ga === f ? "" : f, ba = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, L.jsxs)("b", { children: [
              o,
              !(f in pa) && /* @__PURE__ */ (0, L.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, L.jsx)("span", { children: d })
          ]
        }
      ),
      ga === f && /* @__PURE__ */ (0, L.jsx)(s2, { context: t, kind: f, told: Mi === f ? ba || (a ? e : "") : "" })
    ] }, f)) : /* @__PURE__ */ (0, L.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, i)) });
  return /* @__PURE__ */ (0, L.jsxs)(
    ar,
    {
      name: "new",
      side: ra,
      title: "New",
      size: "half",
      banner: ma(t),
      pane: u,
      paneNames: ["Say it", "Pick a flow"],
      onPane: yr,
      onTurn: (i) => {
        yr = i, t.draw();
      },
      below: t.now && (l.length > 0 ? (
        // The box says nothing of an empty send, so that's heard here.
        /* @__PURE__ */ (0, L.jsx)("div", { onSubmit: () => {
          String(Zt[Ci] || "").trim() || Tg(t);
        }, children: /* @__PURE__ */ (0, L.jsx)(
          Wd,
          {
            label: "Or say it in your own words",
            placeholder: "the app loses my timer when i go to the next step",
            value: Zt[Ci] || "",
            disabled: xl,
            onChange: (i) => {
              xl || (Yl(Ci, i), Di = !1, t.draw());
            },
            onSend: () => Tg(t),
            to: /* @__PURE__ */ (0, L.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: Og(t), disabled: xl, onChange: (i) => {
              Yl(Hf, i.target.value), t.draw();
            }, children: l.map((i) => /* @__PURE__ */ (0, L.jsx)("option", { value: i.id, children: i.name }, i.id)) })
          }
        ) })
      ) : /* @__PURE__ */ (0, L.jsxs)("div", { className: "empty", children: [
        /* @__PURE__ */ (0, L.jsx)("p", { children: "A chat needs a project. Add one first." }),
        /* @__PURE__ */ (0, L.jsx)(C, { onClick: () => t.newProject(), children: "New project" })
      ] })),
      children: [
        /* @__PURE__ */ (0, L.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, L.jsx)("p", { className: "trouble", children: e }),
        /* @__PURE__ */ (0, L.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, L.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        n && /* @__PURE__ */ (0, L.jsx)("p", { className: "trouble", role: "alert", children: n })
      ]
    }
  );
}
function Ag() {
  ga = "", Di = !1, yr = !1, ba = Mi = "";
}
var gr = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var Wg = A(Jt(), 1);
import { talk as M2 } from "../lead-chat.js";
import * as Ea from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as T2 } from "../design.js";
import { clock as N2 } from "../../kit.js";
import { talk as xg } from "../lead-chat.js";
import { talk as Yg } from "../now-rules.js";
import * as yt from "../live-rules.js";

// screens/plan/store.js
var zr = {};
c1(zr, {
  address: () => hu,
  answer: () => Tt,
  ctx: () => At,
  draw: () => G,
  everyList: () => Ui,
  forget: () => Sr,
  jot: () => Nr,
  jotted: () => Er,
  listOf: () => gu,
  move: () => dt,
  on: () => pl,
  pause: () => vu,
  pick: () => xf,
  send: () => ut,
  show: () => Tr,
  shut: () => Ce,
  stale: () => Ta,
  step: () => Ri,
  targets: () => fe,
  toggle: () => fn,
  ui: () => E,
  where: () => yu
});
import * as Sa from "../../api.js";
import { say as r2 } from "../../kit.js";
var m2 = 3e4, h2 = 3e3, kl = /* @__PURE__ */ new Map(), br = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = br(), qf = /* @__PURE__ */ new Map(), pl = "", At = null, pr = !1, Bi = 0, G = () => At.draw(), Tt = () => kl.get(pl)?.answer || null, hu = (t, l) => `#plan/${encodeURIComponent(t)}${l ? `/${encodeURIComponent(l)}` : ""}`;
async function v2(t) {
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
function Sr() {
  E = br(), pl = "", clearTimeout(Bi), Bi = 0;
}
function Tr(t, l, e = "") {
  At = t, l !== pl && (E = br(), pl = l), e !== E.open && (E.open = e, E.edit = null);
  let a = kl.get(l);
  !At.down && At.ready && (!a || Date.now() - a.asked >= m2) && v2(l);
  let n = Tt(), u = (i) => i === "looking" || i === "planning";
  !Bi && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (Bi = setTimeout(() => {
    Bi = 0, Ta(l), G();
  }, h2));
}
function fn(t) {
  E.open === t ? Ce() : fu(At, hu(pl), hu(pl, t));
}
var Ce = () => ha(At, hu(pl));
function Nr(t) {
  return qf.has(t) || qf.set(t, { title: "", label: "" }), qf.get(t);
}
var Er = (t) => qf.set(t, { title: "", label: "" });
async function ut(t, l) {
  if (pr) return !1;
  pr = !0;
  let e = pl, a = !1;
  try {
    let n = await Sa.post(t, { project: e, ...l });
    kl.set(e, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? l.to : "" }, a = !0;
  } catch (n) {
    E.receipt = { words: n instanceof Sa.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? l.press : "" }, Ta(e);
  }
  return pr = !1, r2(E.receipt.words), G(), a;
}
async function dt(t, l, e = {}) {
  await ut("live_move", { tickets: t, to: l, ...e }) && (E.picked.clear(), E.open ? Ce() : G());
}
var vu = async (t, l) => {
  try {
    await Sa.post(l ? "resume" : "pause", t);
  } catch (e) {
    E.receipt = { words: e.message, bad: !0 };
  }
  Ta(pl), G();
}, Cg = () => Tt().running || [], Ui = () => [...Cg().map((t) => [t.id, t.tickets]), ...Tt().builds.map((t) => [t.id, t.tickets]), ["backlog", Tt().backlog]], fe = () => [...Cg(), ...Tt().builds], yu = (t) => Ui().find(([, l]) => l.some((e) => e.id === t))?.[0], gu = (t) => Ui().find(([l]) => l === t)?.[1] || [];
function Ri(t, l) {
  let e = yu(t), a = gu(e), n = a.findIndex((c) => c.id === t), u = n + l;
  if (u < 0 || u >= a.length) return;
  let i = a[l < 0 ? u : u + 1]?.id;
  dt([t], e, i ? { before: i } : {});
}
function xf(t, l) {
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
}, ...u }), wr = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as De from "../live-rules.js";
var M = A(x(), 1), y2 = (t) => (l) => {
  l.dataTransfer.setData("text/plain", `ticket:${t}`), l.dataTransfer.effectAllowed = "move";
}, _r = (t) => {
  let [l, e] = String(t.dataTransfer.getData("text/plain")).split(":");
  return l === "ticket" ? e : "";
}, Or = (t, l) => t.currentTarget.parentNode.classList[l ? "add" : "remove"]("drop-here"), Dg = (t) => ({ picked: E.picked.has(t.id), onPick: (l) => xf(t.id, l), pickLabel: `Select ${t.title}` });
function Mg({ t, list: l }) {
  let e = l === "backlog" ? null : Tt().builds.find((u) => u.id === l), a = [...fe().map((u) => [u.name, () => dt([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => dt([t.id], "new"), `add:${t.id}:new`]], n = !e && !E.selecting && !t.minutes && (fe().length ? Na(`add:${t.id}`, `Add ${t.title} to a build`, a, "Add to\u2026") : /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `start:${t.id}`, onClick: () => dt([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, M.jsx)(
    ie,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, M.jsx)(oa, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [De.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? De.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && Dg(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? xf(t.id, !E.picked.has(t.id)) : fn(t.id);
      },
      draggable: !0,
      onDragStart: y2(t.id),
      onDragOver: (u) => {
        u.preventDefault(), Or(u, !0);
      },
      onDragLeave: (u) => Or(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), Or(u, !1);
        let i = _r(u);
        i && i !== t.id && dt([i], l, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), Ri(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var g2 = { merged: /* @__PURE__ */ (0, M.jsx)(oa, { state: "done" }), building: /* @__PURE__ */ (0, M.jsx)(Fa, {}), held: /* @__PURE__ */ (0, M.jsx)(Pa, {}) };
function Bg({ t, b: l }) {
  return /* @__PURE__ */ (0, M.jsx)(
    ie,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, M.jsx)(oa, { state: "paused" }) : g2[t.state] || /* @__PURE__ */ (0, M.jsx)(oa, { state: "todo" }),
      why: [De.state(t, l), De.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && fn(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && Dg(t),
      current: E.open === t.id,
      onOpen: () => fn(t.id)
    }
  );
}
var Ug = ({ t }) => !t.tried && /* @__PURE__ */ (0, M.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `right:${t.id}`, onClick: () => ut("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `wrong:${t.id}`, onClick: () => ut("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), Rg = (t) => (l, e, a) => () => {
  E.edit = { ticket: t.id, mode: l, name: e, text: a, was: { title: t.title, text: t.text } }, G();
}, Hg = (t) => Object.entries(De.LABELS).filter(([l]) => l !== t.type).map(([l, e]) => [`Label: ${e}`, () => ut("live_edit", { ticket: t.id, label: l }), `lb:${l}`]);
function p2(t, l, e) {
  let a = gu(l), n = a.findIndex((d) => d.id === t.id), u = e ? a.slice(n).map((d) => d.id) : [], i = fe().filter((d) => d.id !== l), c = e && Tt().builds.at(-1) === e, f = [
    ...i.map((d) => [d.name, () => dt([t.id], d.id), `to:${d.id}`]),
    e && c && a.length > 1 && ["A follow-up build", () => dt([t.id], "new", { after: l }), "tonext"],
    !e && ["A new build", () => dt([t.id], "new"), "tonew"],
    e && ["Backlog", () => dt([t.id], "backlog", { top: !0 }), "toback"]
  ], o = Rg(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => dt([t.id], l, { top: !0 }), "top"],
      n > 0 && ["Move up", () => Ri(t.id, -1), "up"],
      n < a.length - 1 && ["Move down", () => Ri(t.id, 1), "down"],
      ["Split in two", o("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      e && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => dt(u, "new", { after: l }), "here"],
      ...Hg(t),
      ["Drop", () => ut("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `editw:${t.id}`, onClick: o("edit", t.title, t.text), children: "Edit" }),
      Na(`v:${t.id}`, `Move ${t.title}`, f, e ? "Move" : "Add to")
    ] })
  };
}
function b2(t, l) {
  let e = Rg(t), a = t.held && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
      a,
      /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, M.jsx)(Ug, { t }) };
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
      ...Hg(t),
      ["Drop", () => ut("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `editw:${t.id}`, onClick: e("edit", t.title, t.text), children: "Edit" }),
      Na(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function Ar(t) {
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
function qg({ found: t, project: l, talk: e }) {
  let { t: a, running: n, build: u, key: i, finished: c } = t, f = E.edit?.ticket === a.id, o = c ? { words: /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: De.state({ ...a, state: "merged" }, c) }), more: [], acts: a.tried ? null : /* @__PURE__ */ (0, M.jsx)(Ug, { t: a }) } : n ? b2(a, n) : p2(a, i, u);
  return /* @__PURE__ */ (0, M.jsx)(
    ne,
    {
      title: a.title,
      onClose: Ce,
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
        f ? /* @__PURE__ */ (0, M.jsx)(S2, { t: a }) : /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
          /* @__PURE__ */ (0, M.jsx)("p", { children: a.text || "No words yet." }),
          o.words
        ] })
      ] })
    }
  );
}
function S2({ t }) {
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
function Cr({ tickets: t, list: l, none: e }) {
  return /* @__PURE__ */ (0, T.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      onDragOver: (a) => a.preventDefault(),
      onDrop: (a) => {
        a.preventDefault();
        let n = _r(a);
        n && dt([n], l);
      },
      children: t.length ? t.map((a) => /* @__PURE__ */ (0, T.jsx)(Mg, { t: a, list: l }, a.id)) : /* @__PURE__ */ (0, T.jsx)("li", { className: "muted", children: e })
    }
  );
}
var Hi = () => {
  E.panel = null, G();
}, kg = (t) => /* @__PURE__ */ (0, T.jsx)(C, { "data-f": t, variant: "quiet", onClick: Hi, children: "Keep it as it is" }), Lg = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([l, e]) => /* @__PURE__ */ (0, T.jsx)(da, { radio: !0, name: "lp-to", "data-f": `to:${l}`, checked: E.panel.to === l, onChange: () => {
  E.panel.to = l, G();
}, children: e }, l));
function E2({ b: t }) {
  let l = E.panel, e = yt.plural(t.tickets.length);
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: `Nothing has merged. ${e} not started.` }),
    /* @__PURE__ */ (0, T.jsxs)("div", { children: [
      /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: `What's left, ${e}, goes` }),
      Lg("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await ut("live_cancel", { build: t.id, to: l.to }) && Hi();
      }, children: "Cancel the build" }),
      kg("keepit")
    ] })
  ] });
}
function z2({ b: t }) {
  let l = E.panel, e = (i) => t.tickets.filter((c) => c.state === i).length, a = e("merged"), n = e("building"), u = t.tickets.length - a - n;
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: a ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: [a ? `${yt.plural(a)} merged, and stay merged.` : "Nothing has merged.", n ? `${yt.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${yt.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, T.jsxs)("div", { children: [
      /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: `What's left, ${yt.plural(n + u)}, goes` }),
      Lg(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await ut("live_finish", { build: t.id, to: l.to }) && Hi();
      }, children: a ? "Finish here" : "Cancel the build" }),
      kg("keepit")
    ] })
  ] });
}
function w2({ b: t }) {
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
function Gg({ b: t }) {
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
function jg(t, l) {
  let e = !l && !Tt().running?.length, a = () => ut("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `start:${t.id}`, variant: e ? "needs" : void 0, onClick: () => ut("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `review:${t.id}`, variant: "go", onClick: a, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `plan:${t.id}`, variant: "needs", onClick: a, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `retry:${t.id}`, onClick: a, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", G(), wr(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function Xg({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, T.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (l) => {
    l.preventDefault();
    let e = E.words.trim();
    if (!e) {
      wr(`reply:${t.id}`)?.focus();
      return;
    }
    await ut("live_answer", { build: t.id, words: e }) && (E.answering = null, E.words = "", G());
  }, children: [
    /* @__PURE__ */ (0, T.jsx)(oe, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var Qg = (t) => () => {
  let l = At.kept.design_sets.get(t.design.set);
  l && T2(l, t.design.key);
}, Vg = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], O2 = (t, l) => /* @__PURE__ */ (0, T.jsx)(Ut, { "data-f": l, onClick: () => {
  location.hash = Yg(t);
}, children: "Open its chat" }), _2 = "The design is being changed. This build waits for your sign-off.", Zg = (t) => t.redesign && /* @__PURE__ */ (0, T.jsxs)("p", { className: "muted", children: [
  _2,
  " ",
  O2(t.design_chat, `signat:${t.id}`)
] });
function Kg({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let l = fe().filter((e) => e.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: yt.redesign(l) }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `redo:${t.id}`, onClick: async () => {
        await ut("live_redesign", { build: t.id }) && Hi();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: Hi, children: "Keep the design" })
    ] })
  ] });
}
function A2({ b: t }) {
  if (!t.gone?.length) return null;
  let l = yt.without(t), e = t.gone.length === 1 && Tt().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((c) => c.id === t.gone[0].id)), a = async (u) => {
    await ut("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, G());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, T.jsx)(sa, {}),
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
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => xg(pl, At), children: "Talk about it" })
    ] })
  ] });
}
function C2({ b: t }) {
  if (!t.ask) return null;
  let l = t.tickets.filter((a) => a.state === "held"), e = Tt().builds[0];
  return /* @__PURE__ */ (0, T.jsxs)(ce, { children: [
    /* @__PURE__ */ (0, T.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, T.jsx)(sa, {}),
      " ",
      `${t.name} takes ${yt.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, T.jsx)("p", { children: `${yt.plural(l.length)} more than you agreed to: ${l.map((a) => a.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => ut("live_keep", { build: t.id }), children: `Keep, about ${yt.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `putnext:${t.id}`, onClick: () => dt(l.map((a) => a.id), e ? e.id : "new", e ? { top: !0 } : { after: t.id }), children: e ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => xg(pl, At), children: "Talk about it" })
    ] })
  ] });
}
var D2 = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, T.jsx)(sa, {});
function Jg({ b: t, index: l }) {
  let e = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, T.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "section-head", children: [
      !e && /* @__PURE__ */ (0, T.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, T.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, T.jsx)(D2, { b: t }),
        " ",
        yt.status(t, l, N2)
      ] }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, T.jsx)(Ut, { "data-f": `design:${t.id}`, onClick: Qg(t), children: "Design" }),
        !t.redesign && jg(t, l),
        Na(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          Vg(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    e ? /* @__PURE__ */ (0, T.jsx)(w2, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: yt.reason(t) }),
    Zg(t),
    /* @__PURE__ */ (0, T.jsx)(Xg, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(Kg, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, T.jsx)(E2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(Cr, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, T.jsx)(Gg, { b: t })
  ] });
}
var Dr = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `review:${t.id}`, variant: "go", onClick: () => ut("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function $g({ b: t }) {
  let l = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, e = t.tickets.some((a) => a.state === "merged");
  return /* @__PURE__ */ (0, T.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, T.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, T.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, T.jsx)("span", { className: "lp-count", children: yt.running(t) }),
      /* @__PURE__ */ (0, T.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `restart:${t.id}`, onClick: () => ut("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        Dr(t) || ["question", "plan", "failed"].includes(l.look) && jg(l, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, T.jsx)(C, { "data-f": `pause:${t.id}`, onClick: () => vu({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        Na(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => vu({ stream: t.stream }, t.paused), `pause:${t.id}`],
          At.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = Yg(At.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", Qg(t), `open:${t.id}`],
          Vg(t),
          [e ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    l.why && /* @__PURE__ */ (0, T.jsx)("p", { className: "lp-outcome", children: yt.reason(l) }),
    Zg(t),
    /* @__PURE__ */ (0, T.jsx)(Xg, { b: l }),
    /* @__PURE__ */ (0, T.jsx)(Kg, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, T.jsx)(z2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)(A2, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, T.jsx)(C2, { b: t }),
    /* @__PURE__ */ (0, T.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((a) => /* @__PURE__ */ (0, T.jsx)(Bg, { t: a, b: t }, a.id)) }),
    /* @__PURE__ */ (0, T.jsx)(Gg, { b: t })
  ] });
}

// screens/plan/screen.jsx
var O = A(x(), 1);
function B2({ project: t }) {
  let l = (0, Wg.useReducer)((a) => a + 1, 0)[1], e = Nr(t);
  return /* @__PURE__ */ (0, O.jsxs)("form", { className: "lp-adder", onSubmit: async (a) => {
    a.preventDefault();
    let n = e.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await ut("live_add", { title: n, ...e.label && { label: e.label } }) && (Er(t), G());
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
function U2() {
  let t = Tt()?.builds ? Ui().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], l = t.map((n) => n.id), e = l.length ? yu(l[0]) : "", a = !e || e === "backlog" ? [] : gu(e).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, O.jsx)(fr, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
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
function R2({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, O.jsx)("section", { className: "group", children: t.map((l) => /* @__PURE__ */ (0, O.jsxs)("div", { "data-build": l.id, children: [
    /* @__PURE__ */ (0, O.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${l.id}`, "aria-expanded": E.shown === l.id, onClick: () => {
      E.shown = E.shown === l.id ? "" : l.id, G();
    }, children: `${l.name}, finished. ${l.note}` }),
    E.shown === l.id && /* @__PURE__ */ (0, O.jsx)("ul", { children: l.tickets.map((e) => /* @__PURE__ */ (0, O.jsx)(ie, { id: e.id, name: e.title, "data-f": `t:${e.id}`, mark: /* @__PURE__ */ (0, O.jsx)(oa, { state: "done" }), why: Ea.state({ ...e, state: "merged" }, l), tone: "muted", current: E.open === e.id, onOpen: () => fn(e.id) }, e.id)) })
  ] }, l.id)) }) : null;
}
function H2() {
  let t = Tt(), l = t.running || [], e = t.finished || [];
  return !t.builds.length && !l.length && !t.backlog.length && !t.dropped.length && !e.length ? /* @__PURE__ */ (0, O.jsx)(cr, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
    l.map((a) => /* @__PURE__ */ (0, O.jsx)($g, { b: a }, `running-${a.id}`)),
    t.builds.map((a, n) => /* @__PURE__ */ (0, O.jsx)(Jg, { b: a, index: n }, `build-${a.id}`)),
    /* @__PURE__ */ (0, O.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, O.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, O.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, O.jsx)("span", { className: "lp-count", children: `${Ea.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, O.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, O.jsx)(Cr, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, O.jsx)(R2, { done: e }, "finished"),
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
function q2() {
  let t = Tt(), l = Ea.waiting(t.builds, t.running || []);
  return l.length ? /* @__PURE__ */ (0, O.jsxs)(C, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % l.length, G(), document.getElementById("screens")?.querySelector(`[data-build="${l[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, O.jsx)(sa, {}),
    ` ${l.length} ${l.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function x2({ project: t, name: l, needs: e }) {
  if (!nn()) return /* @__PURE__ */ (0, O.jsx)("h1", { children: l });
  let a = [...At.kept.projects.values()].map((n) => ({
    label: n.name,
    href: hu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    tail: e(n.id) ? "needs you" : void 0
  }));
  return /* @__PURE__ */ (0, O.jsx)("h1", { children: /* @__PURE__ */ (0, O.jsxs)(an, { label: `Project: ${l}`, items: a, className: "lp-pick", "data-f": "pick", children: [
    l,
    /* @__PURE__ */ (0, O.jsx)(Ia, {})
  ] }) });
}
function Fg({ project: t, needs: l }) {
  let e = At.kept.projects.get(t)?.name || "", a = Tt(), n = E.receipt, u = !!a?.builds, i = () => M2(t, At), c = u && E.open ? Ar(E.open) : null;
  return u && E.open && !c && queueMicrotask(() => {
    E.open && Tt()?.builds && !Ar(E.open) && Ce();
  }), /* @__PURE__ */ (0, O.jsxs)(
    ln,
    {
      name: `plan:${t}`,
      side: ra,
      bar: cu,
      kind: "ticket",
      head: /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
        /* @__PURE__ */ (0, O.jsx)(x2, { project: t, name: e, needs: l }),
        /* @__PURE__ */ (0, O.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, O.jsx)("span", { className: "spacer" }),
        u && (a.builds.length > 0 || a.backlog.length > 0) && /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), G();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, O.jsx)(q2, {}),
        /* @__PURE__ */ (0, O.jsx)(C, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: nn() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (At.down || n) && /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
        ma(At),
        n && /* @__PURE__ */ (0, O.jsxs)(Oi, { action: n.press ? /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "undo", onClick: () => ut("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, O.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, O.jsx)("span", { children: n.words }),
          n.joined && Dr(a?.running?.find((f) => f.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, O.jsx)(U2, {}),
      opened: c ? /* @__PURE__ */ (0, O.jsx)(qg, { found: c, project: e, talk: i }, c.t.id) : null,
      children: [
        a?.problem && /* @__PURE__ */ (0, O.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, O.jsxs)("span", { children: [
          a.problem,
          " ",
          /* @__PURE__ */ (0, O.jsx)(Ut, { "data-f": "again", onClick: () => {
            Ta(t), G();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, O.jsxs)(O.Fragment, { children: [
          /* @__PURE__ */ (0, O.jsx)(B2, { project: t }),
          /* @__PURE__ */ (0, O.jsx)(H2, {})
        ] }) : !a && /* @__PURE__ */ (0, O.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/index.jsx
var Su = A(x(), 1), Y2 = ["decided", "health", "new", "plan"], t3 = gr, l3 = Ta, bu = null, Yf = null, qi = "";
function e3(t, l, e) {
  let a = Y2.includes(l.view) ? l.view : "";
  if (bu || (bu = document.getElementById("screens")), a !== qi && (qi === "plan" && (Sr(), document.body.classList.remove("selecting")), qi === "decided" && hg(), qi === "new" && Ag(), qi = a), bu.hidden = !a, !a && !Yf) return;
  Yf || (Yf = (0, Pg.createRoot)(bu)), a === "plan" && Tr(t, l.project, l.open);
  let n = a && /* @__PURE__ */ (0, Su.jsx)("div", { className: "app", children: a === "plan" ? /* @__PURE__ */ (0, Su.jsx)(Fg, { project: l.project, needs: e.needs }) : a === "health" ? /* @__PURE__ */ (0, Su.jsx)(Sg, { context: t, at: l, back: e.back }) : a === "decided" ? /* @__PURE__ */ (0, Su.jsx)(vg, { context: t, at: l }) : /* @__PURE__ */ (0, Su.jsx)(_g, { context: t }) });
  globalThis.redraw.around(bu, () => (0, Ig.flushSync)(() => Yf.render(n || null)));
}
function a3(t, l) {
  let { ui: e } = zr;
  if (l.view === "plan") {
    if (e.edit || e.panel || e.picking || e.answering) e.edit = e.panel = e.picking = e.answering = null;
    else if (e.open) {
      Ce();
      return;
    } else if (e.picked.size) e.picked.clear();
    else return;
    t.draw();
    return;
  }
  bu?.querySelector(".pane .head .back")?.click?.();
}
export {
  Y2 as VIEWS,
  e3 as draw,
  a3 as escape,
  t3 as focusNew,
  l3 as stale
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
