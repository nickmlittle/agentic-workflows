var Z1 = Object.create;
var Rs = Object.defineProperty;
var $1 = Object.getOwnPropertyDescriptor;
var K1 = Object.getOwnPropertyNames;
var J1 = Object.getPrototypeOf, W1 = Object.prototype.hasOwnProperty;
var pa = (t, e) => () => {
  try {
    return e || t((e = { exports: {} }).exports, e), e.exports;
  } catch (a) {
    throw e = 0, a;
  }
}, F1 = (t, e) => {
  for (var a in e)
    Rs(t, a, { get: e[a], enumerable: !0 });
}, I1 = (t, e, a, l) => {
  if (e && typeof e == "object" || typeof e == "function")
    for (let n of K1(e))
      !W1.call(t, n) && n !== a && Rs(t, n, { get: () => e[n], enumerable: !(l = $1(e, n)) || l.enumerable });
  return t;
};
var k = (t, e, a) => (a = t != null ? Z1(J1(t)) : {}, I1(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  e || !t || !t.__esModule ? Rs(a, "default", { value: t, enumerable: !0 }) : a,
  t
));

// node_modules/react/cjs/react.production.js
var ah = pa((Q) => {
  "use strict";
  var xs = /* @__PURE__ */ Symbol.for("react.transitional.element"), P1 = /* @__PURE__ */ Symbol.for("react.portal"), tb = /* @__PURE__ */ Symbol.for("react.fragment"), eb = /* @__PURE__ */ Symbol.for("react.strict_mode"), ab = /* @__PURE__ */ Symbol.for("react.profiler"), lb = /* @__PURE__ */ Symbol.for("react.consumer"), nb = /* @__PURE__ */ Symbol.for("react.context"), ub = /* @__PURE__ */ Symbol.for("react.forward_ref"), ib = /* @__PURE__ */ Symbol.for("react.suspense"), ob = /* @__PURE__ */ Symbol.for("react.memo"), Km = /* @__PURE__ */ Symbol.for("react.lazy"), cb = /* @__PURE__ */ Symbol.for("react.activity"), sb = /* @__PURE__ */ Symbol.for("react.view_transition"), Xm = Symbol.iterator;
  function fb(t) {
    return t === null || typeof t != "object" ? null : (t = Xm && t[Xm] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var Jm = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, Wm = Object.assign, Fm = {};
  function Yn(t, e, a) {
    this.props = t, this.context = e, this.refs = Fm, this.updater = a || Jm;
  }
  Yn.prototype.isReactComponent = {};
  Yn.prototype.setState = function(t, e) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, e, "setState");
  };
  Yn.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function Im() {
  }
  Im.prototype = Yn.prototype;
  function qs(t, e, a) {
    this.props = t, this.context = e, this.refs = Fm, this.updater = a || Jm;
  }
  var Ls = qs.prototype = new Im();
  Ls.constructor = qs;
  Wm(Ls, Yn.prototype);
  Ls.isPureReactComponent = !0;
  var Vm = Array.isArray;
  function Hs() {
  }
  var St = { H: null, A: null, T: null, S: null }, Pm = Object.prototype.hasOwnProperty;
  function js(t, e, a) {
    var l = a.ref;
    return {
      $$typeof: xs,
      type: t,
      key: e,
      ref: l !== void 0 ? l : null,
      props: a
    };
  }
  function rb(t, e) {
    return js(t.type, e, t.props);
  }
  function Ys(t) {
    return typeof t == "object" && t !== null && t.$$typeof === xs;
  }
  function db(t) {
    var e = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(a) {
      return e[a];
    });
  }
  var Zm = /\/+/g;
  function Us(t, e) {
    return typeof t == "object" && t !== null && t.key != null ? db("" + t.key) : e.toString(36);
  }
  function mb(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(Hs, Hs) : (t.status = "pending", t.then(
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
  function jn(t, e, a, l, n) {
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
            case xs:
            case P1:
              i = !0;
              break;
            case Km:
              return i = t._init, jn(
                i(t._payload),
                e,
                a,
                l,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = l === "" ? "." + Us(t, 0) : l, Vm(n) ? (a = "", i != null && (a = i.replace(Zm, "$&/") + "/"), jn(n, e, a, "", function(s) {
        return s;
      })) : n != null && (Ys(n) && (n = rb(
        n,
        a + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          Zm,
          "$&/"
        ) + "/") + i
      )), e.push(n)), 1;
    i = 0;
    var o = l === "" ? "." : l + ":";
    if (Vm(t))
      for (var c = 0; c < t.length; c++)
        l = t[c], u = o + Us(l, c), i += jn(
          l,
          e,
          a,
          u,
          n
        );
    else if (c = fb(t), typeof c == "function")
      for (t = c.call(t), c = 0; !(l = t.next()).done; )
        l = l.value, u = o + Us(l, c++), i += jn(
          l,
          e,
          a,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return jn(
          mb(t),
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
  function So(t, e, a) {
    if (t == null) return t;
    var l = [], n = 0;
    return jn(t, l, "", "", function(u) {
      return e.call(a, u, n++);
    }), l;
  }
  function hb(t) {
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
  var $m = typeof reportError == "function" ? reportError : function(t) {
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
  function th(t) {
    var e = St.T, a = {};
    a.types = e !== null ? e.types : null, St.T = a;
    try {
      var l = t(), n = St.S;
      n !== null && n(a, l), typeof l == "object" && l !== null && typeof l.then == "function" && l.then(Hs, $m);
    } catch (u) {
      $m(u);
    } finally {
      e !== null && a.types !== null && (e.types = a.types), St.T = e;
    }
  }
  function eh(t) {
    var e = St.T;
    if (e !== null) {
      var a = e.types;
      a === null ? e.types = [t] : a.indexOf(t) === -1 && a.push(t);
    } else th(eh.bind(null, t));
  }
  var pb = {
    map: So,
    forEach: function(t, e, a) {
      So(
        t,
        function() {
          e.apply(this, arguments);
        },
        a
      );
    },
    count: function(t) {
      var e = 0;
      return So(t, function() {
        e++;
      }), e;
    },
    toArray: function(t) {
      return So(t, function(e) {
        return e;
      }) || [];
    },
    only: function(t) {
      if (!Ys(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  Q.Activity = cb;
  Q.Children = pb;
  Q.Component = Yn;
  Q.Fragment = tb;
  Q.Profiler = ab;
  Q.PureComponent = qs;
  Q.StrictMode = eb;
  Q.Suspense = ib;
  Q.ViewTransition = sb;
  Q.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = St;
  Q.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return St.H.useMemoCache(t);
    }
  };
  Q.addTransitionType = eh;
  Q.cache = function(t) {
    return function() {
      return t.apply(null, arguments);
    };
  };
  Q.cacheSignal = function() {
    return null;
  };
  Q.cloneElement = function(t, e, a) {
    if (t == null)
      throw Error(
        "The argument must be a React element, but you passed " + t + "."
      );
    var l = Wm({}, t.props), n = t.key;
    if (e != null)
      for (u in e.key !== void 0 && (n = "" + e.key), e)
        !Pm.call(e, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && e.ref === void 0 || (l[u] = e[u]);
    var u = arguments.length - 2;
    if (u === 1) l.children = a;
    else if (1 < u) {
      for (var i = Array(u), o = 0; o < u; o++)
        i[o] = arguments[o + 2];
      l.children = i;
    }
    return js(t.type, n, l);
  };
  Q.createContext = function(t) {
    return t = {
      $$typeof: nb,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: lb,
      _context: t
    }, t;
  };
  Q.createElement = function(t, e, a) {
    var l, n = {}, u = null;
    if (e != null)
      for (l in e.key !== void 0 && (u = "" + e.key), e)
        Pm.call(e, l) && l !== "key" && l !== "__self" && l !== "__source" && (n[l] = e[l]);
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
    return js(t, u, n);
  };
  Q.createRef = function() {
    return { current: null };
  };
  Q.forwardRef = function(t) {
    return { $$typeof: ub, render: t };
  };
  Q.isValidElement = Ys;
  Q.lazy = function(t) {
    return {
      $$typeof: Km,
      _payload: { _status: -1, _result: t },
      _init: hb
    };
  };
  Q.memo = function(t, e) {
    return {
      $$typeof: ob,
      type: t,
      compare: e === void 0 ? null : e
    };
  };
  Q.startTransition = th;
  Q.unstable_useCacheRefresh = function() {
    return St.H.useCacheRefresh();
  };
  Q.use = function(t) {
    return St.H.use(t);
  };
  Q.useActionState = function(t, e, a) {
    return St.H.useActionState(t, e, a);
  };
  Q.useCallback = function(t, e) {
    return St.H.useCallback(t, e);
  };
  Q.useContext = function(t) {
    return St.H.useContext(t);
  };
  Q.useDebugValue = function() {
  };
  Q.useDeferredValue = function(t, e) {
    return St.H.useDeferredValue(t, e);
  };
  Q.useEffect = function(t, e) {
    return St.H.useEffect(t, e);
  };
  Q.useEffectEvent = function(t) {
    return St.H.useEffectEvent(t);
  };
  Q.useId = function() {
    return St.H.useId();
  };
  Q.useImperativeHandle = function(t, e, a) {
    return St.H.useImperativeHandle(t, e, a);
  };
  Q.useInsertionEffect = function(t, e) {
    return St.H.useInsertionEffect(t, e);
  };
  Q.useLayoutEffect = function(t, e) {
    return St.H.useLayoutEffect(t, e);
  };
  Q.useMemo = function(t, e) {
    return St.H.useMemo(t, e);
  };
  Q.useOptimistic = function(t, e) {
    return St.H.useOptimistic(t, e);
  };
  Q.useReducer = function(t, e, a) {
    return St.H.useReducer(t, e, a);
  };
  Q.useRef = function(t) {
    return St.H.useRef(t);
  };
  Q.useState = function(t) {
    return St.H.useState(t);
  };
  Q.useSyncExternalStore = function(t, e, a) {
    return St.H.useSyncExternalStore(
      t,
      e,
      a
    );
  };
  Q.useTransition = function() {
    return St.H.useTransition();
  };
  Q.version = "19.3.1";
});

// node_modules/react/index.js
var Xt = pa((N2, lh) => {
  "use strict";
  lh.exports = ah();
});

// node_modules/react-dom/cjs/react-dom.production.js
var ih = pa((le) => {
  "use strict";
  var vb = Xt();
  function uh(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function ml() {
  }
  var fe = {
    d: {
      f: ml,
      r: function() {
        throw Error(uh(522));
      },
      D: ml,
      C: ml,
      L: ml,
      m: ml,
      X: ml,
      S: ml,
      M: ml
    },
    p: 0,
    findDOMNode: null
  }, gb = /* @__PURE__ */ Symbol.for("react.portal"), yb = /* @__PURE__ */ Symbol.for("react.recoverable"), nh = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function bb(t, e, a) {
    var l = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: gb,
      key: l == null ? null : l === nh ? nh : "" + l,
      children: t,
      containerInfo: e,
      implementation: a
    };
  }
  var Fu = vb.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function No(t, e) {
    if (t === "font") return "";
    if (typeof e == "string")
      return e === "use-credentials" ? e : "";
  }
  le.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = fe;
  le.browser = function(t) {
    return { $$typeof: yb, _reason: t };
  };
  le.createPortal = function(t, e) {
    var a = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!e || e.nodeType !== 1 && e.nodeType !== 9 && e.nodeType !== 11)
      throw Error(uh(299));
    return bb(t, e, null, a);
  };
  le.flushSync = function(t) {
    var e = Fu.T, a = fe.p;
    try {
      if (Fu.T = null, fe.p = 2, t) return t();
    } finally {
      Fu.T = e, fe.p = a, fe.d.f();
    }
  };
  le.preconnect = function(t, e) {
    typeof t == "string" && (e ? (e = e.crossOrigin, e = typeof e == "string" ? e === "use-credentials" ? e : "" : void 0) : e = null, fe.d.C(t, e));
  };
  le.prefetchDNS = function(t) {
    typeof t == "string" && fe.d.D(t);
  };
  le.preinit = function(t, e) {
    if (typeof t == "string" && e && typeof e.as == "string") {
      var a = e.as, l = No(a, e.crossOrigin), n = typeof e.integrity == "string" ? e.integrity : void 0, u = typeof e.fetchPriority == "string" ? e.fetchPriority : void 0;
      a === "style" ? fe.d.S(
        t,
        typeof e.precedence == "string" ? e.precedence : void 0,
        {
          crossOrigin: l,
          integrity: n,
          fetchPriority: u
        }
      ) : a === "script" && fe.d.X(t, {
        crossOrigin: l,
        integrity: n,
        fetchPriority: u,
        nonce: typeof e.nonce == "string" ? e.nonce : void 0
      });
    }
  };
  le.preinitModule = function(t, e) {
    if (typeof t == "string")
      if (typeof e == "object" && e !== null) {
        if (e.as == null || e.as === "script") {
          var a = No(
            e.as,
            e.crossOrigin
          );
          fe.d.M(t, {
            crossOrigin: a,
            integrity: typeof e.integrity == "string" ? e.integrity : void 0,
            nonce: typeof e.nonce == "string" ? e.nonce : void 0,
            fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
          });
        }
      } else e == null && fe.d.M(t);
  };
  le.preload = function(t, e) {
    if (typeof t == "string" && typeof e == "object" && e !== null && typeof e.as == "string") {
      var a = e.as, l = No(a, e.crossOrigin);
      fe.d.L(t, a, {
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
  le.preloadModule = function(t, e) {
    if (typeof t == "string")
      if (e) {
        var a = No(e.as, e.crossOrigin);
        fe.d.m(t, {
          as: typeof e.as == "string" && e.as !== "script" ? e.as : void 0,
          crossOrigin: a,
          integrity: typeof e.integrity == "string" ? e.integrity : void 0,
          nonce: typeof e.nonce == "string" ? e.nonce : void 0,
          fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
        });
      } else fe.d.m(t);
  };
  le.requestFormReset = function(t) {
    fe.d.r(t);
  };
  le.unstable_batchedUpdates = function(t, e) {
    return t(e);
  };
  le.useFormState = function(t, e, a) {
    return Fu.H.useFormState(t, e, a);
  };
  le.useFormStatus = function() {
    return Fu.H.useHostTransitionStatus();
  };
  le.version = "19.3.1";
});

// node_modules/react-dom/index.js
var wo = pa((T2, ch) => {
  "use strict";
  function oh() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(oh);
      } catch (t) {
        console.error(t);
      }
  }
  oh(), ch.exports = ih();
});

// node_modules/scheduler/cjs/scheduler.production.js
var yh = pa((_t) => {
  "use strict";
  function Qs(t, e) {
    var a = t.length;
    t.push(e);
    t: for (; 0 < a; ) {
      var l = a - 1 >>> 1, n = t[l];
      if (0 < To(n, e))
        t[l] = e, t[a] = n, a = l;
      else break t;
    }
  }
  function va(t) {
    return t.length === 0 ? null : t[0];
  }
  function zo(t) {
    if (t.length === 0) return null;
    var e = t[0], a = t.pop();
    if (a !== e) {
      t[0] = a;
      t: for (var l = 0, n = t.length, u = n >>> 1; l < u; ) {
        var i = 2 * (l + 1) - 1, o = t[i], c = i + 1, s = t[c];
        if (0 > To(o, a))
          c < n && 0 > To(s, o) ? (t[l] = s, t[c] = a, l = c) : (t[l] = o, t[i] = a, l = i);
        else if (c < n && 0 > To(s, a))
          t[l] = s, t[c] = a, l = c;
        else break t;
      }
    }
    return e;
  }
  function To(t, e) {
    var a = t.sortIndex - e.sortIndex;
    return a !== 0 ? a : t.id - e.id;
  }
  _t.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? (sh = performance, _t.unstable_now = function() {
    return sh.now();
  }) : (Gs = Date, fh = Gs.now(), _t.unstable_now = function() {
    return Gs.now() - fh;
  });
  var sh, Gs, fh, ja = [], hl = [], Sb = 1, Le = null, ne = 3, Xs = !1, Iu = !1, Pu = !1, Vs = !1, mh = typeof setTimeout == "function" ? setTimeout : null, hh = typeof clearTimeout == "function" ? clearTimeout : null, rh = typeof setImmediate < "u" ? setImmediate : null;
  function Eo(t) {
    for (var e = va(hl); e !== null; ) {
      if (e.callback === null) zo(hl);
      else if (e.startTime <= t)
        zo(hl), e.sortIndex = e.expirationTime, Qs(ja, e);
      else break;
      e = va(hl);
    }
  }
  function Zs(t) {
    if (Pu = !1, Eo(t), !Iu)
      if (va(ja) !== null)
        Iu = !0, Gn || (Gn = !0, ei());
      else {
        var e = va(hl);
        e !== null && $s(Zs, e.startTime - t);
      }
  }
  var Gn = !1, ti = -1, ph = 5, vh = -1;
  function gh() {
    return Vs ? !0 : !(_t.unstable_now() - vh < ph);
  }
  function dh() {
    if (Vs = !1, Gn) {
      var t = _t.unstable_now();
      vh = t;
      var e = !0;
      try {
        t: {
          Iu = !1, Pu && (Pu = !1, hh(ti), ti = -1), Xs = !0;
          var a = ne;
          try {
            e: {
              for (Eo(t), Le = va(ja); Le !== null && !(Le.expirationTime > t && gh()); ) {
                var l = Le.callback;
                if (typeof l == "function") {
                  Le.callback = null, ne = Le.priorityLevel;
                  var n = l(
                    Le.expirationTime <= t
                  );
                  if (t = _t.unstable_now(), typeof n == "function") {
                    Le.callback = n, Eo(t), e = !0;
                    break e;
                  }
                  Le === va(ja) && zo(ja), Eo(t);
                } else zo(ja);
                Le = va(ja);
              }
              if (Le !== null) e = !0;
              else {
                var u = va(hl);
                u !== null && $s(
                  Zs,
                  u.startTime - t
                ), e = !1;
              }
            }
            break t;
          } finally {
            Le = null, ne = a, Xs = !1;
          }
          e = void 0;
        }
      } finally {
        e ? ei() : Gn = !1;
      }
    }
  }
  var ei;
  typeof rh == "function" ? ei = function() {
    rh(dh);
  } : ei = function() {
    mh(dh, 0);
  };
  var E2, z2;
  function $s(t, e) {
    ti = mh(function() {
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
    ) : ph = 0 < t ? Math.floor(1e3 / t) : 5;
  };
  _t.unstable_getCurrentPriorityLevel = function() {
    return ne;
  };
  _t.unstable_next = function(t) {
    switch (ne) {
      case 1:
      case 2:
      case 3:
        var e = 3;
        break;
      default:
        e = ne;
    }
    var a = ne;
    ne = e;
    try {
      return t();
    } finally {
      ne = a;
    }
  };
  _t.unstable_requestPaint = function() {
    Vs = !0;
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
    var a = ne;
    ne = t;
    try {
      return e();
    } finally {
      ne = a;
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
      id: Sb++,
      callback: e,
      priorityLevel: t,
      startTime: a,
      expirationTime: n,
      sortIndex: -1
    }, a > l ? (t.sortIndex = a, Qs(hl, t), va(ja) === null && t === va(hl) && (Pu ? (hh(ti), ti = -1) : Pu = !0, $s(Zs, a - l))) : (t.sortIndex = n, Qs(ja, t), Iu || Xs || (Iu = !0, Gn || (Gn = !0, ei()))), t;
  };
  _t.unstable_shouldYield = gh;
  _t.unstable_wrapCallback = function(t) {
    var e = ne;
    return function() {
      var a = ne;
      ne = e;
      try {
        return t.apply(this, arguments);
      } finally {
        ne = a;
      }
    };
  };
});

// node_modules/scheduler/index.js
var Sh = pa((_2, bh) => {
  "use strict";
  bh.exports = yh();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var i0 = pa((is) => {
  "use strict";
  var Yt = Sh(), uv = Xt(), Nb = wo();
  function N(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function iv(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function Gi(t) {
    for (var e = t, a = e; a && !a.alternate; )
      e = a, (e.flags & 4098) !== 0 && (t = e.return), a = e.return;
    for (; e.return; ) e = e.return;
    return e.tag === 3 ? t : null;
  }
  function ov(t) {
    if (t.tag === 13) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function cv(t) {
    if (t.tag === 31) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Nh(t) {
    if (Gi(t) !== t)
      throw Error(N(188));
  }
  function wb(t) {
    var e = t.alternate;
    if (!e) {
      if (e = Gi(t), e === null) throw Error(N(188));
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
          if (u === a) return Nh(n), t;
          if (u === l) return Nh(n), e;
          u = u.sibling;
        }
        throw Error(N(188));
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
          if (!i) throw Error(N(189));
        }
      }
      if (a.alternate !== l) throw Error(N(190));
    }
    if (a.tag !== 3) throw Error(N(188));
    return a.stateNode.current === a ? t : e;
  }
  function sv(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t;
    for (t = t.child; t !== null; ) {
      if (e = sv(t), e !== null) return e;
      t = t.sibling;
    }
    return null;
  }
  function Ne(t, e, a, l, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && a(t, l, n, u) || (t.tag !== 22 || t.memoizedState === null) && (e || t.tag !== 5 && t.tag !== 27) && Ne(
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
  function zn(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function wh(t) {
    var e = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (e = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return e;
  }
  function fv(t) {
    var e = [null, null], a = zn(t);
    return a === null || rv(
      e,
      t,
      a.child,
      { foundSelf: !1 }
    ), e;
  }
  function rv(t, e, a, l) {
    for (; a !== null; ) {
      if (a === e) l.foundSelf = !0;
      else if (a.tag === 5 || a.tag === 27 || a.tag === 6) {
        if (l.foundSelf) return t[1] = a, !0;
        t[0] = a;
      } else if ((a.tag !== 22 || a.memoizedState === null) && rv(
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
  function jt(t) {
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
  var Jn = null, Of = null;
  function Tb(t, e, a) {
    return t === a ? !0 : t === e ? (Jn = t, !0) : !1;
  }
  function Eb(t, e, a) {
    return t === a ? (Of = t, !1) : t === e ? (Of !== null && (Jn = t), !0) : !1;
  }
  function Th(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function _f(t, e, a) {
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
  var vt = Object.assign, zb = /* @__PURE__ */ Symbol.for("react.element"), Oo = /* @__PURE__ */ Symbol.for("react.transitional.element"), ci = /* @__PURE__ */ Symbol.for("react.portal"), Wn = /* @__PURE__ */ Symbol.for("react.fragment"), dv = /* @__PURE__ */ Symbol.for("react.strict_mode"), Cf = /* @__PURE__ */ Symbol.for("react.profiler"), mv = /* @__PURE__ */ Symbol.for("react.consumer"), wa = /* @__PURE__ */ Symbol.for("react.context"), xr = /* @__PURE__ */ Symbol.for("react.forward_ref"), kf = /* @__PURE__ */ Symbol.for("react.suspense"), Af = /* @__PURE__ */ Symbol.for("react.suspense_list"), qr = /* @__PURE__ */ Symbol.for("react.memo"), yl = /* @__PURE__ */ Symbol.for("react.lazy"), Df = /* @__PURE__ */ Symbol.for("react.activity"), Ob = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), _b = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Mf = /* @__PURE__ */ Symbol.for("react.view_transition"), Cb = /* @__PURE__ */ Symbol.for("react.recoverable"), Eh = Symbol.iterator;
  function ai(t) {
    return t === null || typeof t != "object" ? null : (t = Eh && t[Eh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var kb = /* @__PURE__ */ Symbol.for("react.client.reference");
  function Bf(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === kb ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case Wn:
        return "Fragment";
      case Cf:
        return "Profiler";
      case dv:
        return "StrictMode";
      case kf:
        return "Suspense";
      case Af:
        return "SuspenseList";
      case Df:
        return "Activity";
      case Mf:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case ci:
          return "Portal";
        case wa:
          return t.displayName || "Context";
        case mv:
          return (t._context.displayName || "Context") + ".Consumer";
        case xr:
          var e = t.render;
          return t = t.displayName, t || (t = e.displayName || e.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case qr:
          return e = t.displayName || null, e !== null ? e : Bf(t.type) || "Memo";
        case yl:
          e = t._payload, t = t._init;
          try {
            return Bf(t(e));
          } catch {
          }
      }
    return null;
  }
  var si = Array.isArray, G = uv.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, it = Nb.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, dn = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, Rf = [], Fn = -1;
  function ka(t) {
    return { current: t };
  }
  function It(t) {
    0 > Fn || (t.current = Rf[Fn], Rf[Fn] = null, Fn--);
  }
  function Tt(t, e) {
    Fn++, Rf[Fn] = t.current, t.current = e;
  }
  var Oa = ka(null), Oi = ka(null), _l = ka(null), dc = ka(null);
  function mc(t, e) {
    switch (Tt(_l, e), Tt(Oi, t), Tt(Oa, null), e.nodeType) {
      case 9:
      case 11:
        t = (t = e.documentElement) && (t = t.namespaceURI) ? qp(t) : 0;
        break;
      default:
        if (t = e.tagName, e = e.namespaceURI)
          e = qp(e), t = Uy(e, t);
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
    It(Oa), Tt(Oa, t);
  }
  function gu() {
    It(Oa), It(Oi), It(_l);
  }
  function Uf(t) {
    var e = t.memoizedState;
    e !== null && (_u._currentValue = e.memoizedState, Tt(dc, t)), e = Oa.current;
    var a = Uy(e, t.type);
    e !== a && (Tt(Oi, t), Tt(Oa, a));
  }
  function hc(t) {
    Oi.current === t && (It(Oa), It(Oi)), dc.current === t && (It(dc), _u._currentValue = dn);
  }
  var Ks, zh;
  function vl(t) {
    if (Ks === void 0)
      try {
        throw Error();
      } catch (a) {
        var e = a.stack.trim().match(/\n( *(at )?)/);
        Ks = e && e[1] || "", zh = -1 < a.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < a.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + Ks + t + zh;
  }
  var Js = !1;
  function Ws(t, e) {
    if (!t || Js) return "";
    Js = !0;
    var a = Error.prepareStackTrace;
    Error.prepareStackTrace = void 0;
    try {
      var l = {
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
      Js = !1, Error.prepareStackTrace = a;
    }
    return (a = t ? t.displayName || t.name : "") ? vl(a) : "";
  }
  function Ab(t, e) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return vl(t.type);
      case 16:
        return vl("Lazy");
      case 13:
        return t.child !== e && e !== null ? vl("Suspense Fallback") : vl("Suspense");
      case 19:
        return vl("SuspenseList");
      case 0:
      case 15:
        return Ws(t.type, !1);
      case 11:
        return Ws(t.type.render, !1);
      case 1:
        return Ws(t.type, !0);
      case 31:
        return vl("Activity");
      case 30:
        return vl("ViewTransition");
      default:
        return "";
    }
  }
  function Oh(t) {
    try {
      var e = "", a = null;
      do
        e += Ab(t, a), a = t, t = t.return;
      while (t);
      return e;
    } catch (l) {
      return `
Error generating stack: ` + l.message + `
` + l.stack;
    }
  }
  var Hf = Object.prototype.hasOwnProperty, Lr = Yt.unstable_scheduleCallback, Fs = Yt.unstable_cancelCallback, Db = Yt.unstable_shouldYield, Mb = Yt.unstable_requestPaint, Ae = Yt.unstable_now, Bb = Yt.unstable_getCurrentPriorityLevel, hv = Yt.unstable_ImmediatePriority, pv = Yt.unstable_UserBlockingPriority, pc = Yt.unstable_NormalPriority, Rb = Yt.unstable_LowPriority, vv = Yt.unstable_IdlePriority, Ub = Yt.log, Hb = Yt.unstable_setDisableYieldValue, Qi = null, De = null;
  function Nl(t) {
    if (typeof Ub == "function" && Hb(t), De && typeof De.setStrictMode == "function")
      try {
        De.setStrictMode(Qi, t);
      } catch {
      }
  }
  var Me = Math.clz32 ? Math.clz32 : Lb, xb = Math.log, qb = Math.LN2;
  function Lb(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (xb(t) / qb | 0) | 0;
  }
  var _o = 256, Co = 262144, ko = 4194304;
  function on(t) {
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
  function Yc(t, e, a) {
    var l = t.pendingLanes;
    if (l === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var o = l & 134217727;
    return o !== 0 ? (l = o & ~u, l !== 0 ? n = on(l) : (i &= o, i !== 0 ? n = on(i) : a || (a = o & ~t, a !== 0 && (n = on(a))))) : (o = l & ~u, o !== 0 ? n = on(o) : i !== 0 ? n = on(i) : a || (a = l & ~t, a !== 0 && (n = on(a)))), n === 0 ? 0 : e !== 0 && e !== n && (e & u) === 0 && (u = n & -n, a = e & -e, u >= a || u === 32 && (a & 4194048) !== 0) ? e : n;
  }
  function Xi(t, e) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & e) === 0;
  }
  function gv(t, e) {
    (e & 8) !== 0 && (e |= e & 32);
    var a = t.entangledLanes;
    if (a !== 0)
      for (t = t.entanglements, a &= e; 0 < a; ) {
        var l = 31 - Me(a), n = 1 << l;
        e |= t[l], a &= ~n;
      }
    return e;
  }
  function jb(t, e) {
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
  function yv() {
    var t = ko;
    return ko <<= 1, (ko & 62914560) === 0 && (ko = 4194304), t;
  }
  function Is(t) {
    for (var e = [], a = 0; 31 > a; a++) e.push(t);
    return e;
  }
  function Vi(t, e) {
    t.pendingLanes |= e, e !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function Yb(t, e, a, l, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = a, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= a, t.entangledLanes &= a, t.errorRecoveryDisabledLanes &= a, t.shellSuspendCounter = 0;
    var o = t.entanglements, c = t.expirationTimes, s = t.hiddenUpdates;
    for (a = i & ~a; 0 < a; ) {
      var f = 31 - Me(a), p = 1 << f;
      o[f] = 0, c[f] = -1;
      var d = s[f];
      if (d !== null)
        for (s[f] = null, f = 0; f < d.length; f++) {
          var h = d[f];
          h !== null && (h.lane &= -536870913);
        }
      a &= ~p;
    }
    l !== 0 && bv(t, l, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~e));
  }
  function bv(t, e, a) {
    t.pendingLanes |= e, t.suspendedLanes &= ~e;
    var l = 31 - Me(e);
    t.entangledLanes |= e, t.entanglements[l] = t.entanglements[l] | 1073741824 | a & 261930;
  }
  function Sv(t, e) {
    var a = t.entangledLanes |= e;
    for (t = t.entanglements; a; ) {
      var l = 31 - Me(a), n = 1 << l;
      n & e | t[l] & e && (t[l] |= e), a &= ~n;
    }
  }
  function Nv(t, e) {
    var a = e & -e;
    return a = (a & 42) !== 0 ? 1 : jr(a), (a & (t.suspendedLanes | e)) !== 0 ? 0 : a;
  }
  function jr(t) {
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
  function Yr(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function wv() {
    var t = it.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : l0(t.type));
  }
  function _h(t, e) {
    var a = it.p;
    try {
      return it.p = t, e();
    } finally {
      it.p = a;
    }
  }
  var Pa = Math.random().toString(36).slice(2), Wt = "__reactFiber$" + Pa, we = "__reactProps$" + Pa, Au = "__reactContainer$" + Pa, Ch = "__reactEvents$" + Pa, Gb = "__reactListeners$" + Pa, Qb = "__reactHandles$" + Pa, kh = "__reactResources$" + Pa, Zi = "__reactMarker$" + Pa, vc = "__reactLoad$" + Pa;
  function Gc(t) {
    delete t[Wt], delete t[we], delete t[Gb], delete t[Qb];
  }
  function fn(t) {
    var e;
    if (e = t[Wt]) return e;
    for (var a = t.parentNode; a; ) {
      if (e = a[Au] || a[Wt]) {
        if (a = e.alternate, e.child !== null || a !== null && a.child !== null)
          for (t = Zp(t); t !== null; ) {
            if (a = t[Wt]) return a;
            t = Zp(t);
          }
        return e;
      }
      t = a, a = t.parentNode;
    }
    return null;
  }
  function Du(t) {
    if (t = t[Wt] || t[Au]) {
      var e = t.tag;
      if (e === 5 || e === 6 || e === 13 || e === 31 || e === 26 || e === 27 || e === 3)
        return t;
    }
    return null;
  }
  function fi(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t.stateNode;
    throw Error(N(33));
  }
  function ou(t) {
    var e = t[kh];
    return e || (e = t[kh] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), e;
  }
  function $t(t) {
    t[Zi] = !0;
  }
  function Tv(t) {
    t[vc] = void 0;
  }
  var Ev = /* @__PURE__ */ new Set(), zv = {};
  function On(t, e) {
    yu(t, e), yu(t + "Capture", e);
  }
  function yu(t, e) {
    for (zv[t] = e, t = 0; t < e.length; t++)
      Ev.add(e[t]);
  }
  var Xb = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), Ah = {}, Dh = {};
  function Vb(t) {
    return Hf.call(Dh, t) ? !0 : Hf.call(Ah, t) ? !1 : Xb.test(t) ? Dh[t] = !0 : (Ah[t] = !0, !1);
  }
  var nt = !1;
  function Mh() {
    var t = nt;
    return nt = !1, t;
  }
  function $o(t, e, a) {
    if (Vb(e))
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
  function Ao(t, e, a) {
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
  function Ya(t, e, a, l) {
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
  function Oe(t) {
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
  function Ov(t) {
    var e = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (e === "checkbox" || e === "radio");
  }
  function Zb(t, e, a) {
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
  function xf(t) {
    if (!t._valueTracker) {
      var e = Ov(t) ? "checked" : "value";
      t._valueTracker = Zb(
        t,
        e,
        "" + t[e]
      );
    }
  }
  function _v(t) {
    if (!t) return !1;
    var e = t._valueTracker;
    if (!e) return !0;
    var a = e.getValue(), l = "";
    return t && (l = Ov(t) ? t.checked ? "true" : "false" : t.value), t = l, t !== a ? (e.setValue(t), !0) : !1;
  }
  var $b = /[\n"\\]/g;
  function Xe(t) {
    return t.replace(
      $b,
      function(e) {
        return "\\" + e.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function qf(t, e, a, l, n, u, i, o) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), e != null ? i === "number" ? (e === 0 && t.value === "" || t.value != e) && (t.value = "" + Oe(e)) : t.value !== "" + Oe(e) && (t.value = "" + Oe(e)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), e != null ? i === "number" && t.value == e ? Ps(t, Oe(t.value)) : Ps(t, Oe(e)) : a != null ? Ps(t, Oe(a)) : l != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), o != null && typeof o != "function" && typeof o != "symbol" && typeof o != "boolean" ? t.name = "" + Oe(o) : t.removeAttribute("name");
  }
  function Cv(t, e, a, l, n, u, i, o) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), e != null || a != null) {
      if (!(u !== "submit" && u !== "reset" || e != null)) {
        xf(t);
        return;
      }
      a = a != null ? "" + Oe(a) : "", e = e != null ? "" + Oe(e) : a, o || e === t.value || (t.value = e), t.defaultValue = e;
    }
    l = l ?? n, l = typeof l != "function" && typeof l != "symbol" && !!l, t.checked = o ? t.checked : !!l, t.defaultChecked = !!l, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), xf(t);
  }
  function Ps(t, e) {
    t.defaultValue !== "" + e && (t.defaultValue = "" + e);
  }
  function cu(t, e, a, l) {
    if (t = t.options, e) {
      e = {};
      for (var n = 0; n < a.length; n++)
        e["$" + a[n]] = !0;
      for (a = 0; a < t.length; a++)
        n = e.hasOwnProperty("$" + t[a].value), t[a].selected !== n && (t[a].selected = n), n && l && (t[a].defaultSelected = !0);
    } else {
      for (a = "" + Oe(a), e = null, n = 0; n < t.length; n++) {
        if (t[n].value === a) {
          t[n].selected = !0, l && (t[n].defaultSelected = !0);
          return;
        }
        e !== null || t[n].disabled || (e = t[n]);
      }
      e !== null && (e.selected = !0);
    }
  }
  function kv(t, e, a) {
    if (e != null && (e = "" + Oe(e), e !== t.value && (t.value = e), a == null)) {
      t.defaultValue !== e && (t.defaultValue = e);
      return;
    }
    t.defaultValue = a != null ? "" + Oe(a) : "";
  }
  function Av(t, e, a, l) {
    if (e == null) {
      if (l != null) {
        if (a != null) throw Error(N(92));
        if (si(l)) {
          if (1 < l.length) throw Error(N(93));
          l = l[0];
        }
        a = l;
      }
      a == null && (a = ""), e = a;
    }
    a = Oe(e), t.defaultValue = a, l = t.textContent, l === a && l !== "" && l !== null && (t.value = l), xf(t);
  }
  function bu(t, e) {
    if (e) {
      var a = t.firstChild;
      if (a && a === t.lastChild && a.nodeType === 3) {
        a.nodeValue = e;
        return;
      }
    }
    t.textContent = e;
  }
  var Kb = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function Bh(t, e, a) {
    var l = e.indexOf("--") === 0;
    a == null || typeof a == "boolean" || a === "" ? l ? t.setProperty(e, "") : e === "float" ? t.cssFloat = "" : t[e] = "" : l ? t.setProperty(e, a) : typeof a != "number" || a === 0 || Kb.has(e) ? e === "float" ? t.cssFloat = a : t[e] = ("" + a).trim() : t[e] = a + "px";
  }
  function Dv(t, e, a) {
    if (e != null && typeof e != "object")
      throw Error(N(62));
    if (t = t.style, a != null) {
      for (var l in a)
        !a.hasOwnProperty(l) || e != null && e.hasOwnProperty(l) || (l.indexOf("--") === 0 ? t.setProperty(l, "") : l === "float" ? t.cssFloat = "" : t[l] = "", nt = !0);
      for (var n in e)
        l = e[n], e.hasOwnProperty(n) && a[n] !== l && (Bh(t, n, l), nt = !0);
    } else
      for (var u in e)
        e.hasOwnProperty(u) && Bh(t, u, e[u]);
  }
  function Gr(t) {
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
  var Jb = /* @__PURE__ */ new Map([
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
  ]), Wb = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function Ko(t) {
    return Wb.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function Ta() {
  }
  var Lf = null;
  function Qr(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var In = null, su = null;
  function Rh(t) {
    var e = Du(t);
    if (e && (t = e.stateNode)) {
      var a = t[we] || null;
      t: switch (t = e.stateNode, e.type) {
        case "input":
          if (qf(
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
              'input[name="' + Xe(
                "" + e
              ) + '"][type="radio"]'
            ), e = 0; e < a.length; e++) {
              var l = a[e];
              if (l !== t && l.form === t.form) {
                var n = l[we] || null;
                if (!n) throw Error(N(90));
                qf(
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
              l = a[e], l.form === t.form && _v(l);
          }
          break t;
        case "textarea":
          kv(t, a.value, a.defaultValue);
          break t;
        case "select":
          e = a.value, e != null && cu(t, !!a.multiple, e, !1);
      }
    }
  }
  var tf = !1;
  function Mv(t, e, a) {
    if (tf) return t(e, a);
    tf = !0;
    try {
      var l = t(e);
      return l;
    } finally {
      if (tf = !1, (In !== null || su !== null) && (as(), In && (e = In, t = su, su = In = null, Rh(e), t)))
        for (e = 0; e < t.length; e++) Rh(t[e]);
    }
  }
  function _i(t, e) {
    var a = t.stateNode;
    if (a === null) return null;
    var l = a[we] || null;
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
        N(231, e, typeof a)
      );
    return a;
  }
  var $a = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), jf = !1;
  if ($a)
    try {
      Qn = {}, Object.defineProperty(Qn, "passive", {
        get: function() {
          jf = !0;
        }
      }), window.addEventListener("test", Qn, Qn), window.removeEventListener("test", Qn, Qn);
    } catch {
      jf = !1;
    }
  var Qn, wl = null, Xr = null, Jo = null;
  function Bv() {
    if (Jo) return Jo;
    var t, e = Xr, a = e.length, l, n = "value" in wl ? wl.value : wl.textContent, u = n.length;
    for (t = 0; t < a && e[t] === n[t]; t++) ;
    var i = a - t;
    for (l = 1; l <= i && e[a - l] === n[u - l]; l++) ;
    return Jo = n.slice(t, 1 < l ? 1 - l : void 0);
  }
  function Wo(t) {
    var e = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && e === 13 && (t = 13)) : t = e, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function Do() {
    return !0;
  }
  function Uh() {
    return !1;
  }
  function he(t) {
    function e(a, l, n, u, i) {
      this._reactName = a, this._targetInst = n, this.type = l, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var o in t)
        t.hasOwnProperty(o) && (a = t[o], this[o] = a ? a(u) : u[o]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? Do : Uh, this.isPropagationStopped = Uh, this;
    }
    return vt(e.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var a = this.nativeEvent;
        a && (a.preventDefault ? a.preventDefault() : typeof a.returnValue != "unknown" && (a.returnValue = !1), this.isDefaultPrevented = Do);
      },
      stopPropagation: function() {
        var a = this.nativeEvent;
        a && (a.stopPropagation ? a.stopPropagation() : typeof a.cancelBubble != "unknown" && (a.cancelBubble = !0), this.isPropagationStopped = Do);
      },
      persist: function() {
      },
      isPersistent: Do
    }), e;
  }
  var Gl = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, Qc = he(Gl), $i = vt({}, Gl, { view: 0, detail: 0 }), Fb = he($i), ef, af, li, Xc = vt({}, $i, {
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
    getModifierState: Vr,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== li && (li && t.type === "mousemove" ? (ef = t.screenX - li.screenX, af = t.screenY - li.screenY) : af = ef = 0, li = t), ef);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : af;
    }
  }), Hh = he(Xc), Ib = vt({}, Xc, { dataTransfer: 0 }), Pb = he(Ib), tS = vt({}, $i, { relatedTarget: 0 }), lf = he(tS), eS = vt({}, Gl, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), aS = he(eS), lS = vt({}, Gl, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), nS = he(lS), uS = vt({}, Gl, { data: 0 }), xh = he(uS), iS = {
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
  }, oS = {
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
  }, cS = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function sS(t) {
    var e = this.nativeEvent;
    return e.getModifierState ? e.getModifierState(t) : (t = cS[t]) ? !!e[t] : !1;
  }
  function Vr() {
    return sS;
  }
  var fS = vt({}, $i, {
    key: function(t) {
      if (t.key) {
        var e = iS[t.key] || t.key;
        if (e !== "Unidentified") return e;
      }
      return t.type === "keypress" ? (t = Wo(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? oS[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: Vr,
    charCode: function(t) {
      return t.type === "keypress" ? Wo(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? Wo(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), rS = he(fS), dS = vt({}, Xc, {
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
  }), qh = he(dS), mS = vt({}, Gl, { submitter: 0 }), hS = he(mS), pS = vt({}, $i, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: Vr
  }), vS = he(pS), gS = vt({}, Gl, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), yS = he(gS), bS = vt({}, Xc, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), SS = he(bS), NS = vt({}, Gl, {
    newState: 0,
    oldState: 0,
    source: 0
  }), wS = he(NS), TS = [9, 13, 27, 32], Zr = $a && "CompositionEvent" in window, mi = null;
  $a && "documentMode" in document && (mi = document.documentMode);
  var ES = $a && "TextEvent" in window && !mi, Rv = $a && (!Zr || mi && 8 < mi && 11 >= mi), Lh = " ", jh = !1;
  function Uv(t, e) {
    switch (t) {
      case "keyup":
        return TS.indexOf(e.keyCode) !== -1;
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
  function Hv(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var Pn = !1;
  function zS(t, e) {
    switch (t) {
      case "compositionend":
        return Hv(e);
      case "keypress":
        return e.which !== 32 ? null : (jh = !0, Lh);
      case "textInput":
        return t = e.data, t === Lh && jh ? null : t;
      default:
        return null;
    }
  }
  function OS(t, e) {
    if (Pn)
      return t === "compositionend" || !Zr && Uv(t, e) ? (t = Bv(), Jo = Xr = wl = null, Pn = !1, t) : null;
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
        return Rv && e.locale !== "ko" ? null : e.data;
      default:
        return null;
    }
  }
  var _S = {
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
  function Yh(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e === "input" ? !!_S[t.type] : e === "textarea";
  }
  function xv(t, e, a, l) {
    In ? su ? su.push(l) : su = [l] : In = l, e = qc(e, "onChange"), 0 < e.length && (a = new Qc(
      "onChange",
      "change",
      null,
      a,
      l
    ), t.push({ event: a, listeners: e }));
  }
  var hi = null, Ci = null;
  function CS(t) {
    My(t, 0);
  }
  function Vc(t) {
    var e = fi(t);
    if (_v(e)) return t;
  }
  function Gh(t, e) {
    if (t === "change") return e;
  }
  var qv = !1;
  $a && ($a ? (Bo = "oninput" in document, Bo || (nf = document.createElement("div"), nf.setAttribute("oninput", "return;"), Bo = typeof nf.oninput == "function"), Mo = Bo) : Mo = !1, qv = Mo && (!document.documentMode || 9 < document.documentMode));
  var Mo, Bo, nf;
  function Qh() {
    hi && (hi.detachEvent("onpropertychange", Lv), Ci = hi = null);
  }
  function Lv(t) {
    if (t.propertyName === "value" && Vc(Ci)) {
      var e = [];
      xv(
        e,
        Ci,
        t,
        Qr(t)
      ), Mv(CS, e);
    }
  }
  function kS(t, e, a) {
    t === "focusin" ? (Qh(), hi = e, Ci = a, hi.attachEvent("onpropertychange", Lv)) : t === "focusout" && Qh();
  }
  function AS(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return Vc(Ci);
  }
  function DS(t, e) {
    if (t === "click") return Vc(e);
  }
  function MS(t, e) {
    if (t === "input" || t === "change")
      return Vc(e);
  }
  function BS(t, e) {
    return t === e && (t !== 0 || 1 / t === 1 / e) || t !== t && e !== e;
  }
  var Re = typeof Object.is == "function" ? Object.is : BS;
  function ki(t, e) {
    if (Re(t, e)) return !0;
    if (typeof t != "object" || t === null || typeof e != "object" || e === null)
      return !1;
    var a = Object.keys(t), l = Object.keys(e);
    if (a.length !== l.length) return !1;
    for (l = 0; l < a.length; l++) {
      var n = a[l];
      if (!Hf.call(e, n) || !Re(t[n], e[n]))
        return !1;
    }
    return !0;
  }
  function Yf(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function Xh(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function Vh(t, e) {
    var a = Xh(t);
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
      a = Xh(a);
    }
  }
  function jv(t, e) {
    return t && e ? t === e ? !0 : t && t.nodeType === 3 ? !1 : e && e.nodeType === 3 ? jv(t, e.parentNode) : "contains" in t ? t.contains(e) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(e) & 16) : !1 : !1;
  }
  function Yv(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var e = Yf(t.document); e instanceof t.HTMLIFrameElement; ) {
      try {
        var a = typeof e.contentWindow.location.href == "string";
      } catch {
        a = !1;
      }
      if (a) t = e.contentWindow;
      else break;
      e = Yf(t.document);
    }
    return e;
  }
  function $r(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e && (e === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || e === "textarea" || t.contentEditable === "true");
  }
  var RS = $a && "documentMode" in document && 11 >= document.documentMode, tu = null, Gf = null, pi = null, Qf = !1;
  function Zh(t, e, a) {
    var l = a.window === a ? a.document : a.nodeType === 9 ? a : a.ownerDocument;
    Qf || tu == null || tu !== Yf(l) || (l = tu, "selectionStart" in l && $r(l) ? l = { start: l.selectionStart, end: l.selectionEnd } : (l = (l.ownerDocument && l.ownerDocument.defaultView || window).getSelection(), l = {
      anchorNode: l.anchorNode,
      anchorOffset: l.anchorOffset,
      focusNode: l.focusNode,
      focusOffset: l.focusOffset
    }), pi && ki(pi, l) || (pi = l, l = qc(Gf, "onSelect"), 0 < l.length && (e = new Qc(
      "onSelect",
      "select",
      null,
      e,
      a
    ), t.push({ event: e, listeners: l }), e.target = tu)));
  }
  function nn(t, e) {
    var a = {};
    return a[t.toLowerCase()] = e.toLowerCase(), a["Webkit" + t] = "webkit" + e, a["Moz" + t] = "moz" + e, a;
  }
  var eu = {
    animationend: nn("Animation", "AnimationEnd"),
    animationiteration: nn("Animation", "AnimationIteration"),
    animationstart: nn("Animation", "AnimationStart"),
    transitionrun: nn("Transition", "TransitionRun"),
    transitionstart: nn("Transition", "TransitionStart"),
    transitioncancel: nn("Transition", "TransitionCancel"),
    transitionend: nn("Transition", "TransitionEnd")
  }, uf = {}, Gv = {};
  $a && (Gv = document.createElement("div").style, "AnimationEvent" in window || (delete eu.animationend.animation, delete eu.animationiteration.animation, delete eu.animationstart.animation), "TransitionEvent" in window || delete eu.transitionend.transition);
  function _n(t) {
    if (uf[t]) return uf[t];
    if (!eu[t]) return t;
    var e = eu[t], a;
    for (a in e)
      if (e.hasOwnProperty(a) && a in Gv)
        return uf[t] = e[a];
    return t;
  }
  var Qv = _n("animationend"), Xv = _n("animationiteration"), Vv = _n("animationstart"), US = _n("transitionrun"), HS = _n("transitionstart"), xS = _n("transitioncancel"), Zv = _n("transitionend"), $v = /* @__PURE__ */ new Map(), Xf = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  Xf.push("scrollEnd");
  function oa(t, e) {
    $v.set(t, e), On(e, [t]);
  }
  var qS = 0;
  function Ka(t, e) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (e.autoName !== null) return e.autoName;
    t = ia.identifierPrefix;
    var a = qS++;
    return t = "_" + t + "t_" + a.toString(32) + "_", e.autoName = t;
  }
  function $h(t) {
    if (t == null || typeof t == "string")
      return t;
    var e = null, a = vu;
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
  function tl(t, e) {
    return t = $h(t), e = $h(e), e == null ? t === "auto" ? null : t : e === "auto" ? null : e;
  }
  var gc = typeof reportError == "function" ? reportError : function(t) {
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
  }, Ye = [], au = 0, Kr = 0;
  function Zc() {
    for (var t = au, e = Kr = au = 0; e < t; ) {
      var a = Ye[e];
      Ye[e++] = null;
      var l = Ye[e];
      Ye[e++] = null;
      var n = Ye[e];
      Ye[e++] = null;
      var u = Ye[e];
      if (Ye[e++] = null, l !== null && n !== null) {
        var i = l.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), l.pending = n;
      }
      u !== 0 && Kv(a, n, u);
    }
  }
  function $c(t, e, a, l) {
    Ye[au++] = t, Ye[au++] = e, Ye[au++] = a, Ye[au++] = l, Kr |= l, t.lanes |= l, t = t.alternate, t !== null && (t.lanes |= l);
  }
  function Jr(t, e, a, l) {
    return $c(t, e, a, l), yc(t);
  }
  function Cn(t, e) {
    return $c(t, null, null, e), yc(t);
  }
  function Kv(t, e, a) {
    t.lanes |= a;
    var l = t.alternate;
    l !== null && (l.lanes |= a);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= a, l = u.alternate, l !== null && (l.childLanes |= a), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && e !== null && (n = 31 - Me(a), t = u.hiddenUpdates, l = t[n], l === null ? t[n] = [e] : l.push(e), e.lane = a | 536870912), u) : null;
  }
  function yc(t) {
    if (50 < zi)
      throw zi = 0, ic = null, Error(N(185));
    for (var e = t.return; e !== null; )
      t = e, e = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var lu = {};
  function LS(t, e, a, l) {
    this.tag = t, this.key = a, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = e, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = l, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function be(t, e, a, l) {
    return new LS(t, e, a, l);
  }
  function Wr(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function Va(t, e) {
    var a = t.alternate;
    return a === null ? (a = be(
      t.tag,
      e,
      t.key,
      t.mode
    ), a.elementType = t.elementType, a.type = t.type, a.stateNode = t.stateNode, a.alternate = t, t.alternate = a) : (a.pendingProps = e, a.type = t.type, a.flags = 0, a.subtreeFlags = 0, a.deletions = null), a.flags = t.flags & 1206910976, a.childLanes = t.childLanes, a.lanes = t.lanes, a.child = t.child, a.memoizedProps = t.memoizedProps, a.memoizedState = t.memoizedState, a.updateQueue = t.updateQueue, e = t.dependencies, a.dependencies = e === null ? null : { lanes: e.lanes, firstContext: e.firstContext }, a.sibling = t.sibling, a.index = t.index, a.ref = t.ref, a.refCleanup = t.refCleanup, a;
  }
  function Jv(t, e) {
    t.flags &= 1206910978;
    var a = t.alternate;
    return a === null ? (t.childLanes = 0, t.lanes = e, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = a.childLanes, t.lanes = a.lanes, t.child = a.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = a.memoizedProps, t.memoizedState = a.memoizedState, t.updateQueue = a.updateQueue, t.type = a.type, e = a.dependencies, t.dependencies = e === null ? null : {
      lanes: e.lanes,
      firstContext: e.firstContext
    }), t;
  }
  function Fo(t, e, a, l, n, u) {
    var i = 0;
    if (l = t, typeof l == "function") Wr(l) && (i = 1);
    else if (typeof l == "string")
      i = rw(
        t,
        a,
        Oa.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (l) {
        case Df:
          return t = be(31, a, e, n), t.elementType = Df, t.lanes = u, t;
        case Wn:
          return mn(a.children, n, u, e);
        case dv:
          i = 8, n |= 24;
          break;
        case Cf:
          return t = be(12, a, e, n | 2), t.elementType = Cf, t.lanes = u, t;
        case kf:
          return t = be(13, a, e, n), t.elementType = kf, t.lanes = u, t;
        case Af:
          return t = be(19, a, e, n), t.elementType = Af, t.lanes = u, t;
        case Ob:
        case Mf:
          return t = n | 32, t = be(30, a, e, t), t.elementType = Mf, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof l == "object" && l !== null)
            switch (l.$$typeof) {
              case wa:
                i = 10;
                break t;
              case mv:
                i = 9;
                break t;
              case xr:
                i = 11;
                break t;
              case qr:
                i = 14;
                break t;
              case yl:
                i = 16, l = null;
                break t;
            }
          i = 29, a = Error(
            N(130, t === null ? "null" : typeof t, "")
          ), l = null;
      }
    return e = be(i, a, e, n), e.elementType = t, e.type = l, e.lanes = u, e;
  }
  function mn(t, e, a, l) {
    return t = be(7, t, l, e), t.lanes = a, t;
  }
  function of(t, e, a) {
    return t = be(6, t, null, e), t.lanes = a, t;
  }
  function Wv(t) {
    var e = be(18, null, null, 0);
    return e.stateNode = t, e;
  }
  function cf(t, e, a) {
    return e = be(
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
  var Kh = /* @__PURE__ */ new WeakMap();
  function Ve(t, e) {
    if (typeof t == "object" && t !== null) {
      var a = Kh.get(t);
      return a !== void 0 ? a : (e = {
        value: t,
        source: e,
        stack: Oh(e)
      }, Kh.set(t, e), e);
    }
    return {
      value: t,
      source: e,
      stack: Oh(e)
    };
  }
  var nu = [], uu = 0, bc = null, Ai = 0, Ge = [], Qe = 0, xl = null, Ea = 1, za = "";
  function Qa(t, e) {
    nu[uu++] = Ai, nu[uu++] = bc, bc = t, Ai = e;
  }
  function Fv(t, e, a) {
    Ge[Qe++] = Ea, Ge[Qe++] = za, Ge[Qe++] = xl, xl = t;
    var l = Ea;
    t = za;
    var n = 32 - Me(l) - 1;
    l &= ~(1 << n), a += 1;
    var u = 32 - Me(e) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (l & (1 << i) - 1).toString(32), l >>= i, n -= i, Ea = 1 << 32 - Me(e) + n | a << n | l, za = u + t;
    } else
      Ea = 1 << u | a << n | l, za = t;
  }
  function Kc(t) {
    t.return !== null && (Qa(t, 1), Fv(t, 1, 0));
  }
  function Fr(t) {
    for (; t === bc; )
      bc = nu[--uu], nu[uu] = null, Ai = nu[--uu], nu[uu] = null;
    for (; t === xl; )
      xl = Ge[--Qe], Ge[Qe] = null, za = Ge[--Qe], Ge[Qe] = null, Ea = Ge[--Qe], Ge[Qe] = null;
  }
  function Iv(t, e) {
    Ge[Qe++] = Ea, Ge[Qe++] = za, Ge[Qe++] = xl, Ea = e.id, za = e.overflow, xl = t;
  }
  var Kt = null, wt = null, K = !1, Cl = null, Ze = !1, Vf = Error(N(519));
  function ql(t) {
    var e = Error(
      N(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw Di(Ve(e, t)), Vf;
  }
  function Jh(t) {
    var e = t.stateNode, a = t.type, l = t.memoizedProps;
    switch (e[Wt] = t, e[we] = l, a) {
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
        for (a = 0; a < Ui.length; a++)
          F(Ui[a], e);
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
        F("invalid", e), Cv(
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
        F("invalid", e);
        break;
      case "textarea":
        F("invalid", e), Av(e, l.value, l.defaultValue, l.children);
    }
    a = l.children, typeof a != "string" && typeof a != "number" && typeof a != "bigint" || e.textContent === "" + a || l.suppressHydrationWarning === !0 || Ry(e.textContent, a) ? (l.popover != null && (F("beforetoggle", e), F("toggle", e)), l.onScroll != null && F("scroll", e), l.onScrollEnd != null && F("scrollend", e), l.onClick != null && (e.onclick = Ta), e = !0) : e = !1, e || ql(t, !0);
  }
  function Sc(t) {
    for (Kt = t.return; Kt; )
      switch (Kt.tag) {
        case 5:
        case 31:
        case 13:
          Ze = !1;
          return;
        case 27:
        case 3:
          Ze = !0;
          return;
        default:
          Kt = Kt.return;
      }
  }
  function Xn(t) {
    if (t !== Kt) return !1;
    if (!K) return Sc(t), K = !0, !1;
    var e = t.tag, a;
    if ((a = e !== 3 && e !== 27) && ((a = e === 5) && (a = t.type, a = !(a !== "form" && a !== "button") || kr(t.type, t.memoizedProps)), a = !a), a && wt && ql(t), Sc(t), e === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      wt = Vp(t);
    } else if (e === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      wt = Vp(t);
    } else
      e === 27 ? (e = wt, Ql(t.type) ? (t = Br, Br = null, wt = t) : wt = e) : wt = Kt ? $e(t.stateNode.nextSibling) : null;
    return !0;
  }
  function gn() {
    wt = Kt = null, K = !1;
  }
  function sf() {
    var t = Cl;
    return t !== null && (ge === null ? ge = t : ge.push.apply(
      ge,
      t
    ), Cl = null), t;
  }
  function Di(t) {
    Cl === null ? Cl = [t] : Cl.push(t);
  }
  var Zf = ka(null), kn = null, Xa = null;
  function Tl(t, e, a) {
    Tt(Zf, e._currentValue), e._currentValue = a;
  }
  function Za(t) {
    t._currentValue = Zf.current, It(Zf);
  }
  function Io(t, e, a) {
    for (; t !== null; ) {
      var l = t.alternate;
      if ((t.childLanes & e) !== e ? (t.childLanes |= e, l !== null && (l.childLanes |= e)) : l !== null && (l.childLanes & e) !== e && (l.childLanes |= e), t === a) break;
      t = t.return;
    }
  }
  function $f(t, e, a, l) {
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
              u.lanes |= a, o = u.alternate, o !== null && (o.lanes |= a), Io(
                u.return,
                a,
                t
              ), l || (i = null);
              break t;
            }
          u = o.next;
        }
      } else if (n.tag === 18) {
        if (i = n.return, i === null) throw Error(N(341));
        i.lanes |= a, u = i.alternate, u !== null && (u.lanes |= a), Io(i, a, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= a, i = n.alternate, i !== null && (i.lanes |= a), Io(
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
  function yn(t, e, a, l) {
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
          Re(n.pendingProps.value, i.value) || (t !== null ? t.push(o) : t = [o]);
        }
      } else if (n === dc.current) {
        if (i = n.alternate, i === null) throw Error(N(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(_u) : t = [_u]);
      }
      n = n.return;
    }
    return t !== null && $f(
      e,
      t,
      a,
      l
    ), e.flags |= 262144, t !== null;
  }
  function Nc(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!Re(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function bn(t) {
    kn = t, Xa = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function Ft(t) {
    return Pv(kn, t);
  }
  function Ro(t, e) {
    return kn === null && bn(t), Pv(t, e);
  }
  function Pv(t, e) {
    var a = e._currentValue;
    if (e = { context: e, memoizedValue: a, next: null }, Xa === null) {
      if (t === null) throw Error(N(308));
      Xa = e, t.dependencies = { lanes: 0, firstContext: e }, t.flags |= 524288;
    } else Xa = Xa.next = e;
    return a;
  }
  var jS = typeof AbortController < "u" ? AbortController : function() {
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
  }, YS = Yt.unstable_scheduleCallback, GS = Yt.unstable_NormalPriority, xt = {
    $$typeof: wa,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function Ir() {
    return {
      controller: new jS(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function Ki(t) {
    t.refCount--, t.refCount === 0 && YS(GS, function() {
      t.controller.abort();
    });
  }
  function Wh(t, e) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var a = t.transitionTypes;
      for (a === null && (a = t.transitionTypes = []), t = 0; t < e.length; t++) {
        var l = e[t];
        a.indexOf(l) === -1 && a.push(l);
      }
    }
  }
  var ri = null;
  function QS(t) {
    var e = t.transitionTypes;
    return t.transitionTypes = null, e;
  }
  var vi = null, Kf = 0, Sn = 0, fu = null;
  function XS(t, e) {
    if (vi === null) {
      var a = vi = [];
      Kf = 0, Sn = Od(), fu = {
        status: "pending",
        value: void 0,
        then: function(l) {
          a.push(l);
        }
      };
    }
    return Kf++, e.then(Fh, Fh), e;
  }
  function Fh() {
    if (--Kf === 0 && (ri = null, vi !== null)) {
      fu !== null && (fu.status = "fulfilled");
      var t = vi;
      vi = null, Sn = 0, fu = null;
      for (var e = 0; e < t.length; e++) (0, t[e])();
    }
  }
  function VS(t, e) {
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
  var Ih = G.S;
  G.S = function(t, e) {
    if (gy = Ae(), typeof e == "object" && e !== null && typeof e.then == "function" && XS(t, e), ri !== null)
      for (var a = Eu; a !== null; )
        Wh(a, ri), a = a.next;
    if (a = t.types, a !== null) {
      for (var l = Eu; l !== null; )
        Wh(l, a), l = l.next;
      if (Sn !== 0) {
        l = ri, l === null && (l = ri = []);
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.indexOf(u) === -1 && l.push(u);
        }
      }
    }
    Ih !== null && Ih(t, e);
  };
  var hn = ka(null);
  function Pr() {
    var t = hn.current;
    return t !== null ? t : pt.pooledCache;
  }
  function Po(t, e) {
    e === null ? Tt(hn, hn.current) : Tt(hn, e.pool);
  }
  function tg() {
    var t = Pr();
    return t === null ? null : { parent: xt._currentValue, pool: t };
  }
  var Mu = Error(N(460)), td = Error(N(474)), Jc = Error(N(542)), wc = { then: function() {
  } };
  function Ph(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function eg(t, e, a) {
    switch (a = t[a], a === void 0 ? t.push(e) : a !== e && (e.then(Ta, Ta), e = a), e.status) {
      case "fulfilled":
        return e.value;
      case "rejected":
        throw t = e.reason, ep(t), t === void 0 && !("reason" in e) ? Error(N(600)) : t;
      default:
        if (typeof e.status == "string") e.then(Ta, Ta);
        else {
          if (t = pt, t !== null && 100 < t.shellSuspendCounter)
            throw Error(N(482));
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
            throw t = e.reason, ep(t), t;
        }
        throw pn = e, Mu;
    }
  }
  function cn(t) {
    try {
      var e = t._init;
      return e(t._payload);
    } catch (a) {
      throw a !== null && typeof a == "object" && typeof a.then == "function" ? (pn = a, Mu) : a;
    }
  }
  var pn = null;
  function tp() {
    if (pn === null) throw Error(N(459));
    var t = pn;
    return pn = null, t;
  }
  function ep(t) {
    if (t === Mu || t === Jc)
      throw Error(N(483));
  }
  var ru = null, Mi = 0;
  function Uo(t) {
    var e = Mi;
    return Mi += 1, ru === null && (ru = []), eg(ru, t, e);
  }
  function pl(t, e) {
    e = e.props.ref, t.ref = e !== void 0 ? e : null;
  }
  function Ho(t, e) {
    throw e.$$typeof === zb ? Error(N(525)) : (t = Object.prototype.toString.call(e), Error(
      N(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(e).join(", ") + "}" : t
      )
    ));
  }
  function ag(t) {
    function e(m, r) {
      if (t) {
        var v = m.deletions;
        v === null ? (m.deletions = [r], m.flags |= 16) : v.push(r);
      }
    }
    function a(m, r) {
      if (!t) return null;
      for (; r !== null; )
        e(m, r), r = r.sibling;
      return null;
    }
    function l(m) {
      for (var r = /* @__PURE__ */ new Map(); m !== null; )
        m.key === null ? r.set(m.index, m) : r.set(m.key, m), m = m.sibling;
      return r;
    }
    function n(m, r) {
      return m = Va(m, r), m.index = 0, m.sibling = null, m;
    }
    function u(m, r, v) {
      return m.index = v, t ? (v = m.alternate, v !== null ? (v = v.index, v < r ? (m.flags |= 2, r) : v) : (m.flags |= 134217730, r)) : (m.flags |= 1048576, r);
    }
    function i(m) {
      return t && m.alternate === null && (m.flags |= 134217730), m;
    }
    function o(m, r, v, y) {
      return r === null || r.tag !== 6 ? (r = of(v, m.mode, y), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function c(m, r, v, y) {
      var O = v.type;
      return O === Wn ? (m = f(
        m,
        r,
        v.props.children,
        y,
        v.key
      ), pl(m, v), m) : r !== null && (r.elementType === O || typeof O == "object" && O !== null && O.$$typeof === yl && cn(O) === r.type) ? (r = n(r, v.props), pl(r, v), r.return = m, r) : (r = Fo(
        v.type,
        v.key,
        v.props,
        null,
        m.mode,
        y
      ), pl(r, v), r.return = m, r);
    }
    function s(m, r, v, y) {
      return r === null || r.tag !== 4 || r.stateNode.containerInfo !== v.containerInfo || r.stateNode.implementation !== v.implementation ? (r = cf(v, m.mode, y), r.return = m, r) : (r = n(r, v.children || []), r.return = m, r);
    }
    function f(m, r, v, y, O) {
      return r === null || r.tag !== 7 ? (r = mn(
        v,
        m.mode,
        y,
        O
      ), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function p(m, r, v) {
      if (typeof r == "string" && r !== "" || typeof r == "number" || typeof r == "bigint")
        return r = of(
          "" + r,
          m.mode,
          v
        ), r.return = m, r;
      if (typeof r == "object" && r !== null) {
        switch (r.$$typeof) {
          case Oo:
            return v = Fo(
              r.type,
              r.key,
              r.props,
              null,
              m.mode,
              v
            ), pl(v, r), v.return = m, v;
          case ci:
            return r = cf(
              r,
              m.mode,
              v
            ), r.return = m, r;
          case yl:
            return r = cn(r), p(m, r, v);
        }
        if (si(r) || ai(r))
          return r = mn(
            r,
            m.mode,
            v,
            null
          ), r.return = m, r;
        if (typeof r.then == "function")
          return p(m, Uo(r), v);
        if (r.$$typeof === wa)
          return p(
            m,
            Ro(m, r),
            v
          );
        Ho(m, r);
      }
      return null;
    }
    function d(m, r, v, y) {
      var O = r !== null ? r.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return O !== null ? null : o(m, r, "" + v, y);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Oo:
            return v.key === O ? c(m, r, v, y) : null;
          case ci:
            return v.key === O ? s(m, r, v, y) : null;
          case yl:
            return v = cn(v), d(m, r, v, y);
        }
        if (si(v) || ai(v))
          return O !== null ? null : f(m, r, v, y, null);
        if (typeof v.then == "function")
          return d(
            m,
            r,
            Uo(v),
            y
          );
        if (v.$$typeof === wa)
          return d(
            m,
            r,
            Ro(m, v),
            y
          );
        Ho(m, v);
      }
      return null;
    }
    function h(m, r, v, y, O) {
      if (typeof y == "string" && y !== "" || typeof y == "number" || typeof y == "bigint")
        return m = m.get(v) || null, o(r, m, "" + y, O);
      if (typeof y == "object" && y !== null) {
        switch (y.$$typeof) {
          case Oo:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, c(r, m, y, O);
          case ci:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, s(r, m, y, O);
          case yl:
            return y = cn(y), h(
              m,
              r,
              v,
              y,
              O
            );
        }
        if (si(y) || ai(y))
          return m = m.get(v) || null, f(r, m, y, O, null);
        if (typeof y.then == "function")
          return h(
            m,
            r,
            v,
            Uo(y),
            O
          );
        if (y.$$typeof === wa)
          return h(
            m,
            r,
            v,
            Ro(r, y),
            O
          );
        Ho(r, y);
      }
      return null;
    }
    function b(m, r, v, y) {
      for (var O = null, U = null, B = r, A = r = 0, ft = null; B !== null && A < v.length; A++) {
        B.index > A ? (ft = B, B = null) : ft = B.sibling;
        var D = d(
          m,
          B,
          v[A],
          y
        );
        if (D === null) {
          B === null && (B = ft);
          break;
        }
        t && B && D.alternate === null && e(m, B), r = u(D, r, A), U === null ? O = D : U.sibling = D, U = D, B = ft;
      }
      if (A === v.length)
        return a(m, B), K && Qa(m, A), O;
      if (B === null) {
        for (; A < v.length; A++)
          B = p(m, v[A], y), B !== null && (r = u(
            B,
            r,
            A
          ), U === null ? O = B : U.sibling = B, U = B);
        return K && Qa(m, A), O;
      }
      for (B = l(B); A < v.length; A++)
        ft = h(
          B,
          m,
          A,
          v[A],
          y
        ), ft !== null && (t && (D = ft.alternate, D !== null && B.delete(D.key === null ? A : D.key)), r = u(
          ft,
          r,
          A
        ), U === null ? O = ft : U.sibling = ft, U = ft);
      return t && B.forEach(function(tt) {
        return e(m, tt);
      }), K && Qa(m, A), O;
    }
    function T(m, r, v, y) {
      if (v == null) throw Error(N(151));
      for (var O = null, U = null, B = r, A = r = 0, ft = null, D = v.next(); B !== null && !D.done; A++, D = v.next()) {
        B.index > A ? (ft = B, B = null) : ft = B.sibling;
        var tt = d(m, B, D.value, y);
        if (tt === null) {
          B === null && (B = ft);
          break;
        }
        t && B && tt.alternate === null && e(m, B), r = u(tt, r, A), U === null ? O = tt : U.sibling = tt, U = tt, B = ft;
      }
      if (D.done)
        return a(m, B), K && Qa(m, A), O;
      if (B === null) {
        for (; !D.done; A++, D = v.next())
          D = p(m, D.value, y), D !== null && (r = u(D, r, A), U === null ? O = D : U.sibling = D, U = D);
        return K && Qa(m, A), O;
      }
      for (B = l(B); !D.done; A++, D = v.next())
        D = h(B, m, A, D.value, y), D !== null && (t && (ft = D.alternate, ft !== null && B.delete(
          ft.key === null ? A : ft.key
        )), r = u(D, r, A), U === null ? O = D : U.sibling = D, U = D);
      return t && B.forEach(function(ce) {
        return e(m, ce);
      }), K && Qa(m, A), O;
    }
    function R(m, r, v, y) {
      if (typeof v == "object" && v !== null && v.type === Wn && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Oo:
            t: {
              for (var O = v.key; r !== null; ) {
                if (r.key === O) {
                  if (O = v.type, O === Wn) {
                    if (r.tag === 7) {
                      a(
                        m,
                        r.sibling
                      ), y = n(
                        r,
                        v.props.children
                      ), pl(y, v), y.return = m, m = y;
                      break t;
                    }
                  } else if (r.elementType === O || typeof O == "object" && O !== null && O.$$typeof === yl && cn(O) === r.type) {
                    a(
                      m,
                      r.sibling
                    ), y = n(r, v.props), pl(y, v), y.return = m, m = y;
                    break t;
                  }
                  a(m, r);
                  break;
                } else e(m, r);
                r = r.sibling;
              }
              v.type === Wn ? (y = mn(
                v.props.children,
                m.mode,
                y,
                v.key
              ), pl(y, v), y.return = m, m = y) : (y = Fo(
                v.type,
                v.key,
                v.props,
                null,
                m.mode,
                y
              ), pl(y, v), y.return = m, m = y);
            }
            return i(m);
          case ci:
            t: {
              for (O = v.key; r !== null; ) {
                if (r.key === O)
                  if (r.tag === 4 && r.stateNode.containerInfo === v.containerInfo && r.stateNode.implementation === v.implementation) {
                    a(
                      m,
                      r.sibling
                    ), y = n(r, v.children || []), y.return = m, m = y;
                    break t;
                  } else {
                    a(m, r);
                    break;
                  }
                else e(m, r);
                r = r.sibling;
              }
              y = cf(v, m.mode, y), y.return = m, m = y;
            }
            return i(m);
          case yl:
            return v = cn(v), R(
              m,
              r,
              v,
              y
            );
        }
        if (si(v))
          return b(
            m,
            r,
            v,
            y
          );
        if (ai(v)) {
          if (O = ai(v), typeof O != "function") throw Error(N(150));
          return v = O.call(v), T(
            m,
            r,
            v,
            y
          );
        }
        if (typeof v.then == "function")
          return R(
            m,
            r,
            Uo(v),
            y
          );
        if (v.$$typeof === wa)
          return R(
            m,
            r,
            Ro(m, v),
            y
          );
        Ho(m, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, r !== null && r.tag === 6 ? (a(m, r.sibling), y = n(r, v), y.return = m, m = y) : (a(m, r), y = of(v, m.mode, y), y.return = m, m = y), i(m)) : a(m, r);
    }
    return function(m, r, v, y) {
      try {
        Mi = 0;
        var O = R(
          m,
          r,
          v,
          y
        );
        return ru = null, O;
      } catch (B) {
        if (B === Mu || B === Jc) throw B;
        var U = be(29, B, null, m.mode);
        return U.lanes = y, U.return = m, U;
      }
    };
  }
  var Nn = ag(!0), lg = ag(!1), bl = !1;
  function ed(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function Jf(t, e) {
    t = t.updateQueue, e.updateQueue === t && (e.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function kl(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function Al(t, e, a) {
    var l = t.updateQueue;
    if (l === null) return null;
    if (l = l.shared, (ut & 2) !== 0) {
      var n = l.pending;
      return n === null ? e.next = e : (e.next = n.next, n.next = e), l.pending = e, e = yc(t), Kv(t, null, a), e;
    }
    return $c(t, l, e, a), yc(t);
  }
  function gi(t, e, a) {
    if (e = e.updateQueue, e !== null && (e = e.shared, (a & 4194048) !== 0)) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Sv(t, a);
    }
  }
  function ff(t, e) {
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
  var Wf = !1;
  function yi() {
    if (Wf) {
      var t = fu;
      if (t !== null) throw t;
    }
  }
  function bi(t, e, a, l) {
    Wf = !1;
    var n = t.updateQueue;
    bl = !1;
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
        if (h ? (P & d) === d : (l & d) === d) {
          d !== 0 && d === Sn && (Wf = !0), f !== null && (f = f.next = {
            lane: 0,
            tag: o.tag,
            payload: o.payload,
            callback: null,
            next: null
          });
          t: {
            var b = t, T = o;
            d = e;
            var R = a;
            switch (T.tag) {
              case 1:
                if (b = T.payload, typeof b == "function") {
                  p = b.call(R, p, d);
                  break t;
                }
                p = b;
                break t;
              case 3:
                b.flags = b.flags & -65537 | 128;
              case 0:
                if (b = T.payload, d = typeof b == "function" ? b.call(R, p, d) : b, d == null) break t;
                p = vt({}, p, d);
                break t;
              case 2:
                bl = !0;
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
      f === null && (c = p), n.baseState = c, n.firstBaseUpdate = s, n.lastBaseUpdate = f, u === null && (n.shared.lanes = 0), Yl |= i, t.lanes = i, t.memoizedState = p;
    }
  }
  function ng(t, e) {
    if (typeof t != "function")
      throw Error(N(191, t));
    t.call(e);
  }
  function ug(t, e) {
    var a = t.callbacks;
    if (a !== null)
      for (t.callbacks = null, t = 0; t < a.length; t++)
        ng(a[t], e);
  }
  var Ll = ka(null), Tc = ka(0);
  function ap(t, e) {
    t = Ia, Tt(Tc, t), Tt(Ll, e), Ia = t | e.baseLanes;
  }
  function Ff() {
    Tt(Tc, Ia), Tt(Ll, Ll.current);
  }
  function ad() {
    Ia = Tc.current, It(Ll), It(Tc);
  }
  var ee = ka(null), ue = null;
  function Dl(t) {
    var e = t.alternate;
    Tt(Pt, Pt.current & 1), Tt(ee, t), ue === null && (e === null || Ll.current !== null || e.memoizedState !== null) && (ue = t);
  }
  function If(t) {
    Tt(Pt, Pt.current), Tt(ee, t), ue === null && (ue = t);
  }
  function ig(t) {
    t.tag === 22 ? (Tt(Pt, Pt.current), Tt(ee, t), ue === null && (ue = t)) : Ml();
  }
  function Ml() {
    Tt(Pt, Pt.current), Tt(ee, ee.current);
  }
  function _e(t) {
    It(ee), ue === t && (ue = null), It(Pt);
  }
  var Pt = ka(0);
  function Bi(t, e) {
    Tt(ee, ee.current), Tt(Pt, e);
  }
  function ld(t) {
    It(Pt), It(ee), ue === t && (ue = null);
  }
  function Ec(t) {
    for (var e = t; e !== null; ) {
      if (e.tag === 13) {
        var a = e.memoizedState;
        if (a !== null && (a = a.dehydrated, a === null || Mr(a) || Ad(a)))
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
  var Ja = 0, Z = null, ht = null, Ht = null, zc = !1, du = !1, wn = !1, Oc = 0, Ri = 0, mu = null, ZS = 0;
  function Mt() {
    throw Error(N(321));
  }
  function nd(t, e) {
    if (e === null) return !1;
    for (var a = 0; a < e.length && a < t.length; a++)
      if (!Re(t[a], e[a])) return !1;
    return !0;
  }
  function ud(t, e, a, l, n, u) {
    return Ja = u, Z = e, e.memoizedState = null, e.updateQueue = null, e.lanes = 0, G.H = t === null || t.memoizedState === null ? xg : qg, wn = !1, u = a(l, n), wn = !1, du && (u = cg(
      e,
      a,
      l,
      n
    )), og(t), u;
  }
  function og(t) {
    G.H = _c;
    var e = ht !== null && ht.next !== null;
    if (Ja = 0, Ht = ht = Z = null, zc = !1, Ri = 0, mu = null, e) throw Error(N(300));
    t === null || qt || (t = t.dependencies, t !== null && Nc(t) && (qt = !0));
  }
  function cg(t, e, a, l) {
    Z = t;
    var n = 0;
    do {
      if (du && (mu = null), Ri = 0, du = !1, 25 <= n) throw Error(N(301));
      if (n += 1, Ht = ht = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      G.H = tN, u = e(a, l);
    } while (du);
    return u;
  }
  function $S() {
    var t = G.H, e = t.useState()[0];
    return e = typeof e.then == "function" ? Ji(e) : e, t = t.useState()[0], (ht !== null ? ht.memoizedState : null) !== t && (Z.flags |= 1024), e;
  }
  function id() {
    var t = Oc !== 0;
    return Oc = 0, t;
  }
  function od(t, e, a) {
    e.updateQueue = t.updateQueue, e.flags &= -2053, t.lanes &= ~a;
  }
  function cd(t) {
    if (zc) {
      for (t = t.memoizedState; t !== null; ) {
        var e = t.queue;
        e !== null && (e.pending = null), t = t.next;
      }
      zc = !1;
    }
    Ja = 0, Ht = ht = Z = null, du = !1, Ri = Oc = 0, mu = null;
  }
  function me() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Ht === null ? Z.memoizedState = Ht = t : Ht = Ht.next = t, Ht;
  }
  function Rt() {
    if (ht === null) {
      var t = Z.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = ht.next;
    var e = Ht === null ? Z.memoizedState : Ht.next;
    if (e !== null)
      Ht = e, ht = t;
    else {
      if (t === null)
        throw Z.alternate === null ? Error(N(467)) : Error(N(310));
      ht = t, t = {
        memoizedState: ht.memoizedState,
        baseState: ht.baseState,
        baseQueue: ht.baseQueue,
        queue: ht.queue,
        next: null
      }, Ht === null ? Z.memoizedState = Ht = t : Ht = Ht.next = t;
    }
    return Ht;
  }
  function Wc() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function Ji(t) {
    var e = Ri;
    return Ri += 1, mu === null && (mu = []), t = eg(mu, t, e), e = Z, (Ht === null ? e.memoizedState : Ht.next) === null && (e = e.alternate, G.H = e === null || e.memoizedState === null ? xg : qg), t;
  }
  function Fc(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return Ji(t);
      if (t.$$typeof === Cb) return;
      if (t.$$typeof === wa) return Ft(t);
    }
    throw Error(N(438, String(t)));
  }
  function sd(t) {
    var e = null, a = Z.updateQueue;
    if (a !== null && (e = a.memoCache), e == null) {
      var l = Z.alternate;
      l !== null && (l = l.updateQueue, l !== null && (l = l.memoCache, l != null && (e = {
        data: l.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (e == null && (e = { data: [], index: 0 }), a === null && (a = Wc(), Z.updateQueue = a), a.memoCache = e, a = e.data[e.index], a === void 0)
      for (a = e.data[e.index] = Array(t), l = 0; l < t; l++)
        a[l] = _b;
    return e.index++, a;
  }
  function Wa(t, e) {
    return typeof e == "function" ? e(t) : e;
  }
  function tc(t) {
    var e = Rt();
    return fd(e, ht, t);
  }
  function fd(t, e, a) {
    var l = t.queue;
    if (l === null) throw Error(N(311));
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
        var p = s.lane & -536870913;
        if (p !== s.lane ? (P & p) === p : (Ja & p) === p) {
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
            }), p === Sn && (f = !0);
          else if ((Ja & d) === d) {
            s = s.next, d === Sn && (f = !0);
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
            }, c === null ? (o = c = p, i = u) : c = c.next = p, Z.lanes |= d, Yl |= d;
          p = s.action, wn && a(u, p), u = s.hasEagerState ? s.eagerState : a(u, p);
        } else
          d = {
            lane: p,
            revertLane: s.revertLane,
            gesture: s.gesture,
            action: s.action,
            hasEagerState: s.hasEagerState,
            eagerState: s.eagerState,
            next: null
          }, c === null ? (o = c = d, i = u) : c = c.next = d, Z.lanes |= p, Yl |= p;
        s = s.next;
      } while (s !== null && s !== e);
      if (c === null ? i = u : c.next = o, !Re(u, t.memoizedState) && (qt = !0, f && (a = fu, a !== null)))
        throw a;
      t.memoizedState = u, t.baseState = i, t.baseQueue = c, l.lastRenderedState = u;
    }
    return n === null && (l.lanes = 0), [t.memoizedState, l.dispatch];
  }
  function rf(t) {
    var e = Rt(), a = e.queue;
    if (a === null) throw Error(N(311));
    a.lastRenderedReducer = t;
    var l = a.dispatch, n = a.pending, u = e.memoizedState;
    if (n !== null) {
      a.pending = null;
      var i = n = n.next;
      do
        u = t(u, i.action), i = i.next;
      while (i !== n);
      Re(u, e.memoizedState) || (qt = !0), e.memoizedState = u, e.baseQueue === null && (e.baseState = u), a.lastRenderedState = u;
    }
    return [u, l];
  }
  function sg(t, e, a) {
    var l = Z, n = Rt(), u = K;
    if (u) {
      if (a === void 0) throw Error(N(407));
      a = a();
    } else a = e();
    var i = !Re(
      (ht || n).memoizedState,
      a
    );
    if (i && (n.memoizedState = a, qt = !0), n = n.queue, rd(dg.bind(null, l, n, t), [
      t
    ]), t = n.getSnapshot !== e || i || Ht !== null && (Ht.memoizedState.tag & 1) !== 0, Su(
      t ? 9 : 8,
      { destroy: void 0 },
      rg.bind(null, l, n, a, e),
      null
    ), t) {
      if (l.flags |= 2048, pt === null) throw Error(N(349));
      u || (Ja & 127) !== 0 || fg(l, e, a);
    }
    return a;
  }
  function fg(t, e, a) {
    t.flags |= 16384, t = { getSnapshot: e, value: a }, e = Z.updateQueue, e === null ? (e = Wc(), Z.updateQueue = e, e.stores = [t]) : (a = e.stores, a === null ? e.stores = [t] : a.push(t));
  }
  function rg(t, e, a, l) {
    e.value = a, e.getSnapshot = l, mg(e) && hg(t);
  }
  function dg(t, e, a) {
    return a(function() {
      mg(e) && hg(t);
    });
  }
  function mg(t) {
    var e = t.getSnapshot;
    t = t.value;
    try {
      var a = e();
      return !Re(t, a);
    } catch {
      return !0;
    }
  }
  function hg(t) {
    var e = Cn(t, 2);
    e !== null && Se(e, t, 2);
  }
  function Pf(t) {
    var e = me();
    if (typeof t == "function") {
      var a = t;
      if (t = a(), wn) {
        Nl(!0);
        try {
          a();
        } finally {
          Nl(!1);
        }
      }
    }
    return e.memoizedState = e.baseState = t, e.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: Wa,
      lastRenderedState: t
    }, e;
  }
  function pg(t, e, a, l) {
    return t.baseState = a, fd(
      t,
      ht,
      typeof l == "function" ? l : Wa
    );
  }
  function KS(t, e, a, l, n) {
    if (Pc(t)) throw Error(N(485));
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
      G.T !== null ? a(!0) : u.isTransition = !1, l(u), a = e.pending, a === null ? (u.next = e.pending = u, vg(e, u)) : (u.next = a.next, e.pending = a.next = u);
    }
  }
  function vg(t, e) {
    var a = e.action, l = e.payload, n = t.state;
    if (e.isTransition) {
      var u = G.T, i = {};
      i.types = u !== null ? u.types : null, G.T = i;
      try {
        var o = a(n, l), c = G.S;
        c !== null && c(i, o), lp(t, e, o);
      } catch (s) {
        tr(t, e, s);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), G.T = u;
      }
    } else
      try {
        u = a(n, l), lp(t, e, u);
      } catch (s) {
        tr(t, e, s);
      }
  }
  function lp(t, e, a) {
    a !== null && typeof a == "object" && typeof a.then == "function" ? a.then(
      function(l) {
        np(t, e, l);
      },
      function(l) {
        return tr(t, e, l);
      }
    ) : np(t, e, a);
  }
  function np(t, e, a) {
    e.status = "fulfilled", e.value = a, gg(e), t.state = a, e = t.pending, e !== null && (a = e.next, a === e ? t.pending = null : (a = a.next, e.next = a, vg(t, a)));
  }
  function tr(t, e, a) {
    var l = t.pending;
    if (t.pending = null, l !== null) {
      l = l.next;
      do
        e.status = "rejected", e.reason = a, gg(e), e = e.next;
      while (e !== l);
    }
    t.action = null;
  }
  function gg(t) {
    t = t.listeners;
    for (var e = 0; e < t.length; e++) (0, t[e])();
  }
  function yg(t, e) {
    return e;
  }
  function up(t, e) {
    if (K) {
      var a = pt.formState;
      if (a !== null) {
        t: {
          var l = Z;
          if (K) {
            if (wt) {
              e: {
                for (var n = wt, u = Ze; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break e;
                  }
                  if (n = $e(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break e;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                wt = $e(
                  n.nextSibling
                ), l = n.data === "F!";
                break t;
              }
            }
            ql(l);
          }
          l = !1;
        }
        l && (e = a[0]);
      }
    }
    return a = me(), a.memoizedState = a.baseState = e, l = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: yg,
      lastRenderedState: e
    }, a.queue = l, a = Rg.bind(
      null,
      Z,
      l
    ), l.dispatch = a, l = Pf(!1), u = pd.bind(
      null,
      Z,
      !1,
      l.queue
    ), l = me(), n = {
      state: e,
      dispatch: null,
      action: t,
      pending: null
    }, l.queue = n, a = KS.bind(
      null,
      Z,
      n,
      u,
      a
    ), n.dispatch = a, l.memoizedState = t, [e, a, !1];
  }
  function ip(t) {
    var e = Rt();
    return bg(e, ht, t);
  }
  function bg(t, e, a) {
    if (e = fd(
      t,
      e,
      yg
    )[0], t = tc(Wa)[0], typeof e == "object" && e !== null && typeof e.then == "function")
      try {
        var l = Ji(e);
      } catch (i) {
        throw i === Mu ? Jc : i;
      }
    else l = e;
    e = Rt();
    var n = e.queue, u = n.dispatch;
    return a !== e.memoizedState && (Z.flags |= 2048, Su(
      9,
      { destroy: void 0 },
      JS.bind(null, n, a),
      null
    )), [l, u, t];
  }
  function JS(t, e) {
    t.action = e;
  }
  function op(t) {
    var e = Rt(), a = ht;
    if (a !== null)
      return bg(e, a, t);
    Rt(), e = e.memoizedState, a = Rt();
    var l = a.queue.dispatch;
    return a.memoizedState = t, [e, l, !1];
  }
  function Su(t, e, a, l) {
    return t = { tag: t, create: a, deps: l, inst: e, next: null }, e = Z.updateQueue, e === null && (e = Wc(), Z.updateQueue = e), a = e.lastEffect, a === null ? e.lastEffect = t.next = t : (l = a.next, a.next = t, t.next = l, e.lastEffect = t), t;
  }
  function Sg() {
    return Rt().memoizedState;
  }
  function ec(t, e, a, l) {
    var n = me();
    Z.flags |= t, n.memoizedState = Su(
      1 | e,
      { destroy: void 0 },
      a,
      l === void 0 ? null : l
    );
  }
  function Ic(t, e, a, l) {
    var n = Rt();
    l = l === void 0 ? null : l;
    var u = n.memoizedState.inst;
    ht !== null && l !== null && nd(l, ht.memoizedState.deps) ? n.memoizedState = Su(e, u, a, l) : (Z.flags |= t, n.memoizedState = Su(
      1 | e,
      u,
      a,
      l
    ));
  }
  function cp(t, e) {
    ec(8390656, 8, t, e);
  }
  function rd(t, e) {
    Ic(2048, 8, t, e);
  }
  function WS(t) {
    Z.flags |= 4;
    var e = Z.updateQueue;
    if (e === null)
      e = Wc(), Z.updateQueue = e, e.events = [t];
    else {
      var a = e.events;
      a === null ? e.events = [t] : a.push(t);
    }
  }
  function Ng(t) {
    var e = Rt().memoizedState;
    return WS({ ref: e, nextImpl: t }), function() {
      if ((ut & 2) !== 0) throw Error(N(440));
      return e.impl.apply(void 0, arguments);
    };
  }
  function wg(t, e) {
    return Ic(4, 2, t, e);
  }
  function Tg(t, e) {
    return Ic(4, 4, t, e);
  }
  function Eg(t, e) {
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
  function zg(t, e, a) {
    a = a != null ? a.concat([t]) : null, Ic(4, 4, Eg.bind(null, e, t), a);
  }
  function dd() {
  }
  function Og(t, e) {
    var a = Rt();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    return e !== null && nd(e, l[1]) ? l[0] : (a.memoizedState = [t, e], t);
  }
  function _g(t, e) {
    var a = Rt();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    if (e !== null && nd(e, l[1]))
      return l[0];
    if (l = t(), wn) {
      Nl(!0);
      try {
        t();
      } finally {
        Nl(!1);
      }
    }
    return a.memoizedState = [l, e], l;
  }
  function md(t, e, a) {
    return a === void 0 || (Ja & 1073741824) !== 0 && (P & 261930) === 0 ? t.memoizedState = e : (t.memoizedState = a, t = by(), Z.lanes |= t, Yl |= t, a);
  }
  function Cg(t, e, a, l) {
    return Re(a, e) ? a : Ll.current !== null ? (t = md(t, a, l), Re(t, e) || (qt = !0), t) : (Ja & 106) === 0 || (Ja & 1073741824) !== 0 && (P & 261930) === 0 ? (qt = !0, t.memoizedState = a) : (t = by(), Z.lanes |= t, Yl |= t, e);
  }
  function kg(t, e, a, l, n) {
    var u = it.p;
    it.p = u !== 0 && 8 > u ? u : 8;
    var i = G.T, o = {};
    o.types = i !== null ? i.types : null, G.T = o, pd(t, !1, e, a);
    try {
      var c = n(), s = G.S;
      if (s !== null && s(o, c), c !== null && typeof c == "object" && typeof c.then == "function") {
        var f = VS(
          c,
          l
        );
        Si(
          t,
          e,
          f,
          Be(t)
        );
      } else
        Si(
          t,
          e,
          l,
          Be(t)
        );
    } catch (p) {
      Si(
        t,
        e,
        { then: function() {
        }, status: "rejected", reason: p },
        Be()
      );
    } finally {
      it.p = u, i !== null && o.types !== null && (i.types = o.types), G.T = i;
    }
  }
  function FS() {
  }
  function er(t, e, a, l) {
    if (t.tag !== 5) throw Error(N(476));
    var n = Ag(t).queue;
    kg(
      t,
      n,
      e,
      dn,
      a === null ? FS : function() {
        return Dg(t), a(l);
      }
    );
  }
  function Ag(t) {
    var e = t.memoizedState;
    if (e !== null) return e;
    e = {
      memoizedState: dn,
      baseState: dn,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: Wa,
        lastRenderedState: dn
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
        lastRenderedReducer: Wa,
        lastRenderedState: a
      },
      next: null
    }, t.memoizedState = e, t = t.alternate, t !== null && (t.memoizedState = e), e;
  }
  function Dg(t) {
    var e = Ag(t);
    e.next === null && (e = t.alternate.memoizedState), Si(
      t,
      e.next.queue,
      {},
      Be()
    );
  }
  function hd() {
    return Ft(_u);
  }
  function Mg() {
    return Rt().memoizedState;
  }
  function Bg() {
    return Rt().memoizedState;
  }
  function IS(t) {
    for (var e = t.return; e !== null; ) {
      switch (e.tag) {
        case 24:
        case 3:
          var a = Be();
          t = kl(a);
          var l = Al(e, t, a);
          l !== null && (Se(l, e, a), gi(l, e, a)), e = { cache: Ir() }, t.payload = e;
          return;
      }
      e = e.return;
    }
  }
  function PS(t, e, a) {
    var l = Be();
    a = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, Pc(t) ? Ug(e, a) : (a = Jr(t, e, a, l), a !== null && (Se(a, t, l), Hg(a, e, l)));
  }
  function Rg(t, e, a) {
    var l = Be();
    Si(t, e, a, l);
  }
  function Si(t, e, a, l) {
    var n = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (Pc(t)) Ug(e, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = e.lastRenderedReducer, u !== null))
        try {
          var i = e.lastRenderedState, o = u(i, a);
          if (n.hasEagerState = !0, n.eagerState = o, Re(o, i))
            return $c(t, e, n, 0), pt === null && Zc(), !1;
        } catch {
        }
      if (a = Jr(t, e, n, l), a !== null)
        return Se(a, t, l), Hg(a, e, l), !0;
    }
    return !1;
  }
  function pd(t, e, a, l) {
    if (l = {
      lane: 2,
      revertLane: Od(),
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, Pc(t)) {
      if (e) throw Error(N(479));
    } else
      e = Jr(
        t,
        a,
        l,
        2
      ), e !== null && Se(e, t, 2);
  }
  function Pc(t) {
    var e = t.alternate;
    return t === Z || e !== null && e === Z;
  }
  function Ug(t, e) {
    du = zc = !0;
    var a = t.pending;
    a === null ? e.next = e : (e.next = a.next, a.next = e), t.pending = e;
  }
  function Hg(t, e, a) {
    if ((a & 4194048) !== 0) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Sv(t, a);
    }
  }
  var _c = {
    readContext: Ft,
    use: Fc,
    useCallback: Mt,
    useContext: Mt,
    useEffect: Mt,
    useImperativeHandle: Mt,
    useLayoutEffect: Mt,
    useInsertionEffect: Mt,
    useMemo: Mt,
    useReducer: Mt,
    useRef: Mt,
    useState: Mt,
    useDebugValue: Mt,
    useDeferredValue: Mt,
    useTransition: Mt,
    useSyncExternalStore: Mt,
    useId: Mt,
    useHostTransitionStatus: Mt,
    useFormState: Mt,
    useActionState: Mt,
    useOptimistic: Mt,
    useMemoCache: Mt,
    useCacheRefresh: Mt,
    useEffectEvent: Mt
  }, xg = {
    readContext: Ft,
    use: Fc,
    useCallback: function(t, e) {
      return me().memoizedState = [
        t,
        e === void 0 ? null : e
      ], t;
    },
    useContext: Ft,
    useEffect: cp,
    useImperativeHandle: function(t, e, a) {
      a = a != null ? a.concat([t]) : null, ec(
        4194308,
        4,
        Eg.bind(null, e, t),
        a
      );
    },
    useLayoutEffect: function(t, e) {
      return ec(4194308, 4, t, e);
    },
    useInsertionEffect: function(t, e) {
      ec(4, 2, t, e);
    },
    useMemo: function(t, e) {
      var a = me();
      e = e === void 0 ? null : e;
      var l = t();
      if (wn) {
        Nl(!0);
        try {
          t();
        } finally {
          Nl(!1);
        }
      }
      return a.memoizedState = [l, e], l;
    },
    useReducer: function(t, e, a) {
      var l = me();
      if (a !== void 0) {
        var n = a(e);
        if (wn) {
          Nl(!0);
          try {
            a(e);
          } finally {
            Nl(!1);
          }
        }
      } else n = e;
      return l.memoizedState = l.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, l.queue = t, t = t.dispatch = PS.bind(
        null,
        Z,
        t
      ), [l.memoizedState, t];
    },
    useRef: function(t) {
      var e = me();
      return t = { current: t }, e.memoizedState = t;
    },
    useState: function(t) {
      t = Pf(t);
      var e = t.queue, a = Rg.bind(null, Z, e);
      return e.dispatch = a, [t.memoizedState, a];
    },
    useDebugValue: dd,
    useDeferredValue: function(t, e) {
      var a = me();
      return md(a, t, e);
    },
    useTransition: function() {
      var t = Pf(!1);
      return t = kg.bind(
        null,
        Z,
        t.queue,
        !0,
        !1
      ), me().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, e, a) {
      var l = Z, n = me();
      if (K) {
        if (a === void 0)
          throw Error(N(407));
        a = a();
      } else {
        if (a = e(), pt === null)
          throw Error(N(349));
        (P & 127) !== 0 || fg(l, e, a);
      }
      n.memoizedState = a;
      var u = { value: a, getSnapshot: e };
      return n.queue = u, cp(dg.bind(null, l, u, t), [
        t
      ]), l.flags |= 2048, Su(
        9,
        { destroy: void 0 },
        rg.bind(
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
      var t = me(), e = pt.identifierPrefix;
      if (K) {
        var a = za, l = Ea;
        a = (l & ~(1 << 32 - Me(l) - 1)).toString(32) + a, e = "_" + e + "R_" + a, a = Oc++, 0 < a && (e += "H" + a.toString(32)), e += "_";
      } else
        a = ZS++, e = "_" + e + "r_" + a.toString(32) + "_";
      return t.memoizedState = e;
    },
    useHostTransitionStatus: hd,
    useFormState: up,
    useActionState: up,
    useOptimistic: function(t) {
      var e = me();
      e.memoizedState = e.baseState = t;
      var a = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: null,
        lastRenderedState: null
      };
      return e.queue = a, e = pd.bind(
        null,
        Z,
        !0,
        a
      ), a.dispatch = e, [t, e];
    },
    useMemoCache: sd,
    useCacheRefresh: function() {
      return me().memoizedState = IS.bind(
        null,
        Z
      );
    },
    useEffectEvent: function(t) {
      var e = me(), a = { impl: t };
      return e.memoizedState = a, function() {
        if ((ut & 2) !== 0)
          throw Error(N(440));
        return a.impl.apply(void 0, arguments);
      };
    }
  }, qg = {
    readContext: Ft,
    use: Fc,
    useCallback: Og,
    useContext: Ft,
    useEffect: rd,
    useImperativeHandle: zg,
    useInsertionEffect: wg,
    useLayoutEffect: Tg,
    useMemo: _g,
    useReducer: tc,
    useRef: Sg,
    useState: function() {
      return tc(Wa);
    },
    useDebugValue: dd,
    useDeferredValue: function(t, e) {
      var a = Rt();
      return Cg(
        a,
        ht.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = tc(Wa)[0], e = Rt().memoizedState;
      return [
        typeof t == "boolean" ? t : Ji(t),
        e
      ];
    },
    useSyncExternalStore: sg,
    useId: Mg,
    useHostTransitionStatus: hd,
    useFormState: ip,
    useActionState: ip,
    useOptimistic: function(t, e) {
      var a = Rt();
      return pg(a, ht, t, e);
    },
    useMemoCache: sd,
    useCacheRefresh: Bg,
    useEffectEvent: Ng
  }, tN = {
    readContext: Ft,
    use: Fc,
    useCallback: Og,
    useContext: Ft,
    useEffect: rd,
    useImperativeHandle: zg,
    useInsertionEffect: wg,
    useLayoutEffect: Tg,
    useMemo: _g,
    useReducer: rf,
    useRef: Sg,
    useState: function() {
      return rf(Wa);
    },
    useDebugValue: dd,
    useDeferredValue: function(t, e) {
      var a = Rt();
      return ht === null ? md(a, t, e) : Cg(
        a,
        ht.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = rf(Wa)[0], e = Rt().memoizedState;
      return [
        typeof t == "boolean" ? t : Ji(t),
        e
      ];
    },
    useSyncExternalStore: sg,
    useId: Mg,
    useHostTransitionStatus: hd,
    useFormState: op,
    useActionState: op,
    useOptimistic: function(t, e) {
      var a = Rt();
      return ht !== null ? pg(a, ht, t, e) : (a.baseState = t, [t, a.queue.dispatch]);
    },
    useMemoCache: sd,
    useCacheRefresh: Bg,
    useEffectEvent: Ng
  };
  function df(t, e, a, l) {
    e = t.memoizedState, a = a(l, e), a = a == null ? e : vt({}, e, a), t.memoizedState = a, t.lanes === 0 && (t.updateQueue.baseState = a);
  }
  var ar = {
    enqueueSetState: function(t, e, a) {
      t = t._reactInternals;
      var l = Be(), n = kl(l);
      n.payload = e, a != null && (n.callback = a), e = Al(t, n, l), e !== null && (Se(e, t, l), gi(e, t, l));
    },
    enqueueReplaceState: function(t, e, a) {
      t = t._reactInternals;
      var l = Be(), n = kl(l);
      n.tag = 1, n.payload = e, a != null && (n.callback = a), e = Al(t, n, l), e !== null && (Se(e, t, l), gi(e, t, l));
    },
    enqueueForceUpdate: function(t, e) {
      t = t._reactInternals;
      var a = Be(), l = kl(a);
      l.tag = 2, e != null && (l.callback = e), e = Al(t, l, a), e !== null && (Se(e, t, a), gi(e, t, a));
    }
  };
  function sp(t, e, a, l, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(l, u, i) : e.prototype && e.prototype.isPureReactComponent ? !ki(a, l) || !ki(n, u) : !0;
  }
  function fp(t, e, a, l) {
    t = e.state, typeof e.componentWillReceiveProps == "function" && e.componentWillReceiveProps(a, l), typeof e.UNSAFE_componentWillReceiveProps == "function" && e.UNSAFE_componentWillReceiveProps(a, l), e.state !== t && ar.enqueueReplaceState(e, e.state, null);
  }
  function Tn(t, e) {
    var a = e;
    if ("ref" in e) {
      a = {};
      for (var l in e)
        l !== "ref" && (a[l] = e[l]);
    }
    if (t = t.defaultProps) {
      a === e && (a = vt({}, a));
      for (var n in t)
        a[n] === void 0 && (a[n] = t[n]);
    }
    return a;
  }
  function Lg(t) {
    gc(t);
  }
  function jg(t) {
    console.error(t);
  }
  function Yg(t) {
    gc(t);
  }
  function Cc(t, e) {
    try {
      var a = t.onUncaughtError;
      a(e.value, { componentStack: e.stack });
    } catch (l) {
      setTimeout(function() {
        throw l;
      });
    }
  }
  function rp(t, e, a) {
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
  function lr(t, e, a) {
    return a = kl(a), a.tag = 3, a.payload = { element: null }, a.callback = function() {
      Cc(t, e);
    }, a;
  }
  function Gg(t) {
    return t = kl(t), t.tag = 3, t;
  }
  function Qg(t, e, a, l) {
    var n = a.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = l.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        rp(e, a, l);
      };
    }
    var i = a.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      rp(e, a, l), typeof n != "function" && (Bl === null ? Bl = /* @__PURE__ */ new Set([this]) : Bl.add(this));
      var o = l.stack;
      this.componentDidCatch(l.value, {
        componentStack: o !== null ? o : ""
      });
    });
  }
  function eN(t, e, a, l, n) {
    if (a.flags |= 32768, l !== null && typeof l == "object" && typeof l.then == "function") {
      if (e = a.alternate, e !== null && yn(
        e,
        a,
        n,
        !0
      ), a = ee.current, a !== null) {
        switch (a.tag) {
          case 31:
          case 13:
          case 19:
            return ue === null ? Hc() : a.alternate === null && Bt === 0 && (Bt = 3), a.flags &= -257, a.flags |= 65536, a.lanes = n, l === wc ? a.flags |= 16384 : (e = a.updateQueue, e === null ? a.updateQueue = /* @__PURE__ */ new Set([l]) : e.add(l), bf(t, l, n)), !1;
          case 22:
            return a.flags |= 65536, l === wc ? a.flags |= 16384 : (e = a.updateQueue, e === null ? (e = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([l])
            }, a.updateQueue = e) : (a = e.retryQueue, a === null ? e.retryQueue = /* @__PURE__ */ new Set([l]) : a.add(l)), bf(t, l, n)), !1;
        }
        throw Error(N(435, a.tag));
      }
      return bf(t, l, n), Hc(), !1;
    }
    if (K)
      return e = ee.current, e !== null ? ((e.flags & 65536) === 0 && (e.flags |= 256), e.flags |= 65536, e.lanes = n, l !== Vf && (t = Error(N(422), { cause: l }), Di(Ve(t, a)))) : (l !== Vf && (e = Error(N(423), {
        cause: l
      }), Di(
        Ve(e, a)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, l = Ve(l, a), n = lr(
        t.stateNode,
        l,
        n
      ), ff(t, n), Bt !== 4 && (Bt = 2)), !1;
    var u = Error(N(520), { cause: l });
    if (u = Ve(u, a), Ei === null ? Ei = [u] : Ei.push(u), Bt !== 4 && (Bt = 2), e === null) return !0;
    l = Ve(l, a), a = e;
    do {
      switch (a.tag) {
        case 3:
          return a.flags |= 65536, t = n & -n, a.lanes |= t, t = lr(a.stateNode, l, t), ff(a, t), !1;
        case 1:
          if (e = a.type, u = a.stateNode, (a.flags & 128) === 0 && (typeof e.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (Bl === null || !Bl.has(u))))
            return a.flags |= 65536, n &= -n, a.lanes |= n, n = Gg(n), Qg(
              n,
              t,
              a,
              l
            ), ff(a, n), !1;
          break;
        case 22:
          if (a.memoizedState !== null)
            return a.flags |= 65536, !1;
      }
      a = a.return;
    } while (a !== null);
    return !1;
  }
  var vd = Error(N(461)), qt = !1;
  function Lt(t, e, a, l) {
    e.child = t === null ? lg(e, null, a, l) : Nn(
      e,
      t.child,
      a,
      l
    );
  }
  function dp(t, e, a, l, n) {
    a = a.render;
    var u = e.ref;
    if ("ref" in l) {
      var i = {};
      for (var o in l)
        o !== "ref" && (i[o] = l[o]);
    } else i = l;
    return bn(e), l = ud(
      t,
      e,
      a,
      i,
      u,
      n
    ), o = id(), t !== null && !qt ? (od(t, e, n), Fa(t, e, n)) : (K && o && Kc(e), e.flags |= 1, Lt(t, e, l, n), e.child);
  }
  function mp(t, e, a, l, n) {
    if (t === null) {
      var u = a.type;
      return typeof u == "function" && !Wr(u) && u.defaultProps === void 0 && a.compare === null ? (e.tag = 15, e.type = u, Xg(
        t,
        e,
        u,
        l,
        n
      )) : (t = Fo(
        a.type,
        null,
        l,
        e,
        e.mode,
        n
      ), t.ref = e.ref, t.return = e, e.child = t);
    }
    if (u = t.child, !yd(t, n)) {
      var i = u.memoizedProps;
      if (a = a.compare, a = a !== null ? a : ki, a(i, l) && t.ref === e.ref)
        return Fa(t, e, n);
    }
    return e.flags |= 1, t = Va(u, l), t.ref = e.ref, t.return = e, e.child = t;
  }
  function Xg(t, e, a, l, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (ki(u, l) && t.ref === e.ref)
        if (qt = !1, e.pendingProps = l = u, yd(t, n))
          (t.flags & 131072) !== 0 && (qt = !0);
        else
          return e.lanes = t.lanes, Fa(t, e, n);
    }
    return nr(
      t,
      e,
      a,
      l,
      n
    );
  }
  function Vg(t, e, a, l) {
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
        return hp(
          t,
          e,
          u,
          a,
          l
        );
      }
      if ((a & 536870912) !== 0)
        e.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && Po(
          e,
          u !== null ? u.cachePool : null
        ), u !== null ? ap(e, u) : Ff(), ig(e);
      else
        return l = e.lanes = 536870912, hp(
          t,
          e,
          u !== null ? u.baseLanes | a : a,
          a,
          l
        );
    } else
      u !== null ? (Po(e, u.cachePool), ap(e, u), Ml(), e.memoizedState = null) : (t !== null && Po(e, null), Ff(), Ml());
    return Lt(t, e, n, a), e.child;
  }
  function Ni(t, e) {
    return t !== null && t.tag === 22 || e.stateNode !== null || (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), e.sibling;
  }
  function hp(t, e, a, l, n) {
    var u = Pr();
    return u = u === null ? null : { parent: xt._currentValue, pool: u }, e.memoizedState = {
      baseLanes: a,
      cachePool: u
    }, t !== null && Po(e, null), Ff(), ig(e), t !== null && yn(t, e, l, !0), e.childLanes = n, null;
  }
  function ac(t, e) {
    return e = ts(
      { mode: e.mode, children: e.children },
      t.mode
    ), e.ref = t.ref, t.child = e, e.return = t, e;
  }
  function pp(t, e, a) {
    return Nn(e, t.child, null, a), t = ac(e, e.pendingProps), t.flags |= 2, _e(e), e.memoizedState = null, t;
  }
  function aN(t, e, a) {
    var l = e.pendingProps, n = (e.flags & 128) !== 0;
    if (e.flags &= -129, t === null) {
      if (K) {
        if (l.mode === "hidden")
          return t = ac(e, l), e.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, Ni(null, t);
        if (If(e), (t = wt) ? (t = Vy(
          t,
          Ze
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: xl !== null ? { id: Ea, overflow: za } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = Wv(t), a.return = e, e.child = a, Kt = e, wt = null)) : t = null, t === null) throw ql(e);
        return e.lanes = 536870912, null;
      }
      return ac(e, l);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (If(e), n)
        if (e.flags & 256)
          e.flags &= -257, e = pp(
            t,
            e,
            a
          );
        else if (e.memoizedState !== null)
          e.child = t.child, e.flags |= 128, e = null;
        else throw Error(N(558));
      else if (qt || yn(t, e, a, !1), n = (a & t.childLanes) !== 0, qt || n) {
        if (Ll.current === null) {
          if (l = pt, l !== null && (i = Nv(l, a), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, Cn(t, i), Se(l, t, i), vd;
          Hc();
        }
        e = pp(
          t,
          e,
          a
        );
      } else
        t = u.treeContext, wt = $e(i.nextSibling), Kt = e, K = !0, Cl = null, Ze = !1, t !== null && Iv(e, t), e = ac(e, l), e.flags |= 134221824;
      return e;
    }
    return t = Va(t.child, {
      mode: l.mode,
      children: l.children
    }), t.ref = e.ref, e.child = t, t.return = e, t;
  }
  function Zn(t, e) {
    var a = e.ref;
    if (a === null)
      t !== null && t.ref !== null && (e.flags |= 4194816);
    else {
      if (typeof a != "function" && typeof a != "object")
        throw Error(N(284));
      (t === null || t.ref !== a) && (e.flags |= 4194816);
    }
  }
  function nr(t, e, a, l, n) {
    return bn(e), a = ud(
      t,
      e,
      a,
      l,
      void 0,
      n
    ), l = id(), t !== null && !qt ? (od(t, e, n), Fa(t, e, n)) : (K && l && Kc(e), e.flags |= 1, Lt(t, e, a, n), e.child);
  }
  function vp(t, e, a, l, n, u) {
    return bn(e), e.updateQueue = null, a = cg(
      e,
      l,
      a,
      n
    ), og(t), l = id(), t !== null && !qt ? (od(t, e, u), Fa(t, e, u)) : (K && l && Kc(e), e.flags |= 1, Lt(t, e, a, u), e.child);
  }
  function gp(t, e, a, l, n) {
    if (bn(e), e.stateNode === null) {
      var u = lu, i = a.contextType;
      typeof i == "object" && i !== null && (u = Ft(i)), u = new a(l, u), e.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = ar, e.stateNode = u, u._reactInternals = e, u = e.stateNode, u.props = l, u.state = e.memoizedState, u.refs = {}, ed(e), i = a.contextType, u.context = typeof i == "object" && i !== null ? Ft(i) : lu, u.state = e.memoizedState, i = a.getDerivedStateFromProps, typeof i == "function" && (df(
        e,
        a,
        i,
        l
      ), u.state = e.memoizedState), typeof a.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && ar.enqueueReplaceState(u, u.state, null), bi(e, l, u, n), yi(), u.state = e.memoizedState), typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !0;
    } else if (t === null) {
      u = e.stateNode;
      var o = e.memoizedProps, c = Tn(a, o);
      u.props = c;
      var s = u.context, f = a.contextType;
      i = lu, typeof f == "object" && f !== null && (i = Ft(f));
      var p = a.getDerivedStateFromProps;
      f = typeof p == "function" || typeof u.getSnapshotBeforeUpdate == "function", o = e.pendingProps !== o, f || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (o || s !== i) && fp(
        e,
        u,
        l,
        i
      ), bl = !1;
      var d = e.memoizedState;
      u.state = d, bi(e, l, u, n), yi(), s = e.memoizedState, o || d !== s || bl ? (typeof p == "function" && (df(
        e,
        a,
        p,
        l
      ), s = e.memoizedState), (c = bl || sp(
        e,
        a,
        c,
        l,
        d,
        s,
        i
      )) ? (f || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (e.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), e.memoizedProps = l, e.memoizedState = s), u.props = l, u.state = s, u.context = i, l = c) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !1);
    } else {
      u = e.stateNode, Jf(t, e), i = e.memoizedProps, f = Tn(a, i), u.props = f, p = e.pendingProps, d = u.context, s = a.contextType, c = lu, typeof s == "object" && s !== null && (c = Ft(s)), o = a.getDerivedStateFromProps, (s = typeof o == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== p || d !== c) && fp(
        e,
        u,
        l,
        c
      ), bl = !1, d = e.memoizedState, u.state = d, bi(e, l, u, n), yi();
      var h = e.memoizedState;
      i !== p || d !== h || bl || t !== null && t.dependencies !== null && Nc(t.dependencies) ? (typeof o == "function" && (df(
        e,
        a,
        o,
        l
      ), h = e.memoizedState), (f = bl || sp(
        e,
        a,
        f,
        l,
        d,
        h,
        c
      ) || t !== null && t.dependencies !== null && Nc(t.dependencies)) ? (s || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(l, h, c), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        l,
        h,
        c
      )), typeof u.componentDidUpdate == "function" && (e.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (e.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), e.memoizedProps = l, e.memoizedState = h), u.props = l, u.state = h, u.context = c, l = f) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), l = !1);
    }
    return u = l, Zn(t, e), l = (e.flags & 128) !== 0, u || l ? (u = e.stateNode, a = l && typeof a.getDerivedStateFromError != "function" ? null : u.render(), e.flags |= 1, t !== null && l ? (e.child = Nn(
      e,
      t.child,
      null,
      n
    ), e.child = Nn(
      e,
      null,
      a,
      n
    )) : Lt(t, e, a, n), e.memoizedState = u.state, t = e.child) : t = Fa(
      t,
      e,
      n
    ), t;
  }
  function yp(t, e, a, l) {
    return gn(), e.flags |= 256, Lt(t, e, a, l), e.child;
  }
  var ur = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function ir(t) {
    return { baseLanes: t, cachePool: tg() };
  }
  function or(t, e, a) {
    return t = t !== null ? t.childLanes & ~a : 0, e && (t |= ke), t;
  }
  function Zg(t, e, a) {
    var l = e.pendingProps, n = !1, u = (e.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (Pt.current & 2) !== 0), i && (n = !0, e.flags &= -129), i = (e.flags & 32) !== 0, e.flags &= -33, t === null) {
      if (K) {
        if (n ? Dl(e) : Ml(), (t = wt) ? (t = Vy(
          t,
          Ze
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: xl !== null ? { id: Ea, overflow: za } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = Wv(t), a.return = e, e.child = a, Kt = e, wt = null)) : t = null, t === null) throw ql(e);
        return Ad(t) ? e.lanes = 32 : e.lanes = 536870912, null;
      }
      return u = l.children, l = l.fallback, n ? (Ml(), n = e.mode, u = ts(
        { mode: "hidden", children: u },
        n
      ), l = mn(
        l,
        n,
        a,
        null
      ), u.return = e, l.return = e, u.sibling = l, e.child = u, l = e.child, l.memoizedState = ir(a), l.childLanes = or(
        t,
        i,
        a
      ), e.memoizedState = ur, Ni(null, l)) : (Dl(e), gd(e, u));
    }
    var o = t.memoizedState;
    if (o !== null) {
      var c = o.dehydrated;
      if (c !== null)
        return lN(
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
    return n ? (Ml(), n = l.fallback, u = e.mode, o = t.child, c = o.sibling, l = Va(o, {
      mode: "hidden",
      children: l.children
    }), l.subtreeFlags = o.subtreeFlags & 1206910976, c !== null ? n = Va(c, n) : (n = mn(
      n,
      u,
      a,
      null
    ), n.flags |= 2), n.return = e, l.return = e, l.sibling = n, e.child = l, Ni(null, l), l = e.child, n = t.child.memoizedState, n === null ? n = ir(a) : (u = n.cachePool, u !== null ? (o = xt._currentValue, u = u.parent !== o ? { parent: o, pool: o } : u) : u = tg(), n = {
      baseLanes: n.baseLanes | a,
      cachePool: u
    }), l.memoizedState = n, l.childLanes = or(
      t,
      i,
      a
    ), e.memoizedState = ur, Ni(t.child, l)) : (Dl(e), a = t.child, t = a.sibling, a = Va(a, {
      mode: "visible",
      children: l.children
    }), a.return = e, a.sibling = null, t !== null && (i = e.deletions, i === null ? (e.deletions = [t], e.flags |= 16) : i.push(t)), e.child = a, e.memoizedState = null, a);
  }
  function gd(t, e) {
    return e = ts(
      { mode: "visible", children: e },
      t.mode
    ), e.return = t, t.child = e;
  }
  function ts(t, e) {
    return t = be(22, t, null, e), t.lanes = 0, t;
  }
  function xo(t, e, a) {
    return Nn(e, t.child, null, a), t = gd(
      e,
      e.pendingProps.children
    ), t.flags |= 2, e.memoizedState = null, t;
  }
  function lN(t, e, a, l, n, u, i, o) {
    if (a)
      return e.flags & 256 ? (Dl(e), e.flags &= -257, xo(
        t,
        e,
        o
      )) : e.memoizedState !== null ? (Ml(), e.child = t.child, e.flags |= 128, null) : (Ml(), u = n.fallback, i = e.mode, n = ts(
        { mode: "visible", children: n.children },
        i
      ), u = mn(
        u,
        i,
        o,
        null
      ), u.flags |= 2, n.return = e, u.return = e, n.sibling = u, e.child = n, Nn(e, t.child, null, o), n = e.child, n.memoizedState = ir(o), n.childLanes = or(
        t,
        l,
        o
      ), e.memoizedState = ur, Ni(null, n));
    if (Dl(e), Ad(u)) {
      if (l = u.nextSibling && u.nextSibling.dataset, l) var c = l.dgst;
      return l = c, l !== "" && (n = Error(N(419)), n.stack = "", n.digest = l, Di({ value: n, source: null, stack: null })), xo(
        t,
        e,
        o
      );
    }
    if (qt || yn(t, e, o, !1), l = (o & t.childLanes) !== 0, qt || l) {
      if (Ll.current !== null)
        return xo(
          t,
          e,
          o
        );
      if (l = pt, l !== null && (n = Nv(
        l,
        o
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, Cn(t, n), Se(l, t, n), vd;
      return Mr(u) || Hc(), xo(
        t,
        e,
        o
      );
    }
    return Mr(u) ? (e.flags |= 192, e.child = t.child, null) : (t = i.treeContext, wt = $e(u.nextSibling), Kt = e, K = !0, Cl = null, Ze = !1, t !== null && Iv(e, t), e = gd(
      e,
      n.children
    ), e.flags |= 134221824, e);
  }
  function bp(t, e, a) {
    t.lanes |= e;
    var l = t.alternate;
    l !== null && (l.lanes |= e), Io(t.return, e, a);
  }
  function Sp(t) {
    for (var e = null; t !== null; ) {
      var a = t.alternate;
      a !== null && Ec(a) === null && (e = t), t = t.sibling;
    }
    return e;
  }
  function qo(t, e, a, l, n, u) {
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
  function mf(t) {
    var e = t.child;
    for (t.child = null; e !== null; ) {
      var a = e.sibling;
      e.sibling = t.child, t.child = e, e = a;
    }
  }
  function cr(t, e, a) {
    var l = e.pendingProps, n = l.revealOrder, u = l.tail;
    l = l.children;
    var i = Pt.current;
    if (e.flags & 128)
      return Bi(e, i), null;
    var o = (i & 2) !== 0;
    if (o ? (i = i & 1 | 2, e.flags |= 128) : i &= 1, Bi(e, i), n === "backwards" && t !== null ? (mf(t), Lt(t, e, l, a), mf(t)) : Lt(t, e, l, a), l = K ? Ai : 0, !o && t !== null && (t.flags & 128) !== 0)
      t: for (t = e.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && bp(t, a, e);
        else if (t.tag === 19)
          bp(t, a, e);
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
        a = Sp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null, mf(e)), qo(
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
          if (t = n.alternate, t !== null && Ec(t) === null) {
            e.child = n;
            break;
          }
          t = n.sibling, n.sibling = a, a = n, n = t;
        }
        qo(
          e,
          !0,
          a,
          null,
          u,
          l
        );
        break;
      case "together":
        qo(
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
        a = Sp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null), qo(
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
  function Np(t, e, a) {
    var l = e.pendingProps;
    return Tl(e, e.type, l.value), Lt(t, e, l.children, a), e.child;
  }
  function Fa(t, e, a) {
    if (t !== null && (e.dependencies = t.dependencies), Yl |= e.lanes, (a & e.childLanes) === 0)
      if (t !== null) {
        if (yn(
          t,
          e,
          a,
          !1
        ), (a & e.childLanes) === 0)
          return null;
      } else return null;
    if (t !== null && e.child !== t.child)
      throw Error(N(153));
    if (e.child !== null) {
      for (t = e.child, a = Va(t, t.pendingProps), e.child = a, a.return = e; t.sibling !== null; )
        t = t.sibling, a = a.sibling = Va(t, t.pendingProps), a.return = e;
      a.sibling = null;
    }
    return e.child;
  }
  function yd(t, e) {
    return (t.lanes & e) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && Nc(t)));
  }
  function nN(t, e, a) {
    switch (e.tag) {
      case 3:
        mc(e, e.stateNode.containerInfo), Tl(e, xt, t.memoizedState.cache), gn();
        break;
      case 27:
      case 5:
        Uf(e);
        break;
      case 4:
        mc(e, e.stateNode.containerInfo);
        break;
      case 10:
        Tl(
          e,
          e.type,
          e.memoizedProps.value
        );
        break;
      case 31:
        if (e.memoizedState !== null)
          return e.flags |= 128, If(e), null;
        break;
      case 13:
        var l = e.memoizedState;
        if (l !== null) {
          if (l.dehydrated !== null)
            return Dl(e), e.flags |= 128, null;
          l = yn(
            t,
            e,
            a,
            !1
          );
          var n = e.child.childLanes;
          return l || (a & n) !== 0 ? Zg(t, e, a) : (Dl(e), t = Fa(
            t,
            e,
            a
          ), t !== null ? t.sibling : null);
        }
        Dl(e);
        break;
      case 19:
        if (e.flags & 128)
          return cr(
            t,
            e,
            a
          );
        if (n = (t.flags & 128) !== 0, l = (a & e.childLanes) !== 0, l || (yn(
          t,
          e,
          a,
          !1
        ), l = (a & e.childLanes) !== 0), n) {
          if (l)
            return cr(
              t,
              e,
              a
            );
          e.flags |= 128;
        }
        if (n = e.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), Bi(e, Pt.current), l) break;
        return null;
      case 22:
        return e.lanes = 0, Vg(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        Tl(e, xt, t.memoizedState.cache);
    }
    return Fa(t, e, a);
  }
  function $g(t, e, a) {
    if (t !== null)
      if (t.memoizedProps !== e.pendingProps)
        qt = !0;
      else {
        if (!yd(t, a) && (e.flags & 128) === 0)
          return qt = !1, nN(
            t,
            e,
            a
          );
        qt = (t.flags & 131072) !== 0;
      }
    else
      qt = !1, K && (e.flags & 1048576) !== 0 && Fv(e, Ai, e.index);
    switch (e.lanes = 0, e.tag) {
      case 16:
        t: {
          var l = e.pendingProps;
          if (t = cn(e.elementType), e.type = t, typeof t == "function")
            Wr(t) ? (l = Tn(t, l), e.tag = 1, e = gp(
              null,
              e,
              t,
              l,
              a
            )) : (e.tag = 0, e = nr(
              null,
              e,
              t,
              l,
              a
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === xr) {
                e.tag = 11, e = dp(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === qr) {
                e.tag = 14, e = mp(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === wa) {
                e.tag = 10, e.type = t, e = Np(
                  null,
                  e,
                  a
                );
                break t;
              }
            }
            throw e = Bf(t) || t, Error(N(306, e, ""));
          }
        }
        return e;
      case 0:
        return nr(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 1:
        return l = e.type, n = Tn(
          l,
          e.pendingProps
        ), gp(
          t,
          e,
          l,
          n,
          a
        );
      case 3:
        t: {
          if (mc(
            e,
            e.stateNode.containerInfo
          ), t === null) throw Error(N(387));
          l = e.pendingProps;
          var u = e.memoizedState;
          n = u.element, Jf(t, e), bi(e, l, null, a);
          var i = e.memoizedState;
          if (l = i.cache, Tl(e, xt, l), l !== u.cache && $f(
            e,
            [xt],
            a,
            !0
          ), yi(), l = i.element, u.isDehydrated)
            if (u = {
              element: l,
              isDehydrated: !1,
              cache: i.cache
            }, e.updateQueue.baseState = u, e.memoizedState = u, e.flags & 256) {
              e = yp(
                t,
                e,
                l,
                a
              );
              break t;
            } else if (l !== n) {
              n = Ve(
                Error(N(424)),
                e
              ), Di(n), e = yp(
                t,
                e,
                l,
                a
              );
              break t;
            } else
              for (t = e.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, wt = $e(t.firstChild), Kt = e, K = !0, Cl = null, Ze = !0, a = lg(
                e,
                null,
                l,
                a
              ), e.child = a; a; )
                a.flags = a.flags & -3 | 134221824, a = a.sibling;
          else {
            if (gn(), l === n) {
              e = Fa(
                t,
                e,
                a
              );
              break t;
            }
            Lt(t, e, l, a);
          }
          e = e.child;
        }
        return e;
      case 26:
        return Zn(t, e), t === null ? (a = Kp(
          e.type,
          null,
          e.pendingProps,
          null
        )) ? e.memoizedState = a : K || (e.stateNode = Hy(
          e.type,
          e.pendingProps,
          _l.current,
          e
        )) : e.memoizedState = Kp(
          e.type,
          t.memoizedProps,
          e.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return Uf(e), t === null && K && (l = e.stateNode = Zy(
          e.type,
          e.pendingProps,
          _l.current
        ), Kt = e, Ze = !0, n = wt, Ql(e.type) ? (Br = n, wt = $e(l.firstChild)) : wt = n), Lt(
          t,
          e,
          e.pendingProps.children,
          a
        ), Zn(t, e), t === null && (e.flags |= 4194304), e.child;
      case 5:
        return t === null && K && ((n = l = wt) && (l = WN(
          l,
          e.type,
          e.pendingProps,
          Ze
        ), l !== null ? (e.stateNode = l, Kt = e, wt = $e(l.firstChild), Ze = !1, n = !0) : n = !1), n || ql(e)), Uf(e), n = e.type, u = e.pendingProps, i = t !== null ? t.memoizedProps : null, l = u.children, kr(n, u) ? l = null : i !== null && kr(n, i) && (e.flags |= 32), e.memoizedState !== null && (n = ud(
          t,
          e,
          $S,
          null,
          null,
          a
        ), _u._currentValue = n), Zn(t, e), Lt(t, e, l, a), e.child;
      case 6:
        return t === null && K && ((t = a = wt) && (a = FN(
          a,
          e.pendingProps,
          Ze
        ), a !== null ? (e.stateNode = a, Kt = e, wt = null, t = !0) : t = !1), t || ql(e)), null;
      case 13:
        return Zg(t, e, a);
      case 4:
        return mc(
          e,
          e.stateNode.containerInfo
        ), l = e.pendingProps, t === null ? e.child = Nn(
          e,
          null,
          l,
          a
        ) : Lt(t, e, l, a), e.child;
      case 11:
        return dp(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 7:
        return l = e.pendingProps, Zn(t, e), Lt(t, e, l, a), e.child;
      case 8:
        return Lt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 12:
        return Lt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 10:
        return Np(t, e, a);
      case 9:
        return n = e.type._context, l = e.pendingProps.children, bn(e), n = Ft(n), l = l(n), e.flags |= 1, Lt(t, e, l, a), e.child;
      case 14:
        return mp(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 15:
        return Xg(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 19:
        return cr(t, e, a);
      case 31:
        return aN(t, e, a);
      case 22:
        return Vg(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        return bn(e), l = Ft(xt), t === null ? (n = Pr(), n === null && (n = pt, u = Ir(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= a), n = u), e.memoizedState = { parent: l, cache: n }, ed(e), Tl(e, xt, n)) : ((t.lanes & a) !== 0 && (Jf(t, e), bi(e, null, null, a), yi()), n = t.memoizedState, u = e.memoizedState, n.parent !== l ? (n = { parent: l, cache: l }, e.memoizedState = n, e.lanes === 0 && (e.memoizedState = e.updateQueue.baseState = n), Tl(e, xt, l)) : (l = u.cache, Tl(e, xt, l), l !== n.cache && $f(
          e,
          [xt],
          a,
          !0
        ))), Lt(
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
        }), l = e.pendingProps, l.name != null && l.name !== "auto" ? e.flags |= t === null ? 18882560 : 18874368 : K && Kc(e), t !== null && t.memoizedProps.name !== l.name ? e.flags |= 4194816 : Zn(t, e), Lt(t, e, l.children, a), e.child;
      case 29:
        throw e.pendingProps;
    }
    throw Error(N(156, e.tag));
  }
  function Ga(t) {
    t.flags |= 4;
  }
  function hf(t, e, a, l, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = a === null ? Fp(e, l) : Fp(e, l) && (l.src !== a.src || l.srcSet !== a.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (wy()) t.flags |= 8192;
        else
          throw pn = wc, td;
    } else t.flags &= -16777217;
  }
  function wp(t, e) {
    if (e.type !== "stylesheet" || (e.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !Wy(e))
      if (wy()) t.flags |= 8192;
      else
        throw pn = wc, td;
  }
  function Lo(t, e) {
    e !== null && (t.flags |= 4), t.flags & 16384 && (e = t.tag !== 22 ? yv() : 536870912, t.lanes |= e, Nu |= e);
  }
  function ni(t, e) {
    if (!K)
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
  function Nt(t) {
    var e = t.alternate !== null && t.alternate.child === t.child, a = 0, l = 0;
    if (e)
      for (var n = t.child; n !== null; )
        a |= n.lanes | n.childLanes, l |= n.subtreeFlags & 1206910976, l |= n.flags & 1206910976, n.return = t, n = n.sibling;
    else
      for (n = t.child; n !== null; )
        a |= n.lanes | n.childLanes, l |= n.subtreeFlags, l |= n.flags, n.return = t, n = n.sibling;
    return t.subtreeFlags |= l, t.childLanes = a, e;
  }
  function uN(t, e, a) {
    var l = e.pendingProps;
    switch (Fr(e), e.tag) {
      case 16:
      case 15:
      case 0:
      case 11:
      case 7:
      case 8:
      case 12:
      case 9:
      case 14:
        return Nt(e), null;
      case 1:
        return Nt(e), null;
      case 3:
        return a = e.stateNode, l = null, t !== null && (l = t.memoizedState.cache), e.memoizedState.cache !== l && (e.flags |= 2048), Za(xt), gu(), a.pendingContext && (a.context = a.pendingContext, a.pendingContext = null), (t === null || t.child === null) && (Xn(e) ? Ga(e) : t === null || t.memoizedState.isDehydrated && (e.flags & 256) === 0 || (e.flags |= 1024, sf())), Nt(e), null;
      case 26:
        var n = e.type, u = e.memoizedState;
        return t === null ? (Ga(e), u !== null ? (Nt(e), wp(e, u)) : (Nt(e), hf(
          e,
          n,
          null,
          l,
          a
        ))) : u ? u !== t.memoizedState ? (Ga(e), Nt(e), wp(e, u)) : (Nt(e), e.flags &= -16777217) : (t = t.memoizedProps, t !== l && Ga(e), Nt(e), hf(
          e,
          n,
          t,
          l,
          a
        )), null;
      case 27:
        if (hc(e), a = _l.current, n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && Ga(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(N(166));
            return Nt(e), e.subtreeFlags &= -33554433, null;
          }
          t = Oa.current, Xn(e) ? Jh(e, t) : (t = Zy(n, l, a), e.stateNode = t, Ga(e));
        }
        return Nt(e), e.subtreeFlags &= -33554433, null;
      case 5:
        if (hc(e), n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && Ga(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(N(166));
            return Nt(e), e.subtreeFlags &= -33554433, null;
          }
          if (u = Oa.current, Xn(e))
            Jh(e, u);
          else {
            var i = xi(
              _l.current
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
            u[Wt] = e, u[we] = l;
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
            t: switch (te(u, n, l), n) {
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
            l && Ga(e);
          }
        }
        return Nt(e), e.subtreeFlags &= -33554433, hf(
          e,
          e.type,
          t === null ? null : t.memoizedProps,
          e.pendingProps,
          a
        ), null;
      case 6:
        if (t && e.stateNode != null)
          t.memoizedProps !== l && Ga(e);
        else {
          if (typeof l != "string" && e.stateNode === null)
            throw Error(N(166));
          if (t = _l.current, Xn(e)) {
            if (t = e.stateNode, a = e.memoizedProps, l = null, n = Kt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  l = n.memoizedProps;
              }
            t[Wt] = e, t = !!(t.nodeValue === a || l !== null && l.suppressHydrationWarning === !0 || Ry(t.nodeValue, a)), t || ql(e, !0);
          } else
            t = xi(t).createTextNode(
              l
            ), t[Wt] = e, e.stateNode = t;
        }
        return Nt(e), null;
      case 31:
        if (a = e.memoizedState, t === null || t.memoizedState !== null) {
          if (l = Xn(e), a !== null) {
            if (t === null) {
              if (!l) throw Error(N(318));
              if (t = e.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(557));
              t[Wt] = e;
            } else
              gn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            Nt(e), t = !1;
          } else
            a = sf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = a), t = !0;
          if (!t)
            return e.flags & 256 ? (_e(e), e) : (_e(e), null);
          if ((e.flags & 128) !== 0)
            throw Error(N(558));
        }
        return Nt(e), null;
      case 13:
        if (l = e.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = Xn(e), l !== null && l.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(N(318));
              if (n = e.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(N(317));
              n[Wt] = e;
            } else
              gn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            Nt(e), n = !1;
          } else
            n = sf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return e.flags & 256 ? (_e(e), e) : (_e(e), null);
        }
        return _e(e), (e.flags & 128) !== 0 ? (e.lanes = a, e) : (a = l !== null, t = t !== null && t.memoizedState !== null, a && (l = e.child, n = null, l.alternate !== null && l.alternate.memoizedState !== null && l.alternate.memoizedState.cachePool !== null && (n = l.alternate.memoizedState.cachePool.pool), u = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (u = l.memoizedState.cachePool.pool), u !== n && (l.flags |= 2048)), a !== t && a && (e.child.flags |= 8192), Lo(e, e.updateQueue), Nt(e), null);
      case 4:
        return gu(), t === null && _d(e.stateNode.containerInfo), e.flags |= 67108864, Nt(e), null;
      case 10:
        return Za(e.type), Nt(e), null;
      case 19:
        if (ld(e), l = e.memoizedState, l === null) return Nt(e), null;
        if (n = (e.flags & 128) !== 0, u = l.rendering, u === null)
          if (n) ni(l, !1);
          else {
            if (Bt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = e.child; t !== null; ) {
                if (u = Ec(t), u !== null) {
                  for (e.flags |= 128, ni(l, !1), t = u.updateQueue, e.updateQueue = t, Lo(e, t), e.subtreeFlags = 0, t = a, a = e.child; a !== null; )
                    Jv(a, t), a = a.sibling;
                  return Bi(
                    e,
                    Pt.current & 1 | 2
                  ), K && Qa(e, l.treeForkCount), e.child;
                }
                t = t.sibling;
              }
            l.tail !== null && Ae() > Rc && (e.flags |= 128, n = !0, ni(l, !1), e.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = Ec(u), t !== null) {
              if (e.flags |= 128, n = !0, t = t.updateQueue, e.updateQueue = t, Lo(e, t), ni(l, !0), l.tail === null && l.tailMode !== "collapsed" && l.tailMode !== "visible" && !u.alternate && !K)
                return Nt(e), null;
            } else
              2 * Ae() - l.renderingStartTime > Rc && a !== 536870912 && (e.flags |= 128, n = !0, ni(l, !1), e.lanes = 4194304);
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
          return l.rendering = t, l.tail = t.sibling, l.renderingStartTime = Ae(), t.sibling = null, u = Pt.current, u = n ? u & 1 | 2 : u & 1, l.tailMode === "visible" || l.tailMode === "collapsed" || !a || K ? Bi(e, u) : (a = u, Tt(ee, e), Tt(Pt, a), ue === null && (ue = e)), K && Qa(e, l.treeForkCount), t;
        }
        return Nt(e), null;
      case 22:
      case 23:
        return _e(e), ad(), l = e.memoizedState !== null, t !== null ? t.memoizedState !== null !== l && (e.flags |= 8192) : l && (e.flags |= 8192), l ? (a & 536870912) !== 0 && (e.flags & 128) === 0 && (Nt(e), e.subtreeFlags & 6 && (e.flags |= 8192)) : Nt(e), a = e.updateQueue, a !== null && Lo(e, a.retryQueue), a = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), l = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (l = e.memoizedState.cachePool.pool), l !== a && (e.flags |= 2048), t !== null && It(hn), null;
      case 24:
        return a = null, t !== null && (a = t.memoizedState.cache), e.memoizedState.cache !== a && (e.flags |= 2048), Za(xt), Nt(e), null;
      case 25:
        return null;
      case 30:
        return e.flags |= 33554432, Nt(e), null;
    }
    throw Error(N(156, e.tag));
  }
  function iN(t, e) {
    switch (Fr(e), e.tag) {
      case 1:
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 3:
        return Za(xt), gu(), t = e.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (e.flags = t & -65537 | 128, e) : null;
      case 26:
      case 27:
      case 5:
        return hc(e), null;
      case 31:
        if (e.memoizedState !== null) {
          if (_e(e), e.alternate === null)
            throw Error(N(340));
          gn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 13:
        if (_e(e), t = e.memoizedState, t !== null && t.dehydrated !== null) {
          if (e.alternate === null)
            throw Error(N(340));
          gn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 19:
        return ld(e), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, t = e.memoizedState, t !== null && (t.rendering = null, t.tail = null), e.flags |= 4, e) : null;
      case 4:
        return gu(), null;
      case 10:
        return Za(e.type), null;
      case 22:
      case 23:
        return _e(e), ad(), t !== null && It(hn), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 24:
        return Za(xt), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function Kg(t, e) {
    switch (Fr(e), e.tag) {
      case 3:
        Za(xt), gu();
        break;
      case 26:
      case 27:
      case 5:
        hc(e);
        break;
      case 4:
        gu();
        break;
      case 31:
        e.memoizedState !== null && _e(e);
        break;
      case 13:
        _e(e);
        break;
      case 19:
        ld(e);
        break;
      case 10:
        Za(e.type);
        break;
      case 22:
      case 23:
        _e(e), ad(), t !== null && It(hn);
        break;
      case 24:
        Za(xt);
    }
  }
  function Wi(t, e) {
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
      mt(e, e.return, o);
    }
  }
  function jl(t, e, a) {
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
                mt(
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
      mt(e, e.return, f);
    }
  }
  function Jg(t) {
    var e = t.updateQueue;
    if (e !== null) {
      var a = t.stateNode;
      try {
        ug(e, a);
      } catch (l) {
        mt(t, t.return, l);
      }
    }
  }
  function Wg(t, e, a) {
    a.props = Tn(
      t.type,
      t.memoizedProps
    ), a.state = t.memoizedState;
    try {
      a.componentWillUnmount();
    } catch (l) {
      mt(t, e, l);
    }
  }
  function Sa(t, e) {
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
            var n = t.stateNode, u = Ka(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = jy(u)), l = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new Ue(t);
              Ne(
                t.child,
                !1,
                KN,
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
      mt(t, e, o);
    }
  }
  function Jt(t, e) {
    var a = t.ref, l = t.refCleanup;
    if (a !== null)
      if (typeof l == "function")
        try {
          l();
        } catch (n) {
          mt(t, e, n);
        } finally {
          t.refCleanup = null, t = t.alternate, t != null && (t.refCleanup = null);
        }
      else if (typeof a == "function")
        try {
          a(null);
        } catch (n) {
          mt(t, e, n);
        }
      else a.current = null;
  }
  function kc(t, e) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && e !== null)
      for (var a = 0; a < e.length; a++)
        Xy(
          t.stateNode,
          e[a]
        );
  }
  function Tp(t) {
    for (var e = t.return; e !== null && (Sd(e) && Xy(t.stateNode, e.stateNode), !bd(e)); )
      e = e.return;
  }
  function wi(t) {
    for (var e = t.return; e !== null && (Sd(e) && JN(t.stateNode, e.stateNode), !bd(e)); )
      e = e.return;
  }
  function bd(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function Sd(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function sr(t) {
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
      mt(t, t.return, n);
    }
  }
  function pf(t, e, a) {
    try {
      var l = t.stateNode;
      AN(l, t.type, a, e), l[we] = e;
    } catch (n) {
      mt(t, t.return, n);
    }
  }
  function Fg(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && Ql(t.type) || t.tag === 4;
  }
  function vf(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || Fg(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && Ql(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function fr(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? (a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a).insertBefore(n, e) : (e = a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a, e.appendChild(n), a = a._reactRootContainer, a != null || e.onclick !== null || (e.onclick = Ta)), kc(t, l), nt = !0;
    else if (n !== 4 && (n === 27 && (kc(t, l), l = null, Ql(t.type) && (a = t.stateNode, e = null)), t = t.child, t !== null))
      for (fr(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        fr(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function Ac(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? a.insertBefore(n, e) : a.appendChild(n), kc(t, l), nt = !0;
    else if (n !== 4 && (n === 27 && (kc(t, l), l = null, Ql(t.type) && (a = t.stateNode)), t = t.child, t !== null))
      for (Ac(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        Ac(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function Ig(t) {
    var e = t.stateNode, a = t.memoizedProps;
    try {
      for (var l = t.type, n = e.attributes; n.length; )
        e.removeAttributeNode(n[0]);
      te(e, l, a), e[Wt] = t, e[we] = a;
    } catch (u) {
      mt(t, t.return, u);
    }
  }
  var Dc = !1, Ce = null;
  function Ep(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (Dc = !0);
  }
  var Na = null;
  function zp() {
    var t = Na;
    return Na = null, t;
  }
  var ye = 0;
  function Bu(t, e, a, l, n) {
    return ye = 0, Pg(
      t.child,
      e,
      a,
      l,
      n
    );
  }
  function Pg(t, e, a, l, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (l !== null) {
          var o = Ar(i);
          l.push(o), o.view && (u = !0);
        } else
          u || Ar(i).view && (u = !0);
        Dc = !0, xy(
          i,
          ye === 0 ? e : e + "_" + ye,
          a
        ), ye++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || Pg(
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
  function Ca(t, e) {
    for (; t !== null; )
      t.tag === 5 ? qy(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && e || Ca(
        t.child,
        e
      )), t = t.sibling;
  }
  function lc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (lc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var e = t.memoizedProps;
          if (e.name == null || e.name === "auto")
            throw Error(N(544));
          var a = e.name;
          e = tl(e.default, e.share), e !== "none" && (Bu(
            t,
            a,
            e,
            null,
            !1
          ) || Ca(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function rr(t, e) {
    if (t.tag === 30) {
      var a = t.stateNode, l = t.memoizedProps, n = Ka(l, a), u = tl(
        l.default,
        a.paired ? l.share : l.enter
      );
      u !== "none" ? Bu(t, n, u, null, !1) ? (lc(t), a.paired || e || wu(t, l.onEnter)) : Ca(t.child, !1) : lc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        rr(t, e), t = t.sibling;
    else lc(t);
  }
  function dr(t) {
    if (Ce !== null && Ce.size !== 0) {
      var e = Ce;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var a = t.memoizedProps, l = a.name;
              if (l != null && l !== "auto") {
                var n = e.get(l);
                if (n !== void 0) {
                  var u = tl(
                    a.default,
                    a.share
                  );
                  if (u !== "none" && (Bu(
                    t,
                    l,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, wu(t, a.onShare)) : Ca(t.child, !1)), e.delete(l), e.size === 0) break;
                }
              }
            }
            dr(t);
          }
          t = t.sibling;
        }
    }
  }
  function mr(t) {
    if (t.tag === 30) {
      var e = t.memoizedProps, a = Ka(e, t.stateNode), l = Ce !== null ? Ce.get(a) : void 0, n = tl(
        e.default,
        l !== void 0 ? e.share : e.exit
      );
      n !== "none" && (Bu(t, a, n, null, !1) ? l !== void 0 ? (n = t.stateNode, l.paired = n, n.paired = l, Ce.delete(a), wu(t, e.onShare)) : wu(t, e.onExit) : Ca(t.child, !1)), Ce !== null && dr(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        mr(t), t = t.sibling;
    else
      Ce !== null && dr(t);
  }
  function ty(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, a = Ka(e, t.stateNode);
        e = tl(e.default, e.update), t.flags &= -5, e !== "none" && Bu(
          t,
          a,
          e,
          t.memoizedState = [],
          !1
        );
      } else
        (t.subtreeFlags & 33554432) !== 0 && ty(t);
      t = t.sibling;
    }
  }
  function hr(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var e = t.stateNode;
            e.paired !== null && (e.paired = null, Ca(t.child, !1));
          }
          hr(t);
        }
        t = t.sibling;
      }
  }
  function nc(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, Ca(t.child, !1), hr(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        nc(t), t = t.sibling;
    else hr(t);
  }
  function ey(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? Ca(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && ey(t), t = t.sibling;
  }
  function Nd(t, e, a, l, n, u, i) {
    for (var o = !1; e !== null; ) {
      if (e.tag === 5) {
        var c = e.stateNode;
        if (u !== null && ye < u.length) {
          var s = u[ye], f = Ar(c);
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
        (t.flags & 4) !== 0 && xy(
          c,
          ye === 0 ? a : a + "_" + ye,
          n
        ), o && (t.flags & 4) !== 0 || (Na === null && (Na = []), Na.push(
          c,
          ye === 0 ? l : l + "_" + ye,
          e.memoizedProps
        )), ye++;
      } else (e.tag !== 22 || e.memoizedState === null) && (e.tag === 30 && i ? t.flags |= e.flags & 32 : Nd(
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
  function ay(t, e) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var a = t.memoizedProps, l = t.stateNode, n = Ka(a, l), u = tl(a.default, a.update);
        if (e) {
          l = l.clones;
          var i = l === null ? null : l.map(HN);
        } else
          i = t.memoizedState, t.memoizedState = null;
        l = t;
        var o = t.child;
        ye = 0, n = Nd(
          l,
          o,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (e || wu(t, a.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && ay(t, e);
      t = t.sibling;
    }
  }
  var Vt = !1, ct = !1, ga = !1, gf = !1, Op = typeof WeakSet == "function" ? WeakSet : Set, Zt = null, ya = !1, di = !1, Mc = !1, pr = !1;
  function oN(t, e, a) {
    if (t = t.containerInfo, _r = Cu, t = Yv(t), $r(t)) {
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
            var o = 0, c = -1, s = -1, f = 0, p = 0, d = t, h = null;
            e: for (; ; ) {
              for (var b; d !== l || u !== 0 && d.nodeType !== 3 || (c = o + u), d !== i || n !== 0 && d.nodeType !== 3 || (s = o + n), d.nodeType === 3 && (o += d.nodeValue.length), (b = d.firstChild) !== null; )
                h = d, d = b;
              for (; ; ) {
                if (d === t) break e;
                if (h === l && ++f === u && (c = o), h === i && ++p === n && (s = o), (b = d.nextSibling) !== null) break;
                d = h, h = d.parentNode;
              }
              d = b;
            }
            l = c === -1 || s === -1 ? null : { start: c, end: s };
          } else l = null;
        }
      l = l || { start: 0, end: 0 };
    } else l = null;
    for (Cr = { focusedElem: t, selectionRange: l }, Cu = !1, a = (a & 335544064) === a, Zt = e, e = a ? 9270 : 1024; Zt !== null; ) {
      if (t = Zt, a && (l = t.deletions, l !== null))
        for (u = 0; u < l.length; u++)
          a && mr(l[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        a && Ep(t), jo(a);
      else {
        if (t.tag === 22) {
          if (l = t.alternate, t.memoizedState !== null) {
            l !== null && l.memoizedState === null && a && mr(l), jo(a);
            continue;
          } else if (l !== null && l.memoizedState !== null) {
            a && Ep(t), jo(a);
            continue;
          }
        }
        l = t.child, (t.subtreeFlags & e) !== 0 && l !== null ? (l.return = t, Zt = l) : (a && ty(t), jo(a));
      }
    }
    Ce = null;
  }
  function jo(t) {
    for (; Zt !== null; ) {
      var e = Zt, a = t, l = e.alternate, n = e.flags;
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
              var i = Tn(
                e.type,
                n
              );
              a = u.getSnapshotBeforeUpdate(
                i,
                l
              ), u.__reactInternalSnapshotBeforeUpdate = a;
            } catch (o) {
              mt(e, e.return, o);
            }
          }
          break;
        case 3:
          if ((n & 1024) !== 0) {
            if (l = e.stateNode.containerInfo, a = l.nodeType, a === 9)
              Dr(l);
            else if (a === 1)
              switch (l.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  Dr(l);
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
          a && l !== null && (a = Ka(
            l.memoizedProps,
            l.stateNode
          ), n = e.memoizedProps, n = tl(n.default, n.update), n !== "none" && Bu(
            l,
            a,
            n,
            l.memoizedState = [],
            !0
          ));
          break;
        default:
          if ((n & 1024) !== 0) throw Error(N(163));
      }
      if (l = e.sibling, l !== null) {
        l.return = e.return, Zt = l;
        break;
      }
      Zt = e.return;
    }
  }
  function ly(t, e, a) {
    var l = a.flags;
    switch (a.tag) {
      case 0:
      case 11:
      case 15:
        ba(t, a), l & 4 && Wi(5, a);
        break;
      case 1:
        if (ba(t, a), l & 4)
          if (t = a.stateNode, e === null)
            try {
              t.componentDidMount();
            } catch (i) {
              mt(a, a.return, i);
            }
          else {
            var n = Tn(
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
              mt(
                a,
                a.return,
                i
              );
            }
          }
        l & 64 && Jg(a), l & 512 && Sa(a, a.return);
        break;
      case 3:
        if (ba(t, a), l & 64 && (t = a.updateQueue, t !== null)) {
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
            ug(t, e);
          } catch (i) {
            mt(a, a.return, i);
          }
        }
        break;
      case 27:
        e === null && l & 4 && Ig(a);
      case 26:
      case 5:
        ba(t, a), e === null && l & 4 && sr(a), l & 512 && Sa(a, a.return);
        break;
      case 12:
        ba(t, a);
        break;
      case 31:
        ba(t, a), l & 4 && oy(t, a);
        break;
      case 13:
        ba(t, a), l & 4 && cy(t, a), l & 64 && (t = a.memoizedState, t !== null && (t = t.dehydrated, t !== null && (a = bN.bind(
          null,
          a
        ), IN(t, a))));
        break;
      case 22:
        if (l = a.memoizedState !== null || Vt, !l) {
          var u = e !== null && e.memoizedState !== null || ct;
          e = Vt, n = ct, Vt = l, (ct = u) && !n ? (l = 2, (a.subtreeFlags & 8772) !== 0 && (l |= 1), la(
            t,
            a,
            l
          )) : ba(t, a), Vt = e, ct = n;
        }
        break;
      case 30:
        ba(t, a), l & 512 && Sa(a, a.return);
        break;
      case 7:
        l & 512 && Sa(a, a.return);
      default:
        ba(t, a);
    }
  }
  function vr(t, e) {
    for (t = t.child; t !== null; )
      ny(t, e), t = t.sibling;
  }
  function ny(t, e) {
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
          mt(t, t.return, c);
        }
        gr(t, e);
        break;
      case 6:
        try {
          t.stateNode.nodeValue = e ? "" : t.memoizedProps, nt = !0;
        } catch (c) {
          mt(t, t.return, c);
        }
        break;
      case 18:
        try {
          var o = t.stateNode;
          e ? Gp(o, !0) : Gp(t.stateNode, !1);
        } catch (c) {
          mt(t, t.return, c);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && vr(t, e);
        break;
      default:
        vr(t, e);
    }
  }
  function gr(t, e) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var a = t, l = e;
          switch (a.tag) {
            case 4:
              ny(a, l);
              break t;
            case 22:
              a.memoizedState === null && gr(a, l);
              break t;
            default:
              gr(a, l);
          }
        }
        t = t.sibling;
      }
  }
  function uy(t) {
    var e = t.alternate;
    e !== null && (t.alternate = null, uy(e)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (e = t.stateNode, e !== null && Gc(e)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var Ct = null, ve = !1;
  function aa(t, e, a) {
    for (a = a.child; a !== null; )
      iy(t, e, a), a = a.sibling;
  }
  function iy(t, e, a) {
    if (De && typeof De.onCommitFiberUnmount == "function")
      try {
        De.onCommitFiberUnmount(Qi, a);
      } catch {
      }
    switch (a.tag) {
      case 26:
        ct || Jt(a, e), aa(
          t,
          e,
          a
        ), a.memoizedState ? a.memoizedState.count-- : a.stateNode && !ct && (a = a.stateNode, a.parentNode.removeChild(a));
        break;
      case 27:
        ct || Jt(a, e), wi(a);
        var l = Ct, n = ve;
        Ql(a.type) && (Ct = a.stateNode, ve = !1), aa(
          t,
          e,
          a
        ), $y(
          a.stateNode,
          a.type,
          a.memoizedProps
        ), Ct = l, ve = n;
        break;
      case 5:
        ct || Jt(a, e), wi(a);
      case 6:
        if (a.tag === 6 && wi(a), l = Ct, n = ve, Ct = null, aa(
          t,
          e,
          a
        ), Ct = l, ve = n, Ct !== null)
          if (ve)
            try {
              (Ct.nodeType === 9 ? Ct.body : Ct.nodeName === "HTML" ? Ct.ownerDocument.body : Ct).removeChild(a.stateNode), nt = !0;
            } catch (u) {
              mt(
                a,
                e,
                u
              );
            }
          else
            try {
              Ct.removeChild(a.stateNode), nt = !0;
            } catch (u) {
              mt(
                a,
                e,
                u
              );
            }
        break;
      case 18:
        Ct !== null && (ve ? (t = Ct, Yp(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          a.stateNode
        ), ku(t)) : Yp(Ct, a.stateNode));
        break;
      case 4:
        l = Ct, n = ve, Ct = a.stateNode.containerInfo, ve = !0, aa(
          t,
          e,
          a
        ), Ct = l, ve = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        jl(2, a, e), ct || jl(4, a, e), aa(
          t,
          e,
          a
        );
        break;
      case 1:
        ct || (Jt(a, e), l = a.stateNode, typeof l.componentWillUnmount == "function" && Wg(
          a,
          e,
          l
        )), aa(
          t,
          e,
          a
        );
        break;
      case 21:
        aa(
          t,
          e,
          a
        );
        break;
      case 22:
        ct = (l = ct) || a.memoizedState !== null, aa(
          t,
          e,
          a
        ), ct = l;
        break;
      case 30:
        Jt(a, e), aa(
          t,
          e,
          a
        );
        break;
      case 7:
        ct || Jt(a, e), aa(
          t,
          e,
          a
        );
        break;
      default:
        aa(
          t,
          e,
          a
        );
    }
  }
  function oy(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        ku(t);
      } catch (a) {
        mt(e, e.return, a);
      }
    }
  }
  function cy(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        ku(t);
      } catch (a) {
        mt(e, e.return, a);
      }
  }
  function cN(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var e = t.stateNode;
        return e === null && (e = t.stateNode = new Op()), e;
      case 22:
        return t = t.stateNode, e = t._retryCache, e === null && (e = t._retryCache = new Op()), e;
      default:
        throw Error(N(435, t.tag));
    }
  }
  function Yo(t, e) {
    var a = cN(t);
    e.forEach(function(l) {
      if (!a.has(l)) {
        a.add(l);
        var n = SN.bind(null, t, l);
        l.then(n, n);
      }
    });
  }
  function re(t, e, a) {
    var l = e.deletions;
    if (l !== null)
      for (var n = 0; n < l.length; n++) {
        var u = l[n], i = t, o = e, c = o;
        t: for (; c !== null; ) {
          switch (c.tag) {
            case 27:
              if (Ql(c.type)) {
                Ct = c.stateNode, ve = !1;
                break t;
              }
              break;
            case 5:
              Ct = c.stateNode, ve = !1;
              break t;
            case 3:
            case 4:
              Ct = c.stateNode.containerInfo, ve = !0;
              break t;
          }
          c = c.return;
        }
        if (Ct === null) throw Error(N(160));
        iy(i, o, u), Ct = null, ve = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (e.subtreeFlags & 13886)
      for (e = e.child; e !== null; )
        sy(e, t, a), e = e.sibling;
  }
  var na = null;
  function sy(t, e, a) {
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
        re(e, t, a), de(t), n & 4 && (jl(3, t, t.return), Wi(3, t), jl(5, t, t.return));
        break;
      case 1:
        re(e, t, a), de(t), n & 512 && (ct || l === null || Jt(l, l.return)), n & 64 && Vt && (t = t.updateQueue, t !== null && (e = t.callbacks, e !== null && (a = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = a === null ? e : a.concat(e))));
        break;
      case 26:
        if (u = na, re(e, t, a), de(t), n & 512 && (ct || l === null || Jt(l, l.return)), n & 4)
          if (n = l !== null ? l.memoizedState : null, a = t.memoizedState, l === null)
            if (a === null)
              if (t.stateNode === null)
                if (Vt)
                  t.stateNode = Hy(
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
                        l = n.getElementsByTagName("title")[0], (!l || l[Zi] || l[Wt] || l.namespaceURI === "http://www.w3.org/2000/svg" || l.hasAttribute("itemprop")) && (l = n.createElement(e), n.head.insertBefore(
                          l,
                          n.querySelector("head > title")
                        )), te(l, e, a), l[Wt] = t, $t(l), e = l;
                        break t;
                      case "link":
                        if (u = Wp(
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
                        l = n.createElement(e), te(l, e, a), n.head.appendChild(l);
                        break;
                      case "meta":
                        if (u = Wp(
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
                        l = n.createElement(e), te(l, e, a), n.head.appendChild(l);
                        break;
                      default:
                        throw Error(N(468, e));
                    }
                    l[Wt] = t, $t(l), e = l;
                  }
                  t.stateNode = e;
                }
              else
                Vt || Rr(u, t.type, t.stateNode);
            else
              t.stateNode = Jp(
                u,
                a,
                t.memoizedProps
              );
          else
            n !== a ? (n === null ? (e = l.stateNode, e === null || ct || e.parentNode.removeChild(e)) : n.count--, a === null ? Vt || Rr(u, t.type, t.stateNode) : Jp(u, a, t.memoizedProps)) : a === null && t.stateNode !== null && pf(
              t,
              t.memoizedProps,
              l.memoizedProps
            );
        break;
      case 27:
        re(e, t, a), de(t), n & 512 && (ct || l === null || Jt(l, l.return)), l !== null && n & 4 && pf(
          t,
          t.memoizedProps,
          l.memoizedProps
        );
        break;
      case 5:
        if (u = ga, ga = !1, re(e, t, a), ga = u, de(t), n & 512 && (ct || l === null || Jt(l, l.return)), t.flags & 32) {
          e = t.stateNode;
          try {
            bu(e, ""), nt = !0;
          } catch (f) {
            mt(t, t.return, f);
          }
        }
        n & 4 && t.stateNode != null && (e = t.memoizedProps, pf(
          t,
          e,
          l !== null ? l.memoizedProps : e
        )), n & 1024 && (gf = !0);
        break;
      case 6:
        if (re(e, t, a), de(t), n & 4) {
          if (t.stateNode === null)
            throw Error(N(162));
          e = t.memoizedProps, a = t.stateNode;
          try {
            a.nodeValue = e, nt = !0;
          } catch (f) {
            mt(t, t.return, f);
          }
        }
        break;
      case 3:
        if (nt = !1, cc = null, u = na, na = qi(e.containerInfo), re(e, t, a), na = u, de(t), n & 4 && l !== null && l.memoizedState.isDehydrated)
          try {
            ku(e.containerInfo);
          } catch (f) {
            mt(t, t.return, f);
          }
        gf && (gf = !1, fy(t)), nt = !1;
        break;
      case 4:
        n = ga, ga = Vt, l = Mh(), u = na, na = qi(
          t.stateNode.containerInfo
        ), re(e, t, a), de(t), na = u, nt && di && (Mc = !0), nt = l, ga = n;
        break;
      case 12:
        re(e, t, a), de(t);
        break;
      case 31:
        re(e, t, a), de(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Yo(t, e)));
        break;
      case 13:
        re(e, t, a), de(t), t.child.flags & 8192 && t.memoizedState !== null != (l !== null && l.memoizedState !== null) && (es = Ae()), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Yo(t, e)));
        break;
      case 22:
        u = t.memoizedState !== null, i = l !== null && l.memoizedState !== null;
        var o = Vt, c = ct, s = ga;
        Vt = o || u, ga = s || u, ct = c || i, re(e, t, a), ct = c, ga = s, Vt = o, de(t), n & 8192 && (e = t.stateNode, e._visibility = u ? e._visibility & -2 : e._visibility | 1, !u || l === null || i || Vt || ct || (e = i || ct, a = Vt, l = ct, Vt = u || Vt, ct = e, gl(t, 2), Vt = a, ct = l), !u && ga || vr(t, u)), n & 4 && (e = t.updateQueue, e !== null && (a = e.retryQueue, a !== null && (e.retryQueue = null, Yo(t, a))));
        break;
      case 19:
        re(e, t, a), de(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Yo(t, e)));
        break;
      case 30:
        n & 512 && (ct || l === null || Jt(l, l.return)), n = Mh(), u = di, i = (a & 335544064) === a, o = t.memoizedProps, di = i && tl(
          o.default,
          o.update
        ) !== "none", re(e, t, a), de(t), i && l !== null && nt && (t.flags |= 4), di = u, nt = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (ct || l === null || Jt(l, l.return)), l && l.stateNode !== null && (l.stateNode._fragmentFiber = t);
      default:
        re(e, t, a), de(t);
    }
  }
  function de(t) {
    var e = t.flags;
    if (e & 2) {
      try {
        for (var a, l = t.return; l !== null; ) {
          if (Fg(l)) {
            a = l;
            break;
          }
          l = l.return;
        }
        l = null;
        for (var n = t.return; n !== null; ) {
          if (Sd(n)) {
            var u = n.stateNode;
            l === null ? l = [u] : l.push(u);
          }
          if (bd(n)) break;
          n = n.return;
        }
        var i = l;
        if (a == null) throw Error(N(160));
        switch (a.tag) {
          case 27:
            var o = a.stateNode, c = vf(t);
            Ac(
              t,
              c,
              o,
              i
            );
            break;
          case 5:
            var s = a.stateNode;
            a.flags & 32 && (bu(s, ""), a.flags &= -33);
            var f = vf(t);
            Ac(
              t,
              f,
              s,
              i
            );
            break;
          case 3:
          case 4:
            var p = a.stateNode.containerInfo, d = vf(t);
            fr(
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
        mt(t, t.return, h);
      }
      t.flags &= -3;
    }
    e & 4096 && (t.flags &= -4097);
  }
  function fy(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var e = t;
        fy(e), e.tag === 5 && e.flags & 1024 && (e = e.stateNode, Cu = !0, e.reset(), Cu = !1), t = t.sibling;
      }
  }
  function Vn(t, e) {
    if (e.subtreeFlags & 9270)
      for (e = e.child; e !== null; )
        ry(e, t), e = e.sibling;
    else ay(e, !1);
  }
  function ry(t, e) {
    var a = t.alternate;
    if (a === null) rr(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (pr = ya = !1, zp(), Vn(e, t), !ya && !Mc) {
            if (t = Na, t !== null)
              for (var l = 0; l < t.length; l += 3) {
                a = t[l];
                var n = t[l + 1];
                qy(a, t[l + 2]), a = a.ownerDocument.documentElement, a !== null && a.animate(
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
            )), pr = !0;
          }
          Na = null;
          break;
        case 5:
          Vn(e, t);
          break;
        case 4:
          l = ya, ya = !1, Vn(e, t), ya && (Mc = !0), ya = l;
          break;
        case 22:
          t.memoizedState === null && (a.memoizedState !== null ? rr(t, !1) : Vn(e, t));
          break;
        case 30:
          l = ya, n = zp(), ya = !1, Vn(e, t), ya && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          e = Ka(u, i), i = Ka(a.memoizedProps, i);
          var o = tl(u.default, u.update);
          o === "none" ? e = !1 : (u = a.memoizedState, a.memoizedState = null, a = t.child, ye = 0, e = Nd(
            t,
            a,
            e,
            i,
            o,
            u,
            !0
          ), ye !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && e ? (wu(
            t,
            t.memoizedProps.onUpdate
          ), Na = n) : n !== null && (n.push.apply(n, Na), Na = n), ya = (t.flags & 32) !== 0 ? !0 : l;
          break;
        default:
          Vn(e, t);
      }
  }
  function ba(t, e) {
    if (e.subtreeFlags & 8772)
      for (e = e.child; e !== null; )
        ly(t, e.alternate, e), e = e.sibling;
  }
  function gl(t, e) {
    for (t = t.child; t !== null; ) {
      var a = t, l = e;
      switch (a.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          jl(4, a, a.return), gl(
            a,
            l
          );
          break;
        case 1:
          Jt(a, a.return);
          var n = a.stateNode;
          typeof n.componentWillUnmount == "function" && Wg(
            a,
            a.return,
            n
          ), gl(
            a,
            l
          );
          break;
        case 27:
          (l & 2) !== 0 && $y(
            a.stateNode,
            a.type,
            a.memoizedProps
          );
        case 5:
          Jt(a, a.return), a.tag !== 5 && a.tag !== 27 || wi(a), gl(
            a,
            l
          );
          break;
        case 6:
          wi(a);
          break;
        case 26:
          Jt(a, a.return), n = a.stateNode, a.memoizedState !== null || n === null || ct || n.parentNode.removeChild(n), gl(
            a,
            l
          );
          break;
        case 22:
          a.memoizedState === null && gl(
            a,
            l
          );
          break;
        case 30:
          Jt(a, a.return), gl(
            a,
            l
          );
          break;
        case 7:
          Jt(a, a.return);
        default:
          gl(
            a,
            l
          );
      }
      t = t.sibling;
    }
  }
  function la(t, e, a) {
    for (a = (e.subtreeFlags & 8772) !== 0 ? a : a & -2, e = e.child; e !== null; ) {
      var l = e.alternate, n = t, u = e, i = u.flags, o = (a & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          la(
            n,
            u,
            a
          ), Wi(4, u);
          break;
        case 1:
          if (la(
            n,
            u,
            a
          ), l = u, n = l.stateNode, typeof n.componentDidMount == "function")
            try {
              n.componentDidMount();
            } catch (f) {
              mt(l, l.return, f);
            }
          if (l = u, n = l.updateQueue, n !== null) {
            var c = l.stateNode;
            try {
              var s = n.shared.hiddenCallbacks;
              if (s !== null)
                for (n.shared.hiddenCallbacks = null, n = 0; n < s.length; n++)
                  ng(s[n], c);
            } catch (f) {
              mt(l, l.return, f);
            }
          }
          o && i & 64 && Jg(u), Sa(u, u.return);
          break;
        case 27:
          (a & 2) !== 0 && Ig(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || Tp(u), la(
            n,
            u,
            a
          ), o && l === null && i & 4 && sr(u), Sa(u, u.return);
          break;
        case 6:
          Tp(u);
          break;
        case 26:
          c = u.stateNode, u.memoizedState !== null || c === null || Vt || Rr(
            qi(c.ownerDocument),
            u.type,
            c
          ), la(
            n,
            u,
            a
          ), o && l === null && i & 4 && sr(u), Sa(u, u.return);
          break;
        case 12:
          la(
            n,
            u,
            a
          );
          break;
        case 31:
          la(
            n,
            u,
            a
          ), o && i & 4 && oy(n, u);
          break;
        case 13:
          la(
            n,
            u,
            a
          ), o && i & 4 && cy(n, u);
          break;
        case 22:
          u.memoizedState === null && la(
            n,
            u,
            a
          ), Sa(u, u.return);
          break;
        case 30:
          la(
            n,
            u,
            a
          ), Sa(u, u.return);
          break;
        case 7:
          Sa(u, u.return);
        default:
          la(
            n,
            u,
            a
          );
      }
      e = e.sibling;
    }
  }
  function wd(t, e) {
    var a = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), t = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (t = e.memoizedState.cachePool.pool), t !== a && (t != null && t.refCount++, a != null && Ki(a));
  }
  function Td(t, e) {
    t = null, e.alternate !== null && (t = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== t && (e.refCount++, t != null && Ki(t));
  }
  function je(t, e, a, l) {
    var n = (a & 335544064) === a;
    if (e.subtreeFlags & (n ? 10262 : 10256))
      for (e = e.child; e !== null; )
        dy(
          t,
          e,
          a,
          l
        ), e = e.sibling;
    else n && ey(e);
  }
  function dy(t, e, a, l) {
    var n = (a & 335544064) === a;
    n && e.alternate === null && e.return !== null && e.return.alternate !== null && nc(e);
    var u = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        je(
          t,
          e,
          a,
          l
        ), u & 2048 && Wi(9, e);
        break;
      case 1:
        je(
          t,
          e,
          a,
          l
        );
        break;
      case 3:
        je(
          t,
          e,
          a,
          l
        ), n && pr && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, e.alternate !== null && (u = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== u && (e.refCount++, u != null && Ki(u)));
        break;
      case 12:
        if (u & 2048) {
          je(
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
            mt(e, e.return, s);
          }
        } else
          je(
            t,
            e,
            a,
            l
          );
        break;
      case 31:
        je(
          t,
          e,
          a,
          l
        );
        break;
      case 13:
        je(
          t,
          e,
          a,
          l
        );
        break;
      case 23:
        break;
      case 22:
        i = e.stateNode, o = e.alternate, e.memoizedState !== null ? (n && o !== null && o.memoizedState === null && nc(o), i._visibility & 2 ? je(
          t,
          e,
          a,
          l
        ) : Ti(
          t,
          e
        )) : (n && o !== null && o.memoizedState !== null && nc(e), i._visibility & 2 ? je(
          t,
          e,
          a,
          l
        ) : (i._visibility |= 2, $n(
          t,
          e,
          a,
          l,
          (e.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && wd(o, e);
        break;
      case 24:
        je(
          t,
          e,
          a,
          l
        ), u & 2048 && Td(e.alternate, e);
        break;
      case 30:
        n && (u = e.alternate, u !== null && (Ca(u.child, !0), Ca(e.child, !0))), je(
          t,
          e,
          a,
          l
        );
        break;
      default:
        je(
          t,
          e,
          a,
          l
        );
    }
  }
  function $n(t, e, a, l, n) {
    for (n = n && ((e.subtreeFlags & 10256) !== 0 || !1), e = e.child; e !== null; ) {
      var u = t, i = e, o = a, c = l, s = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          $n(
            u,
            i,
            o,
            c,
            n
          ), Wi(8, i);
          break;
        case 23:
          break;
        case 22:
          var f = i.stateNode;
          i.memoizedState !== null ? f._visibility & 2 ? $n(
            u,
            i,
            o,
            c,
            n
          ) : Ti(
            u,
            i
          ) : (f._visibility |= 2, $n(
            u,
            i,
            o,
            c,
            n
          )), n && s & 2048 && wd(
            i.alternate,
            i
          );
          break;
        case 24:
          $n(
            u,
            i,
            o,
            c,
            n
          ), n && s & 2048 && Td(i.alternate, i);
          break;
        default:
          $n(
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
  function Ti(t, e) {
    if (e.subtreeFlags & 10256)
      for (e = e.child; e !== null; ) {
        var a = t, l = e, n = l.flags;
        switch (l.tag) {
          case 22:
            Ti(a, l), n & 2048 && wd(
              l.alternate,
              l
            );
            break;
          case 24:
            Ti(a, l), n & 2048 && Td(l.alternate, l);
            break;
          default:
            Ti(a, l);
        }
        e = e.sibling;
      }
  }
  var sn = 8192;
  function un(t, e, a) {
    if (t.subtreeFlags & sn)
      for (t = t.child; t !== null; )
        my(
          t,
          e,
          a
        ), t = t.sibling;
  }
  function my(t, e, a) {
    switch (t.tag) {
      case 26:
        un(
          t,
          e,
          a
        ), t.flags & sn && (t.memoizedState !== null ? dw(
          a,
          na,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (e & 335544128) === e && Ip(a, t)));
        break;
      case 5:
        un(
          t,
          e,
          a
        ), t.flags & sn && (t = t.stateNode, (e & 335544128) === e && Ip(a, t));
        break;
      case 3:
      case 4:
        var l = na;
        na = qi(t.stateNode.containerInfo), un(
          t,
          e,
          a
        ), na = l;
        break;
      case 22:
        t.memoizedState === null && (l = t.alternate, l !== null && l.memoizedState !== null ? (l = sn, sn = 16777216, un(
          t,
          e,
          a
        ), sn = l) : un(
          t,
          e,
          a
        ));
        break;
      case 30:
        if ((t.flags & sn) !== 0 && (l = t.memoizedProps.name, l != null && l !== "auto")) {
          var n = t.stateNode;
          n.paired = null, Ce === null && (Ce = /* @__PURE__ */ new Map()), Ce.set(l, n);
        }
        un(
          t,
          e,
          a
        );
        break;
      default:
        un(
          t,
          e,
          a
        );
    }
  }
  function hy(t) {
    var e = t.alternate;
    if (e !== null && (t = e.child, t !== null)) {
      e.child = null;
      do
        e = t.sibling, t.sibling = null, t = e;
      while (t !== null);
    }
  }
  function ui(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          Zt = l, vy(
            l,
            t
          );
        }
      hy(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        py(t), t = t.sibling;
  }
  function py(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        ui(t), t.flags & 2048 && jl(9, t, t.return);
        break;
      case 3:
        ui(t);
        break;
      case 12:
        ui(t);
        break;
      case 22:
        var e = t.stateNode;
        t.memoizedState !== null && e._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (e._visibility &= -3, uc(t)) : ui(t);
        break;
      default:
        ui(t);
    }
  }
  function uc(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          Zt = l, vy(
            l,
            t
          );
        }
      hy(t);
    }
    for (t = t.child; t !== null; ) {
      switch (e = t, e.tag) {
        case 0:
        case 11:
        case 15:
          jl(8, e, e.return), uc(e);
          break;
        case 22:
          a = e.stateNode, a._visibility & 2 && (a._visibility &= -3, uc(e));
          break;
        default:
          uc(e);
      }
      t = t.sibling;
    }
  }
  function vy(t, e) {
    for (; Zt !== null; ) {
      var a = Zt;
      switch (a.tag) {
        case 0:
        case 11:
        case 15:
          jl(8, a, e);
          break;
        case 23:
        case 22:
          if (a.memoizedState !== null && a.memoizedState.cachePool !== null) {
            var l = a.memoizedState.cachePool.pool;
            l != null && l.refCount++;
          }
          break;
        case 24:
          Ki(a.memoizedState.cache);
      }
      if (l = a.child, l !== null) l.return = a, Zt = l;
      else
        t: for (a = t; Zt !== null; ) {
          l = Zt;
          var n = l.sibling, u = l.return;
          if (uy(l), l === a) {
            Zt = null;
            break t;
          }
          if (n !== null) {
            n.return = u, Zt = n;
            break t;
          }
          Zt = u;
        }
    }
  }
  var sN = {
    getCacheForType: function(t) {
      var e = Ft(xt), a = e.data.get(t);
      return a === void 0 && (a = t(), e.data.set(t, a)), a;
    },
    cacheSignal: function() {
      return Ft(xt).controller.signal;
    }
  }, fN = typeof WeakMap == "function" ? WeakMap : Map, ut = 0, pt = null, I = null, P = 0, rt = 0, ze = null, El = !1, Ru = !1, Ed = !1, Ia = 0, Bt = 0, Yl = 0, vn = 0, Bc = 0, ke = 0, Nu = 0, Ei = null, ge = null, yr = !1, es = 0, gy = 0, Rc = 1 / 0, Uc = null, Bl = null, At = 0, ia = null, En = null, _a = 0, br = 0, Sr = null, yy = null, hu = null, pu = null, vu = null, zi = 0, ic = null;
  function Be() {
    return (ut & 2) !== 0 && P !== 0 ? P & -P : G.T !== null ? Od() : wv();
  }
  function by() {
    if (ke === 0)
      if ((P & 536870912) === 0 || K) {
        var t = Co;
        Co <<= 1, (Co & 3932160) === 0 && (Co = 262144), ke = t;
      } else ke = 536870912;
    return t = ee.current, t !== null && (t.flags |= 32), ke;
  }
  function wu(t, e) {
    if (e != null) {
      var a = t.stateNode, l = a.ref;
      l === null && (l = a.ref = jy(
        Ka(t.memoizedProps, a)
      )), pu === null && (pu = []), pu.push(e.bind(null, l));
    }
  }
  function Se(t, e, a) {
    (t === pt && (rt === 2 || rt === 9) || t.cancelPendingCommit !== null) && (Tu(t, 0), zl(
      t,
      P,
      ke,
      !1
    )), Vi(t, a), ((ut & 2) === 0 || t !== pt) && (t === pt && ((ut & 2) === 0 && (vn |= a), Bt === 4 && zl(
      t,
      P,
      ke,
      !1
    )), Aa(t));
  }
  function Sy(t, e, a) {
    if ((ut & 6) !== 0) throw Error(N(327));
    var l = !a && (e & 127) === 0 && (e & t.expiredLanes) === 0 || Xi(t, e), n = l ? mN(t, e) : yf(t, e, !0), u = l;
    do {
      if (n === 0) {
        Ru && !l && zl(t, e, 0, !1);
        break;
      } else {
        if (a = t.current.alternate, u && !rN(a)) {
          n = yf(t, e, !1), u = !1;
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
              n = Ei;
              var c = o.current.memoizedState.isDehydrated;
              if (c && (Tu(o, i).flags |= 256), i = yf(
                o,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (Ed && !c) {
                  o.errorRecoveryDisabledLanes |= u, vn |= u, n = 4;
                  break t;
                }
                u = ge, ge = n, u !== null && (ge === null ? ge = u : ge.push.apply(
                  ge,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          Tu(t, 0), zl(t, e, 0, !0);
          break;
        }
        t: {
          switch (l = t, u = n, u) {
            case 0:
            case 1:
              throw Error(N(345));
            case 4:
              if ((e & 4194048) !== e && (e & 62914560) !== e)
                break;
            case 6:
              zl(
                l,
                e,
                ke,
                !El
              );
              break t;
            case 2:
              ge = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(N(329));
          }
          if ((e & 62914560) === e && (n = es + 300 - Ae(), 10 < n)) {
            if (zl(
              l,
              e,
              ke,
              !El
            ), Yc(l, 0, !0) !== 0) break t;
            _a = e, l.timeoutHandle = Cd(
              _p.bind(
                null,
                l,
                a,
                ge,
                Uc,
                yr,
                e,
                ke,
                vn,
                Nu,
                El,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          _p(
            l,
            a,
            ge,
            Uc,
            yr,
            e,
            ke,
            vn,
            Nu,
            El,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    Aa(t);
  }
  function _p(t, e, a, l, n, u, i, o, c, s, f, p, d, h) {
    t.timeoutHandle = -1;
    var b = e.subtreeFlags, T = (u & 335544064) === u;
    if (p = null, (T || b & 8192 || (b & 16785408) === 16785408) && (p = {
      stylesheets: null,
      count: 0,
      imgCount: 0,
      imgBytes: 0,
      suspenseyImages: [],
      waitingForImages: !0,
      waitingForViewTransition: !1,
      unsuspend: Ta
    }, Ce = null, my(
      e,
      u,
      p
    ), T && (b = p, T = t.containerInfo, T = (T.nodeType === 9 ? T : T.ownerDocument).__reactViewTransition, T != null && (b.count++, b.waitingForViewTransition = !0, b = Li.bind(b), T.finished.then(b, b))), b = (u & 62914560) === u ? es - Ae() : (u & 4194048) === u ? gy - Ae() : 0, b = mw(
      p,
      b
    ), b !== null)) {
      _a = u, t.cancelPendingCommit = b(
        kp.bind(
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
          p,
          null,
          d,
          h
        )
      ), zl(t, u, i, !s);
      return;
    }
    kp(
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
      p
    );
  }
  function rN(t) {
    for (var e = t; ; ) {
      var a = e.tag;
      if ((a === 0 || a === 11 || a === 15) && e.flags & 16384 && (a = e.updateQueue, a !== null && (a = a.stores, a !== null)))
        for (var l = 0; l < a.length; l++) {
          var n = a[l], u = n.getSnapshot;
          n = n.value;
          try {
            if (!Re(u(), n)) return !1;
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
  function zl(t, e, a, l) {
    e = gv(t, e), e &= ~Bc, e &= ~vn, t.suspendedLanes |= e, t.pingedLanes &= ~e, l && (t.warmLanes |= e), l = t.expirationTimes;
    for (var n = e; 0 < n; ) {
      var u = 31 - Me(n), i = 1 << u;
      l[u] = -1, n &= ~i;
    }
    a !== 0 && bv(t, a, e);
  }
  function as() {
    return (ut & 6) === 0 ? (Fi(0, !1), !1) : !0;
  }
  function zd() {
    if (I !== null) {
      if (rt === 0)
        var t = I.return;
      else
        t = I, Xa = kn = null, cd(t), ru = null, Mi = 0, t = I;
      for (; t !== null; )
        Kg(t.alternate, t), t = t.return;
      I = null;
    }
  }
  function Tu(t, e) {
    var a = t.timeoutHandle;
    return a !== -1 && (t.timeoutHandle = -1, BN(a)), a = t.cancelPendingCommit, a !== null && (t.cancelPendingCommit = null, a()), _a = 0, zd(), pt = t, I = a = Va(t.current, null), P = e, rt = 0, ze = null, El = !1, Ru = Xi(t, e), Ed = !1, Nu = ke = Bc = vn = Yl = Bt = 0, ge = Ei = null, yr = !1, Ia = gv(t, e), Zc(), a;
  }
  function Ny(t, e) {
    Z = null, G.H = _c, e === Mu || e === Jc ? (e = tp(), rt = 3) : e === td ? (e = tp(), rt = 4) : rt = e === vd ? 8 : e !== null && typeof e == "object" && typeof e.then == "function" ? 6 : 1, ze = e, I === null && (Bt = 1, Cc(
      t,
      Ve(e, t.current)
    ));
  }
  function wy() {
    var t = ee.current;
    return t === null ? !0 : (P & 4194048) === P ? ue === null : (P & 62914560) === P || (P & 536870912) !== 0 ? t === ue : !1;
  }
  function Ty() {
    var t = G.H;
    return G.H = _c, t === null ? _c : t;
  }
  function Ey() {
    var t = G.A;
    return G.A = sN, t;
  }
  function Hc() {
    Bt = 4, El || (P & 4194048) !== P && ee.current !== null || (Ru = !0), (Yl & 134217727) === 0 && (vn & 134217727) === 0 || pt === null || zl(
      pt,
      P,
      ke,
      !1
    );
  }
  function yf(t, e, a) {
    var l = ut;
    ut |= 2;
    var n = Ty(), u = Ey();
    (pt !== t || P !== e) && (Uc = null, Tu(t, e)), e = !1;
    var i = Bt;
    t: do
      try {
        if (rt !== 0 && I !== null) {
          var o = I, c = ze;
          switch (rt) {
            case 8:
              zd(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              ee.current === null && (e = !0);
              var s = rt;
              if (rt = 0, ze = null, iu(t, o, c, s), a && Ru) {
                i = 0;
                break t;
              }
              break;
            default:
              s = rt, rt = 0, ze = null, iu(t, o, c, s);
          }
        }
        dN(), i = Bt;
        break;
      } catch (f) {
        Ny(t, f);
      }
    while (!0);
    return e && t.shellSuspendCounter++, Xa = kn = null, ut = l, G.H = n, G.A = u, I === null && (pt = null, P = 0, Zc()), i;
  }
  function dN() {
    for (; I !== null; ) zy(I);
  }
  function mN(t, e) {
    var a = ut;
    ut |= 2;
    var l = Ty(), n = Ey();
    pt !== t || P !== e ? (Uc = null, Rc = Ae() + 500, Tu(t, e)) : Ru = Xi(
      t,
      e
    );
    t: do
      try {
        if (rt !== 0 && I !== null) {
          e = I;
          var u = ze;
          e: switch (rt) {
            case 1:
              rt = 0, ze = null, iu(t, e, u, 1);
              break;
            case 2:
            case 9:
              if (Ph(u)) {
                rt = 0, ze = null, Cp(e);
                break;
              }
              e = function() {
                rt !== 2 && rt !== 9 || pt !== t || (rt = 7), Aa(t);
              }, u.then(e, e);
              break t;
            case 3:
              rt = 7;
              break t;
            case 4:
              rt = 5;
              break t;
            case 7:
              Ph(u) ? (rt = 0, ze = null, Cp(e)) : (rt = 0, ze = null, iu(t, e, u, 7));
              break;
            case 5:
              var i = null;
              switch (I.tag) {
                case 26:
                  i = I.memoizedState;
                case 5:
                case 27:
                  var o = I;
                  if (i ? Wy(i) : o.stateNode.complete) {
                    rt = 0, ze = null;
                    var c = o.sibling;
                    if (c !== null) I = c;
                    else {
                      var s = o.return;
                      s !== null ? (I = s, ls(s)) : I = null;
                    }
                    break e;
                  }
              }
              rt = 0, ze = null, iu(t, e, u, 5);
              break;
            case 6:
              rt = 0, ze = null, iu(t, e, u, 6);
              break;
            case 8:
              zd(), Bt = 6;
              break t;
            default:
              throw Error(N(462));
          }
        }
        hN();
        break;
      } catch (f) {
        Ny(t, f);
      }
    while (!0);
    return Xa = kn = null, G.H = l, G.A = n, ut = a, I !== null ? 0 : (pt = null, P = 0, Zc(), Bt);
  }
  function hN() {
    for (; I !== null && !Db(); )
      zy(I);
  }
  function zy(t) {
    var e = $g(t.alternate, t, Ia);
    t.memoizedProps = t.pendingProps, e === null ? ls(t) : I = e;
  }
  function Cp(t) {
    var e = t, a = e.alternate;
    switch (e.tag) {
      case 15:
      case 0:
        e = vp(
          a,
          e,
          e.pendingProps,
          e.type,
          void 0,
          P
        );
        break;
      case 11:
        e = vp(
          a,
          e,
          e.pendingProps,
          e.type.render,
          e.ref,
          P
        );
        break;
      case 5:
        cd(e);
        var l = e;
        l === Kt && (K ? (Sc(l), l.tag === 5 && l.stateNode != null && (wt = l.stateNode)) : (Sc(l), K = !0));
      default:
        Kg(a, e), e = I = Jv(e, Ia), e = $g(a, e, Ia);
    }
    t.memoizedProps = t.pendingProps, e === null ? ls(t) : I = e;
  }
  function iu(t, e, a, l) {
    Xa = kn = null, cd(e), ru = null, Mi = 0;
    var n = e.return;
    try {
      if (eN(
        t,
        n,
        e,
        a,
        P
      )) {
        Bt = 1, Cc(
          t,
          Ve(a, t.current)
        ), I = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw I = n, u;
      Bt = 1, Cc(
        t,
        Ve(a, t.current)
      ), I = null;
      return;
    }
    e.flags & 32768 ? (K || l === 1 ? t = !0 : Ru || (P & 536870912) !== 0 ? t = !1 : (El = t = !0, (l === 2 || l === 9 || l === 3 || l === 6) && (l = ee.current, l !== null && l.tag === 13 && (l.flags |= 16384))), Oy(e, t)) : ls(e);
  }
  function ls(t) {
    var e = t;
    do {
      if ((e.flags & 32768) !== 0) {
        Oy(
          e,
          El
        );
        return;
      }
      t = e.return;
      var a = uN(
        e.alternate,
        e,
        Ia
      );
      if (a !== null) {
        I = a;
        return;
      }
      if (e = e.sibling, e !== null) {
        I = e;
        return;
      }
      I = e = t;
    } while (e !== null);
    Bt === 0 && (Bt = 5);
  }
  function Oy(t, e) {
    do {
      var a = iN(t.alternate, t);
      if (a !== null) {
        a.flags &= 32767, I = a;
        return;
      }
      if (a = t.return, a !== null && (a.flags |= 32768, a.subtreeFlags = 0, a.deletions = null), !e && (t = t.sibling, t !== null)) {
        I = t;
        return;
      }
      I = t = a;
    } while (t !== null);
    Bt = 6, I = null;
  }
  function kp(t, e, a, l, n, u, i, o, c, s, f, p) {
    t.cancelPendingCommit = null;
    do
      ns();
    while (At !== 0);
    if ((ut & 6) !== 0) throw Error(N(327));
    if (e !== null) {
      if (e === t.current) throw Error(N(177));
      t === pt && (I = pt = null, P = 0), En = e, ia = t, _a = a, Sr = n, yy = l, pN(
        t,
        e,
        a,
        i,
        o,
        c,
        p
      );
    }
  }
  function pN(t, e, a, l, n, u, i) {
    var o = e.lanes | e.childLanes;
    if (br = o, o |= Kr, Yb(
      t,
      a,
      o,
      l,
      n,
      u
    ), pu = null, (a & 335544064) === a ? (vu = QS(t), l = 10262) : (vu = null, l = 10256), (e.subtreeFlags & l) !== 0 || (e.flags & l) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, NN(pc, function() {
      return Er(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), Dc = !1, l = (e.flags & 13878) !== 0, (e.subtreeFlags & 13878) !== 0 || l) {
      l = G.T, G.T = null, n = it.p, it.p = 2, u = ut, ut |= 4;
      try {
        oN(t, e, a);
      } finally {
        ut = u, it.p = n, G.T = l;
      }
    }
    At = 1, Dc ? hu = LN(
      i,
      t.containerInfo,
      vu,
      Nr,
      wr,
      gN,
      Tr,
      Er,
      vN,
      null,
      null
    ) : (Nr(), wr(), Tr());
  }
  function vN(t) {
    if (At !== 0) {
      var e = ia.onRecoverableError;
      e(t, { componentStack: null });
    }
  }
  function gN() {
    At === 3 && (At = 0, ry(En, ia), At = 4);
  }
  function Nr() {
    if (At === 1) {
      At = 0;
      var t = ia, e = En, a = _a, l = (e.flags & 13878) !== 0;
      if ((e.subtreeFlags & 13878) !== 0 || l) {
        l = G.T, G.T = null;
        var n = it.p;
        it.p = 2;
        var u = ut;
        ut |= 4;
        try {
          di = Mc = !1, sy(e, t, a), a = Cr;
          var i = Yv(t.containerInfo), o = a.focusedElem, c = a.selectionRange;
          if (i !== o && o && o.ownerDocument && jv(
            o.ownerDocument.documentElement,
            o
          )) {
            if (c !== null && $r(o)) {
              var s = c.start, f = c.end;
              if (f === void 0 && (f = s), "selectionStart" in o)
                o.selectionStart = s, o.selectionEnd = Math.min(
                  f,
                  o.value.length
                );
              else {
                var p = o.ownerDocument || document, d = p && p.defaultView || window;
                if (d.getSelection) {
                  var h = d.getSelection(), b = o.textContent.length, T = Math.min(c.start, b), R = c.end === void 0 ? T : Math.min(c.end, b);
                  !h.extend && T > R && (i = R, R = T, T = i);
                  var m = Vh(
                    o,
                    T
                  ), r = Vh(
                    o,
                    R
                  );
                  if (m && r && (h.rangeCount !== 1 || h.anchorNode !== m.node || h.anchorOffset !== m.offset || h.focusNode !== r.node || h.focusOffset !== r.offset)) {
                    var v = p.createRange();
                    v.setStart(m.node, m.offset), h.removeAllRanges(), T > R ? (h.addRange(v), h.extend(r.node, r.offset)) : (v.setEnd(r.node, r.offset), h.addRange(v));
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
          Cu = !!_r, Cr = _r = null;
        } finally {
          ut = u, it.p = n, G.T = l;
        }
      }
      t.current = e, At = 2;
    }
  }
  function wr() {
    if (At === 2) {
      At = 0;
      var t = ia, e = En, a = (e.flags & 8772) !== 0;
      if ((e.subtreeFlags & 8772) !== 0 || a) {
        a = G.T, G.T = null;
        var l = it.p;
        it.p = 2;
        var n = ut;
        ut |= 4;
        try {
          ly(t, e.alternate, e);
        } finally {
          ut = n, it.p = l, G.T = a;
        }
      }
      At = 3;
    }
  }
  function Tr() {
    if (At === 4 || At === 3) {
      At = 0;
      var t = hu;
      hu = null, Mb();
      var e = ia, a = En, l = _a, n = yy, u = (l & 335544064) === l ? 10262 : 10256;
      if ((a.subtreeFlags & u) !== 0 || (a.flags & u) !== 0 ? At = 5 : (At = 0, En = ia = null, _y(e, e.pendingLanes)), u = e.pendingLanes, u === 0 && (Bl = null), Yr(l), a = a.stateNode, De && typeof De.onCommitFiberRoot == "function")
        try {
          De.onCommitFiberRoot(
            Qi,
            a,
            void 0,
            (a.current.flags & 128) === 128
          );
        } catch {
        }
      if (n !== null) {
        a = G.T, u = it.p, it.p = 2, G.T = null;
        try {
          for (var i = e.onRecoverableError, o = 0; o < n.length; o++) {
            var c = n[o];
            i(c.value, {
              componentStack: c.stack
            });
          }
        } finally {
          G.T = a, it.p = u;
        }
      }
      if (n = pu, i = vu, vu = null, n !== null && (pu = null, i === null && (i = []), t !== null))
        for (c = 0; c < n.length; c++)
          a = (0, n[c])(
            i
          ), a !== void 0 && t.finished.finally(a);
      (_a & 3) !== 0 && ns(), Aa(e), u = e.pendingLanes, (l & 261930) !== 0 && (u & 42) !== 0 ? e === ic ? zi++ : (zi = 0, ic = e) : (zi = 0, ic = null), Fi(0, !1);
    }
  }
  function _y(t, e) {
    (t.pooledCacheLanes &= e) === 0 && (e = t.pooledCache, e != null && (t.pooledCache = null, Ki(e)));
  }
  function ns() {
    return hu !== null && (hu.skipTransition(), hu = null), Nr(), wr(), Tr(), Er();
  }
  function Er() {
    if (At !== 5) return !1;
    var t = ia, e = br;
    br = 0;
    var a = Yr(_a), l = G.T, n = it.p;
    try {
      it.p = 32 > a ? 32 : a, G.T = null, a = Sr, Sr = null;
      var u = ia, i = _a;
      if (At = 0, En = ia = null, _a = 0, (ut & 6) !== 0) throw Error(N(331));
      var o = ut;
      if (ut |= 4, py(u.current), dy(
        u,
        u.current,
        i,
        a
      ), ut = o, Fi(0, !1), De && typeof De.onPostCommitFiberRoot == "function")
        try {
          De.onPostCommitFiberRoot(Qi, u);
        } catch {
        }
      return !0;
    } finally {
      it.p = n, G.T = l, _y(t, e);
    }
  }
  function Ap(t, e, a) {
    e = Ve(a, e), e = lr(t.stateNode, e, 2), t = Al(t, e, 2), t !== null && (Vi(t, 2), Aa(t));
  }
  function mt(t, e, a) {
    if (t.tag === 3)
      Ap(t, t, a);
    else
      for (; e !== null; ) {
        if (e.tag === 3) {
          Ap(
            e,
            t,
            a
          );
          break;
        } else if (e.tag === 1) {
          var l = e.stateNode;
          if (typeof e.type.getDerivedStateFromError == "function" || typeof l.componentDidCatch == "function" && (Bl === null || !Bl.has(l))) {
            t = Ve(a, t), a = Gg(2), l = Al(e, a, 2), l !== null && (Qg(
              a,
              l,
              e,
              t
            ), Vi(l, 2), Aa(l));
            break;
          }
        }
        e = e.return;
      }
  }
  function bf(t, e, a) {
    var l = t.pingCache;
    if (l === null) {
      l = t.pingCache = new fN();
      var n = /* @__PURE__ */ new Set();
      l.set(e, n);
    } else
      n = l.get(e), n === void 0 && (n = /* @__PURE__ */ new Set(), l.set(e, n));
    n.has(a) || (Ed = !0, n.add(a), t = yN.bind(null, t, e, a), e.then(t, t));
  }
  function yN(t, e, a) {
    var l = t.pingCache;
    l !== null && l.delete(e), t.pingedLanes |= t.suspendedLanes & a, t.warmLanes &= ~a, pt === t && (P & a) === a && ((Bt === 4 || Bt === 3 && (P & 62914560) === P && 300 > Ae() - es) && (ut & 2) === 0 ? Tu(t, 0) : Bc |= a, Nu === P && (Nu = 0)), Aa(t);
  }
  function Cy(t, e) {
    e === 0 && (e = yv()), t = Cn(t, e), t !== null && (Vi(t, e), Aa(t));
  }
  function bN(t) {
    var e = t.memoizedState, a = 0;
    e !== null && (a = e.retryLane), Cy(t, a);
  }
  function SN(t, e) {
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
        throw Error(N(314));
    }
    l !== null && l.delete(e), Cy(t, a);
  }
  function NN(t, e) {
    return Lr(t, e);
  }
  var Eu = null, Kn = null, zr = !1, xc = !1, Sf = !1, Ol = 0;
  function Aa(t) {
    t !== Kn && t.next === null && (Kn === null ? Eu = Kn = t : Kn = Kn.next = t), xc = !0, zr || (zr = !0, TN());
  }
  function Fi(t, e) {
    if (!Sf && xc) {
      Sf = !0;
      do
        for (var a = !1, l = Eu; l !== null; ) {
          if (!e)
            if (t !== 0) {
              var n = l.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = l.suspendedLanes, o = l.pingedLanes;
                u = (1 << 31 - Me(42 | t) + 1) - 1, u &= n & ~(i & ~o), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (a = !0, Dp(l, u));
            } else
              u = P, u = Yc(
                l,
                l === pt ? u : 0,
                l.cancelPendingCommit !== null || l.timeoutHandle !== -1
              ), (u & 3) === 0 || Xi(l, u) || (a = !0, Dp(l, u));
          l = l.next;
        }
      while (a);
      Sf = !1;
    }
  }
  function wN() {
    ky();
  }
  function ky() {
    xc = zr = !1;
    var t = 0;
    Ol !== 0 && MN() && (t = Ol);
    for (var e = Ae(), a = null, l = Eu; l !== null; ) {
      var n = l.next, u = Ay(l, e);
      u === 0 ? (l.next = null, a === null ? Eu = n : a.next = n, n === null && (Kn = a)) : (a = l, (t !== 0 || (u & 3) !== 0) && (xc = !0)), l = n;
    }
    At !== 0 && At !== 5 || Fi(t, !1), Ol !== 0 && (Ol = 0);
  }
  function Ay(t, e) {
    for (var a = t.suspendedLanes, l = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - Me(u), o = 1 << i, c = n[i];
      c === -1 ? ((o & a) === 0 || (o & l) !== 0) && (n[i] = jb(o, e)) : c <= e && (t.expiredLanes |= o), u &= ~o;
    }
    if (e = pt, a = P, a = Yc(
      t,
      t === e ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l = t.callbackNode, a === 0 || t === e && (rt === 2 || rt === 9) || t.cancelPendingCommit !== null)
      return l !== null && l !== null && Fs(l), t.callbackNode = null, t.callbackPriority = 0;
    if ((a & 3) === 0 || Xi(t, a)) {
      if (e = a & -a, e === t.callbackPriority) return e;
      switch (l !== null && Fs(l), Yr(a)) {
        case 2:
        case 8:
          a = pv;
          break;
        case 32:
          a = pc;
          break;
        case 268435456:
          a = vv;
          break;
        default:
          a = pc;
      }
      return l = Dy.bind(null, t), a = Lr(a, l), t.callbackPriority = e, t.callbackNode = a, e;
    }
    return l !== null && l !== null && Fs(l), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function Dy(t, e) {
    if (At !== 0 && At !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var a = t.callbackNode;
    if (ns() && t.callbackNode !== a)
      return null;
    var l = P;
    return l = Yc(
      t,
      t === pt ? l : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l === 0 ? null : (Sy(t, l, e), Ay(t, Ae()), t.callbackNode != null && t.callbackNode === a ? Dy.bind(null, t) : null);
  }
  function Dp(t, e) {
    if (ns()) return null;
    Sy(t, e, !0);
  }
  function TN() {
    RN(function() {
      (ut & 6) !== 0 ? Lr(
        hv,
        wN
      ) : ky();
    });
  }
  function Od() {
    if (Ol === 0) {
      var t = Sn;
      t === 0 && (t = _o, _o <<= 1, (_o & 261888) === 0 && (_o = 256)), Ol = t;
    }
    return Ol;
  }
  function Mp(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : Ko(t);
  }
  function EN(t, e, a, l, n) {
    if (e === "submit" && a && a.stateNode === n) {
      var u = Mp(
        (n[we] || null).action
      ), i = l.submitter;
      i && (e = (e = i[we] || null) ? Mp(e.formAction) : i.getAttribute("formAction"), e !== null && (u = e, i = null));
      var o = new Qc(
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
                if (Ol !== 0) {
                  var c = new FormData(n, i);
                  er(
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
                typeof u == "function" && (o.preventDefault(), c = new FormData(n, i), er(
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
  for (Go = 0; Go < Xf.length; Go++)
    Qo = Xf[Go], Bp = Qo.toLowerCase(), Rp = Qo[0].toUpperCase() + Qo.slice(1), oa(
      Bp,
      "on" + Rp
    );
  var Qo, Bp, Rp, Go;
  oa(Qv, "onAnimationEnd");
  oa(Xv, "onAnimationIteration");
  oa(Vv, "onAnimationStart");
  oa("dblclick", "onDoubleClick");
  oa("focusin", "onFocus");
  oa("focusout", "onBlur");
  oa(US, "onTransitionRun");
  oa(HS, "onTransitionStart");
  oa(xS, "onTransitionCancel");
  oa(Zv, "onTransitionEnd");
  yu("onMouseEnter", ["mouseout", "mouseover"]);
  yu("onMouseLeave", ["mouseout", "mouseover"]);
  yu("onPointerEnter", ["pointerout", "pointerover"]);
  yu("onPointerLeave", ["pointerout", "pointerover"]);
  On(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  On(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  On("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  On(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  On(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  On(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var Ui = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), zN = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(Ui)
  );
  function My(t, e) {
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
              gc(f);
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
              gc(f);
            }
            n.currentTarget = null, u = c;
          }
      }
    }
  }
  function F(t, e) {
    var a = e[Ch];
    a === void 0 && (a = e[Ch] = /* @__PURE__ */ new Set());
    var l = t + "__bubble";
    a.has(l) || (By(e, t, 2, !1), a.add(l));
  }
  function Nf(t, e, a) {
    var l = 0;
    e && (l |= 4), By(
      a,
      t,
      l,
      e
    );
  }
  var Xo = "_reactListening" + Math.random().toString(36).slice(2);
  function _d(t) {
    if (!t[Xo]) {
      t[Xo] = !0, Ev.forEach(function(a) {
        a !== "selectionchange" && (zN.has(a) || Nf(a, !1, t), Nf(a, !0, t));
      });
      var e = t.nodeType === 9 ? t : t.ownerDocument;
      e === null || e[Xo] || (e[Xo] = !0, Nf("selectionchange", !1, e));
    }
  }
  function By(t, e, a, l) {
    switch (l0(e)) {
      case 2:
        var n = gw;
        break;
      case 8:
        n = yw;
        break;
      default:
        n = Rd;
    }
    a = n.bind(
      null,
      e,
      a,
      t
    ), n = void 0, !jf || e !== "touchstart" && e !== "touchmove" && e !== "wheel" || (n = !0), l ? n !== void 0 ? t.addEventListener(e, a, {
      capture: !0,
      passive: n
    }) : t.addEventListener(e, a, !0) : n !== void 0 ? t.addEventListener(e, a, {
      passive: n
    }) : t.addEventListener(e, a, !1);
  }
  function wf(t, e, a, l, n) {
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
            if (i = fn(o), i === null) return;
            if (c = i.tag, c === 5 || c === 6 || c === 26 || c === 27) {
              l = u = i;
              continue t;
            }
            o = o.parentNode;
          }
        }
        l = l.return;
      }
    Mv(function() {
      var s = u, f = Qr(a), p = [];
      t: {
        var d = $v.get(t);
        if (d !== void 0) {
          var h = Qc, b = t;
          switch (t) {
            case "keypress":
              if (Wo(a) === 0) break t;
            case "keydown":
            case "keyup":
              h = rS;
              break;
            case "focusin":
              b = "focus", h = lf;
              break;
            case "focusout":
              b = "blur", h = lf;
              break;
            case "beforeblur":
            case "afterblur":
              h = lf;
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
              h = Hh;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              h = Pb;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              h = vS;
              break;
            case Qv:
            case Xv:
            case Vv:
              h = aS;
              break;
            case Zv:
              h = yS;
              break;
            case "scroll":
            case "scrollend":
              h = Fb;
              break;
            case "wheel":
              h = SS;
              break;
            case "copy":
            case "cut":
            case "paste":
              h = nS;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              h = qh;
              break;
            case "submit":
              h = hS;
              break;
            case "toggle":
            case "beforetoggle":
              h = wS;
          }
          var T = (e & 4) !== 0, R = !T && (t === "scroll" || t === "scrollend"), m = T ? d !== null ? d + "Capture" : null : d;
          T = [];
          for (var r = s, v; r !== null; ) {
            var y = r;
            if (v = y.stateNode, y = y.tag, y !== 5 && y !== 26 && y !== 27 || v === null || m === null || (y = _i(r, m), y != null && T.push(
              Hi(r, y, v)
            )), R) break;
            r = r.return;
          }
          0 < T.length && (d = new h(
            d,
            b,
            null,
            a,
            f
          ), p.push({ event: d, listeners: T }));
        }
      }
      if ((e & 7) === 0) {
        t: {
          if (h = t === "mouseover" || t === "pointerover", d = t === "mouseout" || t === "pointerout", h && a !== Lf && (b = a.relatedTarget || a.fromElement) && (fn(b) || b[Au]))
            break t;
          (d || h) && (b = f.window === f ? f : (h = f.ownerDocument) ? h.defaultView || h.parentWindow : window, d ? (h = a.relatedTarget || a.toElement, d = s, h = h ? fn(h) : null, h !== null && (R = Gi(h), T = h.tag, h !== R || T !== 5 && T !== 27 && T !== 6) && (h = null)) : (d = null, h = s), d !== h && (T = Hh, y = "onMouseLeave", m = "onMouseEnter", r = "mouse", (t === "pointerout" || t === "pointerover") && (T = qh, y = "onPointerLeave", m = "onPointerEnter", r = "pointer"), R = d == null ? b : fi(d), v = h == null ? b : fi(h), b = new T(
            y,
            r + "leave",
            d,
            a,
            f
          ), b.target = R, b.relatedTarget = v, y = null, fn(f) === s && (T = new T(
            m,
            r + "enter",
            h,
            a,
            f
          ), T.target = v, T.relatedTarget = R, y = T), R = y, T = d && h ? _f(
            d,
            h,
            ON
          ) : null, d !== null && Up(
            p,
            b,
            d,
            T,
            !1
          ), h !== null && R !== null && Up(
            p,
            R,
            h,
            T,
            !0
          )));
        }
        t: {
          if (d = s ? fi(s) : window, h = d.nodeName && d.nodeName.toLowerCase(), h === "select" || h === "input" && d.type === "file")
            var O = Gh;
          else if (Yh(d))
            if (qv)
              O = MS;
            else {
              O = AS;
              var U = kS;
            }
          else
            h = d.nodeName, !h || h.toLowerCase() !== "input" || d.type !== "checkbox" && d.type !== "radio" ? s && Gr(s.elementType) && (O = Gh) : O = DS;
          if (O && (O = O(t, s))) {
            xv(
              p,
              O,
              a,
              f
            );
            break t;
          }
          U && U(t, d, s);
        }
        switch (U = s ? fi(s) : window, t) {
          case "focusin":
            (Yh(U) || U.contentEditable === "true") && (tu = U, Gf = s, pi = null);
            break;
          case "focusout":
            pi = Gf = tu = null;
            break;
          case "mousedown":
            Qf = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            Qf = !1, Zh(p, a, f);
            break;
          case "selectionchange":
            if (RS) break;
          case "keydown":
          case "keyup":
            Zh(p, a, f);
        }
        var B;
        if (Zr)
          t: {
            switch (t) {
              case "compositionstart":
                var A = "onCompositionStart";
                break t;
              case "compositionend":
                A = "onCompositionEnd";
                break t;
              case "compositionupdate":
                A = "onCompositionUpdate";
                break t;
            }
            A = void 0;
          }
        else
          Pn ? Uv(t, a) && (A = "onCompositionEnd") : t === "keydown" && a.keyCode === 229 && (A = "onCompositionStart");
        A && (Rv && a.locale !== "ko" && (Pn || A !== "onCompositionStart" ? A === "onCompositionEnd" && Pn && (B = Bv()) : (wl = f, Xr = "value" in wl ? wl.value : wl.textContent, Pn = !0)), U = qc(s, A), 0 < U.length && (A = new xh(
          A,
          t,
          null,
          a,
          f
        ), p.push({ event: A, listeners: U }), B ? A.data = B : (B = Hv(a), B !== null && (A.data = B)))), (B = ES ? zS(t, a) : OS(t, a)) && (A = qc(s, "onBeforeInput"), 0 < A.length && (U = new xh(
          "onBeforeInput",
          "beforeinput",
          null,
          a,
          f
        ), p.push({
          event: U,
          listeners: A
        }), U.data = B)), EN(
          p,
          t,
          s,
          a,
          f
        );
      }
      My(p, e);
    });
  }
  function Hi(t, e, a) {
    return {
      instance: t,
      listener: e,
      currentTarget: a
    };
  }
  function qc(t, e) {
    for (var a = e + "Capture", l = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = _i(t, a), n != null && l.unshift(
        Hi(t, n, u)
      ), n = _i(t, e), n != null && l.push(
        Hi(t, n, u)
      )), t.tag === 3) return l;
      t = t.return;
    }
    return [];
  }
  function ON(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function Up(t, e, a, l, n) {
    for (var u = e._reactName, i = []; a !== null && a !== l; ) {
      var o = a, c = o.alternate, s = o.stateNode;
      if (o = o.tag, c !== null && c === l) break;
      o !== 5 && o !== 26 && o !== 27 || s === null || (c = s, n ? (s = _i(a, u), s != null && i.unshift(
        Hi(a, s, c)
      )) : n || (s = _i(a, u), s != null && i.push(
        Hi(a, s, c)
      ))), a = a.return;
    }
    i.length !== 0 && t.push({ event: e, listeners: i });
  }
  var _N = /\r\n?/g, CN = /\u0000|\uFFFD/g;
  function Hp(t) {
    return (typeof t == "string" ? t : "" + t).replace(_N, `
`).replace(CN, "");
  }
  function Ry(t, e) {
    return e = Hp(e), Hp(t) === e;
  }
  function dt(t, e, a, l, n, u) {
    switch (a) {
      case "children":
        if (typeof l == "string")
          e === "body" || e === "textarea" && l === "" || bu(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          e !== "body" && bu(t, "" + l);
        else return;
        break;
      case "className":
        Ao(t, "class", l);
        break;
      case "tabIndex":
        Ao(t, "tabindex", l);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        Ao(t, a, l);
        break;
      case "style":
        Dv(t, l, u);
        return;
      case "data":
        if (e !== "object") {
          Ao(t, "data", l);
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
        l = Ko(l), t.setAttribute(a, l);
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
          typeof u == "function" && (a === "formAction" ? (e !== "input" && dt(t, e, "name", n.name, n, null), dt(
            t,
            e,
            "formEncType",
            n.formEncType,
            n,
            null
          ), dt(
            t,
            e,
            "formMethod",
            n.formMethod,
            n,
            null
          ), dt(
            t,
            e,
            "formTarget",
            n.formTarget,
            n,
            null
          )) : (dt(t, e, "encType", n.encType, n, null), dt(t, e, "method", n.method, n, null), dt(t, e, "target", n.target, n, null)));
        if (l == null || typeof l == "symbol" || typeof l == "boolean") {
          t.removeAttribute(a);
          break;
        }
        l = Ko(l), t.setAttribute(a, l);
        break;
      case "onClick":
        l != null && (t.onclick = Ta);
        return;
      case "onScroll":
        l != null && F("scroll", t);
        return;
      case "onScrollEnd":
        l != null && F("scrollend", t);
        return;
      case "dangerouslySetInnerHTML":
        if (l != null) {
          if (typeof l != "object" || !("__html" in l))
            throw Error(N(61));
          if (a = l.__html, a != null) {
            if (n.children != null) throw Error(N(60));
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
        a = Ko(l), t.setAttributeNS(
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
        F("beforetoggle", t), F("toggle", t), $o(t, "popover", l);
        break;
      case "xlinkActuate":
        Ya(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          l
        );
        break;
      case "xlinkArcrole":
        Ya(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          l
        );
        break;
      case "xlinkRole":
        Ya(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          l
        );
        break;
      case "xlinkShow":
        Ya(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          l
        );
        break;
      case "xlinkTitle":
        Ya(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          l
        );
        break;
      case "xlinkType":
        Ya(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          l
        );
        break;
      case "xmlBase":
        Ya(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          l
        );
        break;
      case "xmlLang":
        Ya(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          l
        );
        break;
      case "xmlSpace":
        Ya(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          l
        );
        break;
      case "is":
        $o(t, "is", l);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < a.length) || a[0] !== "o" && a[0] !== "O" || a[1] !== "n" && a[1] !== "N")
          a = Jb.get(a) || a, $o(t, a, l);
        else return;
    }
    nt = !0;
  }
  function Or(t, e, a, l, n, u) {
    switch (a) {
      case "style":
        Dv(t, l, u);
        return;
      case "dangerouslySetInnerHTML":
        if (l != null) {
          if (typeof l != "object" || !("__html" in l))
            throw Error(N(61));
          if (a = l.__html, a != null) {
            if (n.children != null) throw Error(N(60));
            u?.__html !== a && (() => {
              throw Error("This page makes no HTML from text.");
            })();
          }
        }
        break;
      case "children":
        if (typeof l == "string") bu(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          bu(t, "" + l);
        else return;
        break;
      case "onScroll":
        l != null && F("scroll", t);
        return;
      case "onScrollEnd":
        l != null && F("scrollend", t);
        return;
      case "onClick":
        l != null && (t.onclick = Ta);
        return;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "ref":
        return;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!zv.hasOwnProperty(a))
          t: {
            if (a[0] === "o" && a[1] === "n" && (n = a.endsWith("Capture"), u = a.slice(2, n ? a.length - 7 : void 0), e = t[we] || null, e = e != null ? e[a] : null, typeof e == "function" && t.removeEventListener(u, e, n), typeof l == "function")) {
              typeof e != "function" && e !== null && (a in t ? t[a] = null : t.hasAttribute(a) && t.removeAttribute(a)), t.addEventListener(u, l, n);
              break t;
            }
            nt = !0, a in t ? t[a] = l : l === !0 ? t.setAttribute(a, "") : $o(t, a, l);
          }
        return;
    }
    nt = !0;
  }
  function te(t, e, a) {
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
                  throw Error(N(137, e));
                default:
                  dt(t, e, u, i, a, null);
              }
          }
        n && dt(t, e, "srcSet", a.srcSet, a, null), l && dt(t, e, "src", a.src, a, null);
        return;
      case "input":
        F("invalid", t);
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
                    throw Error(N(137, e));
                  break;
                default:
                  dt(t, e, l, f, a, null);
              }
          }
        Cv(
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
        F("invalid", t), l = i = u = null;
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
                dt(t, e, n, o, a, null);
            }
        e = u, a = i, t.multiple = !!l, e != null ? cu(t, !!l, e, !1) : a != null && cu(t, !!l, a, !0);
        return;
      case "textarea":
        F("invalid", t), u = n = l = null;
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
                if (o != null) throw Error(N(91));
                break;
              default:
                dt(t, e, i, o, a, null);
            }
        Av(t, l, n, u);
        return;
      case "option":
        for (c in a)
          a.hasOwnProperty(c) && (l = a[c], l != null) && (c === "selected" ? t.selected = l && typeof l != "function" && typeof l != "symbol" : dt(t, e, c, l, a, null));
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
        for (l = 0; l < Ui.length; l++)
          F(Ui[l], t);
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
        for (s in a)
          if (a.hasOwnProperty(s) && (l = a[s], l != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                throw Error(N(137, e));
              default:
                dt(t, e, s, l, a, null);
            }
        return;
      default:
        if (Gr(e)) {
          for (f in a)
            a.hasOwnProperty(f) && (l = a[f], l !== void 0 && Or(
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
      a.hasOwnProperty(o) && (l = a[o], l != null && dt(t, e, o, l, a, null));
  }
  var kN = {};
  function AN(t, e, a, l) {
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
        for (h in a) {
          var p = a[h];
          if (a.hasOwnProperty(h) && p != null)
            switch (h) {
              case "checked":
                break;
              case "value":
                break;
              case "defaultValue":
                c = p;
              default:
                l.hasOwnProperty(h) || dt(t, e, h, null, l, p);
            }
        }
        for (var d in l) {
          var h = l[d];
          if (p = a[d], l.hasOwnProperty(d) && (h != null || p != null))
            switch (d) {
              case "type":
                h !== p && (nt = !0), u = h;
                break;
              case "name":
                h !== p && (nt = !0), n = h;
                break;
              case "checked":
                h !== p && (nt = !0), s = h;
                break;
              case "defaultChecked":
                h !== p && (nt = !0), f = h;
                break;
              case "value":
                h !== p && (nt = !0), i = h;
                break;
              case "defaultValue":
                h !== p && (nt = !0), o = h;
                break;
              case "children":
              case "dangerouslySetInnerHTML":
                if (h != null)
                  throw Error(N(137, e));
                break;
              default:
                h !== p && dt(
                  t,
                  e,
                  d,
                  h,
                  l,
                  p
                );
            }
        }
        qf(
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
        for (u in a)
          if (c = a[u], a.hasOwnProperty(u) && c != null)
            switch (u) {
              case "value":
                break;
              case "multiple":
                h = c;
              default:
                l.hasOwnProperty(u) || dt(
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
                u !== c && (nt = !0), d = u;
                break;
              case "defaultValue":
                u !== c && (nt = !0), o = u;
                break;
              case "multiple":
                u !== c && (nt = !0), i = u;
              default:
                u !== c && dt(
                  t,
                  e,
                  n,
                  u,
                  l,
                  c
                );
            }
        e = o, a = i, l = h, d != null ? cu(t, !!a, d, !1) : !!l != !!a && (e != null ? cu(t, !!a, e, !0) : cu(t, !!a, a ? [] : "", !1));
        return;
      case "textarea":
        h = d = null;
        for (o in a)
          if (n = a[o], a.hasOwnProperty(o) && n != null && !l.hasOwnProperty(o))
            switch (o) {
              case "value":
                break;
              case "children":
                break;
              default:
                dt(t, e, o, null, l, n);
            }
        for (i in l)
          if (n = l[i], u = a[i], l.hasOwnProperty(i) && (n != null || u != null))
            switch (i) {
              case "value":
                n !== u && (nt = !0), d = n;
                break;
              case "defaultValue":
                n !== u && (nt = !0), h = n;
                break;
              case "children":
                break;
              case "dangerouslySetInnerHTML":
                if (n != null) throw Error(N(91));
                break;
              default:
                n !== u && dt(t, e, i, n, l, u);
            }
        kv(t, d, h);
        return;
      case "option":
        for (var b in a)
          d = a[b], a.hasOwnProperty(b) && d != null && !l.hasOwnProperty(b) && (b === "selected" ? t.selected = !1 : dt(
            t,
            e,
            b,
            null,
            l,
            d
          ));
        for (c in l)
          d = l[c], h = a[c], l.hasOwnProperty(c) && d !== h && (d != null || h != null) && (c === "selected" ? (d !== h && (nt = !0), t.selected = d && typeof d != "function" && typeof d != "symbol") : dt(
            t,
            e,
            c,
            d,
            l,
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
        for (var T in a)
          d = a[T], a.hasOwnProperty(T) && d != null && !l.hasOwnProperty(T) && dt(t, e, T, null, l, d);
        for (s in l)
          if (d = l[s], h = a[s], l.hasOwnProperty(s) && d !== h && (d != null || h != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                if (d != null)
                  throw Error(N(137, e));
                break;
              default:
                dt(
                  t,
                  e,
                  s,
                  d,
                  l,
                  h
                );
            }
        return;
      default:
        if (Gr(e)) {
          for (var R in a)
            d = a[R], a.hasOwnProperty(R) && d !== void 0 && !l.hasOwnProperty(R) && Or(
              t,
              e,
              R,
              void 0,
              l,
              d
            );
          for (f in l)
            d = l[f], h = a[f], !l.hasOwnProperty(f) || d === h || d === void 0 && h === void 0 || Or(
              t,
              e,
              f,
              d,
              l,
              h
            );
          return;
        }
    }
    for (var m in a)
      d = a[m], a.hasOwnProperty(m) && d != null && !l.hasOwnProperty(m) && dt(t, e, m, null, l, d);
    for (p in l)
      d = l[p], h = a[p], !l.hasOwnProperty(p) || d === h || d == null && h == null || dt(t, e, p, d, l, h);
  }
  function xp(t) {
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
  function DN() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, e = 0, a = performance.getEntriesByType("resource"), l = 0; l < a.length; l++) {
        var n = a[l], u = n.transferSize, i = n.initiatorType, o = n.duration;
        if (u && o && xp(i)) {
          for (i = 0, o = n.responseEnd, l += 1; l < a.length; l++) {
            var c = a[l], s = c.startTime;
            if (s > o) break;
            var f = c.transferSize, p = c.initiatorType;
            f && xp(p) && (c = c.responseEnd, i += f * (c < o ? 1 : (o - s) / (c - s)));
          }
          if (--l, e += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return e / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var _r = null, Cr = null;
  function xi(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function qp(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function Uy(t, e) {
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
  function Hy(t, e, a, l) {
    return a = xi(
      a
    ).createElement(t), a[Wt] = l, a[we] = e, te(a, t, e), $t(a), a;
  }
  function kr(t, e) {
    return t === "textarea" || t === "noscript" || typeof e.children == "string" || typeof e.children == "number" || typeof e.children == "bigint" || typeof e.dangerouslySetInnerHTML == "object" && e.dangerouslySetInnerHTML !== null && e.dangerouslySetInnerHTML.__html != null;
  }
  var Tf = null;
  function MN() {
    var t = window.event;
    return t && t.type === "popstate" ? t === Tf ? !1 : (Tf = t, !0) : (Tf = null, !1);
  }
  var Cd = typeof setTimeout == "function" ? setTimeout : void 0, BN = typeof clearTimeout == "function" ? clearTimeout : void 0, Lp = typeof Promise == "function" ? Promise : void 0, jp = typeof requestAnimationFrame == "function" ? requestAnimationFrame : Cd, RN = typeof queueMicrotask == "function" ? queueMicrotask : typeof Lp < "u" ? function(t) {
    return Lp.resolve(null).then(t).catch(UN);
  } : Cd;
  function UN(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function Ql(t) {
    return t === "head";
  }
  function Yp(t, e) {
    var a = e, l = 0;
    do {
      var n = a.nextSibling;
      if (t.removeChild(a), n && n.nodeType === 8)
        if (a = n.data, a === "/$" || a === "/&") {
          if (l === 0) {
            t.removeChild(n), ku(e);
            return;
          }
          l--;
        } else if (a === "$" || a === "$?" || a === "$~" || a === "$!" || a === "&")
          l++;
        else if (a === "html")
          zf(
            t.ownerDocument.documentElement
          );
        else if (a === "head") {
          a = t.ownerDocument.head, zf(a);
          for (var u = a.firstChild; u; ) {
            var i = u.nextSibling, o = u.nodeName;
            u[Zi] || o === "SCRIPT" || o === "STYLE" || o === "LINK" && u.rel.toLowerCase() === "stylesheet" || a.removeChild(u), u = i;
          }
        } else
          a === "body" && zf(t.ownerDocument.body);
      a = n;
    } while (a);
    ku(e);
  }
  function Gp(t, e) {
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
  function xy(t, e, a) {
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
  function qy(t, e) {
    t = t.style, e = e.style;
    var a = e != null ? e.hasOwnProperty("viewTransitionName") ? e.viewTransitionName : e.hasOwnProperty("view-transition-name") ? e["view-transition-name"] : null : null;
    t.viewTransitionName = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), a = e != null ? e.hasOwnProperty("viewTransitionClass") ? e.viewTransitionClass : e.hasOwnProperty("view-transition-class") ? e["view-transition-class"] : null : null, t.viewTransitionClass = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), t.display === "inline-block" && (e == null ? t.display = t.margin = "" : (a = e.display, t.display = a == null || typeof a == "boolean" ? "" : a, a = e.margin, a != null ? t.margin = a : (a = e.hasOwnProperty("marginTop") ? e.marginTop : e["margin-top"], t.marginTop = a == null || typeof a == "boolean" ? "" : a, e = e.hasOwnProperty("marginBottom") ? e.marginBottom : e["margin-bottom"], t.marginBottom = e == null || typeof e == "boolean" ? "" : e)));
  }
  function Ly(t, e, a) {
    return a = a.ownerDocument.defaultView, {
      rect: t,
      abs: e.position === "absolute" || e.position === "fixed",
      clip: e.clipPath !== "none" || e.overflow !== "visible" || e.filter !== "none" || e.mask !== "none" || e.mask !== "none" || e.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= a.innerHeight && t.left <= a.innerWidth
    };
  }
  function Ar(t) {
    var e = t.getBoundingClientRect(), a = getComputedStyle(t);
    return Ly(e, a, t);
  }
  function HN(t) {
    var e = t.getBoundingClientRect();
    e = new DOMRect(
      e.x + 2e4,
      e.y + 2e4,
      e.width,
      e.height
    );
    var a = getComputedStyle(t);
    return Ly(e, a, t);
  }
  function xN(t) {
    return t.documentElement.clientHeight;
  }
  function qN(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function LN(t, e, a, l, n, u, i, o, c) {
    var s = e.nodeType === 9 ? e : e.ownerDocument;
    try {
      var f = s.startViewTransition({
        update: function() {
          var d = s.defaultView, h = d.navigation && d.navigation.transition, b = s.fonts.status;
          l();
          var T = [];
          if (b === "loaded" && (xN(s), s.fonts.status === "loading" && T.push(s.fonts.ready)), b = T.length, t !== null)
            for (var R = t.suspenseyImages, m = 0, r = 0; r < R.length; r++) {
              var v = R[r];
              if (!v.complete) {
                var y = v.getBoundingClientRect();
                if (0 < y.bottom && 0 < y.right && y.top < d.innerHeight && y.left < d.innerWidth) {
                  if (m += Fy(v), m > sc) {
                    T.length = b;
                    break;
                  }
                  v = new Promise(
                    qN.bind(v)
                  ), T.push(v);
                }
              }
            }
          if (0 < T.length)
            return d = Promise.race([
              Promise.all(T),
              new Promise(function(O) {
                return setTimeout(O, 500);
              })
            ]).then(n, n), (h ? Promise.allSettled([h.finished, d]) : d).then(u, u);
          if (n(), h)
            return h.finished.then(
              u,
              u
            );
          u();
        },
        types: a
      });
      s.__reactViewTransition = f;
      var p = [];
      return f.ready.then(
        function() {
          for (var d = s.documentElement.getAnimations({
            subtree: !0
          }), h = 0; h < d.length; h++) {
            var b = d[h], T = b.effect, R = T.pseudoElement;
            if (R != null && R.startsWith("::view-transition")) {
              p.push(b), b = T.getKeyframes();
              for (var m = R = void 0, r = !0, v = 0; v < b.length; v++) {
                var y = b[v], O = y.width;
                if (R === void 0) R = O;
                else if (R !== O) {
                  r = !1;
                  break;
                }
                if (O = y.height, m === void 0) m = O;
                else if (m !== O) {
                  r = !1;
                  break;
                }
                delete y.width, delete y.height, y.transform === "none" && delete y.transform;
              }
              r && R !== void 0 && m !== void 0 && (T.setKeyframes(b), r = getComputedStyle(
                T.target,
                T.pseudoElement
              ), r.width !== R || r.height !== m) && (r = b[0], r.width = R, r.height = m, r = b[b.length - 1], r.width = R, r.height = m, T.setKeyframes(b));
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
        for (var d = 0; d < p.length; d++)
          p[d].cancel();
        s.__reactViewTransition === f && (s.__reactViewTransition = null), o();
      }), f;
    } catch {
      return l(), n(), i(), null;
    }
  }
  function rn(t, e) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + e + ")";
  }
  rn.prototype.animate = function(t, e) {
    return e = typeof e == "number" ? { duration: e } : vt({}, e), e.pseudoElement = this._selector, this._scope.animate(t, e);
  };
  rn.prototype.getAnimations = function() {
    for (var t = this._scope, e = this._selector, a = t.getAnimations({ subtree: !0 }), l = [], n = 0; n < a.length; n++) {
      var u = a[n].effect;
      u !== null && u.target === t && u.pseudoElement === e && l.push(a[n]);
    }
    return l;
  };
  rn.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function jy(t) {
    return {
      name: t,
      group: new rn("group", t),
      imagePair: new rn("image-pair", t),
      old: new rn("old", t),
      new: new rn("new", t)
    };
  }
  function Ue(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  Ue.prototype.addEventListener = function(t, e, a) {
    var l = null, n = null;
    if (!(a != null && typeof a != "boolean" && (l = a.signal || null, l !== null && l.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (Yy(u, t, e, a) === -1) {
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
        ), l.addEventListener("abort", n, { once: !0 }), n = l.removeEventListener.bind(l, "abort", n)), l = zu(a), u.push({
          type: t,
          listener: e,
          optionsOrUseCapture: a,
          attachedListener: o,
          cleanup: n
        }), Ne(
          this._fragmentFiber.child,
          !1,
          jN,
          t,
          o,
          l
        );
      }
      this._eventListeners = u;
    }
  };
  function jN(t, e, a, l) {
    return jt(t).addEventListener(
      e,
      a,
      l
    ), !1;
  }
  Ue.prototype.removeEventListener = function(t, e, a) {
    var l = this._eventListeners;
    if (l !== null && (e = Yy(
      l,
      t,
      e,
      a
    ), e !== -1)) {
      var n = l[e];
      a = n.attachedListener;
      var u = n.cleanup;
      n = zu(n.optionsOrUseCapture), Ne(
        this._fragmentFiber.child,
        !1,
        YN,
        t,
        a,
        n
      ), l.splice(e, 1), u !== null && u();
    }
  };
  function YN(t, e, a, l) {
    return jt(t).removeEventListener(
      e,
      a,
      l
    ), !1;
  }
  function zu(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function Qp(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function Yy(t, e, a, l) {
    if (t.length === 0) return -1;
    l = Qp(l);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === e && u.listener === a && Qp(u.optionsOrUseCapture) === l)
        return n;
    }
    return -1;
  }
  Ue.prototype.dispatchEvent = function(t) {
    var e = zn(
      this._fragmentFiber
    );
    if (e === null) return !0;
    e = jt(e);
    var a = this._eventListeners;
    if (a !== null && 0 < a.length || !t.bubbles) {
      var l = e.nodeType === 9 ? e.createComment("") : document.createTextNode("");
      if (a)
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.addEventListener(
            u.type,
            u.attachedListener,
            zu(u.optionsOrUseCapture)
          );
        }
      if (e.appendChild(l), t = l.dispatchEvent(t), a)
        for (n = 0; n < a.length; n++)
          u = a[n], l.removeEventListener(
            u.type,
            u.attachedListener,
            zu(u.optionsOrUseCapture)
          );
      return e.removeChild(l), t;
    }
    return e.dispatchEvent(t);
  };
  Ue.prototype.focus = function(t) {
    Ne(
      this._fragmentFiber.child,
      !0,
      Gy,
      t,
      void 0,
      void 0
    );
  };
  function Gy(t, e) {
    return t.tag === 6 ? !1 : (t = jt(t), PN(t, e));
  }
  Ue.prototype.focusLast = function(t) {
    var e = [];
    Ne(
      this._fragmentFiber.child,
      !0,
      kd,
      e,
      void 0,
      void 0
    );
    for (var a = e.length - 1; 0 <= a && !Gy(e[a], t); a--) ;
  };
  function kd(t, e) {
    return e.push(t), !1;
  }
  Ue.prototype.blur = function() {
    var t = zn(
      this._fragmentFiber
    );
    t !== null && (t = jt(t), t = xi(t).activeElement, t !== null && Ne(
      this._fragmentFiber.child,
      !1,
      GN,
      t,
      void 0,
      void 0
    ));
  };
  function GN(t, e) {
    return t.tag === 6 ? !1 : (t = jt(t), t === e || t.contains(e) ? (e.blur(), !0) : !1);
  }
  Ue.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), Ne(
      this._fragmentFiber.child,
      !1,
      QN,
      t,
      void 0,
      void 0
    );
  };
  function QN(t, e) {
    return t.tag === 6 || (t = jt(t), e.observe(t)), !1;
  }
  Ue.prototype.unobserveUsing = function(t) {
    var e = this._observers;
    if (e !== null && e.has(t)) {
      e.delete(t), Ne(
        this._fragmentFiber.child,
        !1,
        XN,
        t,
        void 0,
        void 0
      );
      for (var a = e = 0; a < ua.length; a++) {
        var l = ua[a];
        l.fragmentInstance === this && l.observer === t ? t.unobserve(l.instance) : ua[e++] = l;
      }
      ua.length = e;
    }
  };
  function XN(t, e) {
    return t.tag === 6 || (t = jt(t), e.unobserve(t)), !1;
  }
  var ua = [], Ef = !1;
  function VN(t, e, a) {
    ua.push({
      fragmentInstance: t,
      observer: e,
      instance: a
    }), Ef || (Ef = !0, tw(function() {
      Ef = !1;
      var l = ua;
      ua = [];
      for (var n = 0; n < l.length; n++) {
        var u = l[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  Ue.prototype.getClientRects = function() {
    var t = [];
    return Ne(
      this._fragmentFiber.child,
      !1,
      ZN,
      t,
      void 0,
      void 0
    ), t;
  };
  function ZN(t, e) {
    if (t.tag === 6) {
      t = t.stateNode;
      var a = t.ownerDocument.createRange();
      a.selectNodeContents(t), e.push.apply(e, a.getClientRects());
    } else
      t = jt(t), e.push.apply(e, t.getClientRects());
    return !1;
  }
  Ue.prototype.getRootNode = function(t) {
    var e = zn(
      this._fragmentFiber
    );
    return e === null ? this : jt(e).getRootNode(t);
  };
  Ue.prototype.compareDocumentPosition = function(t) {
    var e = zn(
      this._fragmentFiber
    );
    if (e === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var a = [];
    Ne(
      this._fragmentFiber.child,
      !1,
      kd,
      a,
      void 0,
      void 0
    );
    var l = jt(e);
    if (a.length === 0) {
      if (a = l, wh(this._fragmentFiber)) {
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
      return a === t ? n = Node.DOCUMENT_POSITION_CONTAINS : l & Node.DOCUMENT_POSITION_CONTAINED_BY && (a = fv(e)[1], a === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = jt(a).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    e = jt(a[0]), n = jt(a[a.length - 1]);
    var u = wh(this._fragmentFiber) ? e.parentElement : l;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    l = u.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = e.compareDocumentPosition(t), o = n.compareDocumentPosition(t), c = i & Node.DOCUMENT_POSITION_CONTAINED_BY || o & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return o = l && u && i & Node.DOCUMENT_POSITION_FOLLOWING && o & Node.DOCUMENT_POSITION_PRECEDING, e = l && e === t || u && n === t || c || o ? Node.DOCUMENT_POSITION_CONTAINED_BY : !l && e === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, e & Node.DOCUMENT_POSITION_DISCONNECTED || e & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || $N(
      e,
      this._fragmentFiber,
      a[0],
      a[a.length - 1],
      t
    ) ? e : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function $N(t, e, a, l, n) {
    var u = fn(n);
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
        for (u = e, e = zn(e); u !== null; ) {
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
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((e = !!u) && !(e = u === a) && (e = _f(
      a,
      u,
      Th
    ), e === null ? e = !1 : (Ne(
      e,
      !0,
      Tb,
      u,
      a
    ), u = Jn, Jn = null, e = u !== null)), e) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((e = !!u) && !(e = u === l) && (e = _f(
      l,
      u,
      Th
    ), e === null ? e = !1 : (Ne(
      e,
      !0,
      Eb,
      u,
      l
    ), u = Jn, Of = Jn = null, e = u !== null)), e) : !1;
  }
  function Xp(t, e) {
    var a = t.ownerDocument.createRange();
    a.selectNodeContents(t), t = a.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      e ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  Ue.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(N(566));
    var e = [];
    Ne(
      this._fragmentFiber.child,
      !1,
      kd,
      e,
      void 0,
      void 0
    );
    var a = t !== !1;
    if (e.length === 0) {
      var l = fv(
        this._fragmentFiber
      );
      if (l = a ? l[1] || l[0] || zn(this._fragmentFiber) : l[0] || l[1], l === null) return;
      if (l.tag === 6) {
        t = jt(l), Xp(t, a);
        return;
      }
      if (l = jt(l), l.nodeType !== 9) {
        if (l.nodeType === 11) {
          a = "host" in l ? l.host : null, a !== null && a.scrollIntoView(t);
          return;
        }
        l.scrollIntoView(t);
      }
    }
    for (l = a ? e.length - 1 : 0; l !== (a ? -1 : e.length); ) {
      var n = e[l];
      n.tag === 6 ? (n = jt(n), Xp(n, a)) : jt(n).scrollIntoView(t), l += a ? -1 : 1;
    }
  };
  function KN(t, e) {
    return t = jt(t), Qy(t, e), !1;
  }
  function Qy(t, e) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(e);
  }
  function Xy(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.addEventListener(
          n.type,
          n.attachedListener,
          zu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      for (var i = 0, o = 0; o < ua.length; o++) {
        var c = ua[o];
        (c.fragmentInstance !== e || c.observer !== u || c.instance !== t) && (ua[i++] = c);
      }
      ua.length = i, u.observe(t);
    }), Qy(t, e));
  }
  function JN(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.removeEventListener(
          n.type,
          n.attachedListener,
          zu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      typeof u.rootMargin == "string" ? VN(
        e,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(e));
  }
  function Dr(t) {
    var e = t.firstChild;
    for (e && e.nodeType === 10 && (e = e.nextSibling); e; ) {
      var a = e;
      switch (e = e.nextSibling, a.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          Dr(a), Gc(a);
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
  function WN(t, e, a, l) {
    for (; t.nodeType === 1; ) {
      var n = a;
      if (t.nodeName.toLowerCase() !== e.toLowerCase()) {
        if (!l && (t.nodeName !== "INPUT" || t.type !== "hidden"))
          break;
      } else if (l) {
        if (!t[Zi])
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
      if (t = $e(t.nextSibling), t === null) break;
    }
    return null;
  }
  function FN(t, e, a) {
    if (e === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !a || (t = $e(t.nextSibling), t === null)) return null;
    return t;
  }
  function Vy(t, e) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = $e(t.nextSibling), t === null)) return null;
    return t;
  }
  function Mr(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function Ad(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function IN(t, e) {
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
  function $e(t) {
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
  var Br = null;
  function Vp(t) {
    t = t.nextSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var a = t.data;
        if (a === "/$" || a === "/&") {
          if (e === 0)
            return $e(t.nextSibling);
          e--;
        } else
          a !== "$" && a !== "$!" && a !== "$?" && a !== "$~" && a !== "&" || e++;
      }
      t = t.nextSibling;
    }
    return null;
  }
  function Zp(t) {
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
  function PN(t, e) {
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
  function tw(t) {
    jp(function() {
      jp(function(e) {
        return t(e);
      });
    });
  }
  function Zy(t, e, a) {
    switch (e = xi(a), t) {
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
  function $y(t, e, a) {
    for (var l in a) {
      var n = a[l];
      a.hasOwnProperty(l) && n != null && dt(t, e, l, null, kN, n);
    }
    a.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === Ta && (t.onclick = null), Gc(t);
  }
  function zf(t) {
    for (var e = t.attributes; e.length; )
      t.removeAttributeNode(e[0]);
    Gc(t);
  }
  var Ke = /* @__PURE__ */ new Map(), $p = /* @__PURE__ */ new Set();
  function qi(t) {
    if (typeof t.getRootNode == "function") {
      var e = t.getRootNode();
      if (e.nodeType === 9 || e.nodeType === 11) return e;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var el = it.d;
  it.d = {
    f: ew,
    r: aw,
    D: lw,
    C: nw,
    L: uw,
    m: iw,
    X: cw,
    S: ow,
    M: sw
  };
  function ew() {
    var t = el.f(), e = as();
    return t || e;
  }
  function aw(t) {
    var e = Du(t);
    e !== null && e.tag === 5 && e.type === "form" ? Dg(e) : el.r(t);
  }
  var Uu = typeof document > "u" ? null : document;
  function Ky(t, e, a) {
    var l = Uu;
    if (l && typeof e == "string" && e) {
      var n = Xe(e);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof a == "string" && (n += '[crossorigin="' + a + '"]'), $p.has(n) || ($p.add(n), t = { rel: t, crossOrigin: a, href: e }, l.querySelector(n) === null && (e = l.createElement("link"), te(e, "link", t), $t(e), l.head.appendChild(e)));
    }
  }
  function lw(t) {
    el.D(t), Ky("dns-prefetch", t, null);
  }
  function nw(t, e) {
    el.C(t, e), Ky("preconnect", t, e);
  }
  function uw(t, e, a) {
    el.L(t, e, a);
    var l = Uu;
    if (l && t && e) {
      var n = 'link[rel="preload"][as="' + Xe(e) + '"]';
      e === "image" && a && a.imageSrcSet ? (n += '[imagesrcset="' + Xe(
        a.imageSrcSet
      ) + '"]', typeof a.imageSizes == "string" && (n += '[imagesizes="' + Xe(
        a.imageSizes
      ) + '"]')) : n += '[href="' + Xe(t) + '"]';
      var u = n;
      switch (e) {
        case "style":
          u = Ou(t);
          break;
        case "script":
          u = Hu(t);
      }
      if (!(Ke.has(u) || (t = vt(
        {
          rel: "preload",
          href: e === "image" && a && a.imageSrcSet ? void 0 : t,
          as: e
        },
        a
      ), Ke.set(u, t), l.querySelector(n) !== null || e === "style" && l.querySelector(Ii(u)) || e === "script" && l.querySelector(Pi(u))))) {
        var i = l.createElement("link");
        te(i, "link", t), e === "style" && (i[vc] = !0, i.onload = i.onerror = function() {
          Tv(i);
        }), $t(i), l.head.appendChild(i);
      }
    }
  }
  function iw(t, e) {
    el.m(t, e);
    var a = Uu;
    if (a && t) {
      var l = e && typeof e.as == "string" ? e.as : "script", n = 'link[rel="modulepreload"][as="' + Xe(l) + '"][href="' + Xe(t) + '"]', u = n;
      switch (l) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = Hu(t);
      }
      if (!Ke.has(u) && (t = vt({ rel: "modulepreload", href: t }, e), Ke.set(u, t), a.querySelector(n) === null)) {
        switch (l) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (a.querySelector(Pi(u)))
              return;
        }
        l = a.createElement("link"), te(l, "link", t), $t(l), a.head.appendChild(l);
      }
    }
  }
  function ow(t, e, a) {
    el.S(t, e, a);
    var l = Uu;
    if (l && t) {
      var n = ou(l).hoistableStyles, u = Ou(t);
      e = e || "default";
      var i = n.get(u);
      if (!i) {
        var o = { loading: 0, preload: null };
        if (i = l.querySelector(
          Ii(u)
        ))
          o.loading = 5;
        else {
          t = vt(
            { rel: "stylesheet", href: t, "data-precedence": e },
            a
          ), (a = Ke.get(u)) && Dd(t, a);
          var c = i = l.createElement("link");
          $t(c), te(c, "link", t), c._p = new Promise(function(s, f) {
            c.onload = s, c.onerror = f;
          }), c.addEventListener("load", function() {
            o.loading |= 1;
          }), c.addEventListener("error", function() {
            o.loading |= 2;
          }), o.loading |= 4, oc(i, e, l);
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
  function cw(t, e) {
    el.X(t, e);
    var a = Uu;
    if (a && t) {
      var l = ou(a).hoistableScripts, n = Hu(t), u = l.get(n);
      u || (u = a.querySelector(Pi(n)), u || (t = vt({ src: t, async: !0 }, e), (e = Ke.get(n)) && Md(t, e), u = a.createElement("script"), $t(u), te(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function sw(t, e) {
    el.M(t, e);
    var a = Uu;
    if (a && t) {
      var l = ou(a).hoistableScripts, n = Hu(t), u = l.get(n);
      u || (u = a.querySelector(Pi(n)), u || (t = vt({ src: t, async: !0, type: "module" }, e), (e = Ke.get(n)) && Md(t, e), u = a.createElement("script"), $t(u), te(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function Kp(t, e, a, l) {
    var n = (n = _l.current) ? qi(n) : null;
    if (!n) throw Error(N(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof a.precedence == "string" && typeof a.href == "string" ? (a = Ou(a.href), e = ou(
          n
        ).hoistableStyles, l = e.get(a), l || (l = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, e.set(a, l)), l) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (a.rel === "stylesheet" && typeof a.href == "string" && typeof a.precedence == "string") {
          t = Ou(a.href);
          var u = ou(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            Ii(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = Ke.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: a.href,
            crossOrigin: a.crossOrigin,
            integrity: a.integrity,
            media: a.media,
            hrefLang: a.hrefLang,
            referrerPolicy: a.referrerPolicy
          }, Ke.set(t, u)), fw(
            n,
            t,
            u,
            i.state
          ))), e && l === null)
            throw Error(N(528, ""));
          return i;
        }
        if (e && l !== null)
          throw Error(N(529, ""));
        return null;
      case "script":
        return e = a.async, a = a.src, typeof a == "string" && e && typeof e != "function" && typeof e != "symbol" ? (a = Hu(a), e = ou(
          n
        ).hoistableScripts, l = e.get(a), l || (l = {
          type: "script",
          instance: null,
          count: 0,
          state: null
        }, e.set(a, l)), l) : { type: "void", instance: null, count: 0, state: null };
      default:
        throw Error(N(444, t));
    }
  }
  function Ou(t) {
    return 'href="' + Xe(t) + '"';
  }
  function Ii(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function Jy(t) {
    return vt({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function fw(t, e, a, l) {
    if (e = t.querySelector(
      'link[rel="preload"][as="style"][' + e + "]"
    )) {
      if (e[vc] !== !0) {
        l.loading = 1;
        return;
      }
    } else
      e = t.createElement("link"), e[vc] = !0, e.onload = e.onerror = Tv.bind(null, e), te(e, "link", a), $t(e), t.head.appendChild(e);
    l.preload = e, e.addEventListener("load", function() {
      return l.loading |= 1;
    }), e.addEventListener("error", function() {
      return l.loading |= 2;
    });
  }
  function Hu(t) {
    return '[src="' + Xe(t) + '"]';
  }
  function Pi(t) {
    return "script[async]" + t;
  }
  function Jp(t, e, a) {
    if (e.count++, e.instance === null)
      switch (e.type) {
        case "style":
          var l = t.querySelector(
            'style[data-href~="' + Xe(a.href) + '"]'
          );
          if (l)
            return e.instance = l, $t(l), l;
          var n = vt({}, a, {
            "data-href": a.href,
            "data-precedence": a.precedence,
            href: null,
            precedence: null
          });
          return l = (t.ownerDocument || t).createElement(
            "style"
          ), $t(l), te(l, "style", n), oc(l, a.precedence, t), e.instance = l;
        case "stylesheet":
          n = Ou(a.href);
          var u = t.querySelector(
            Ii(n)
          );
          if (u)
            return e.state.loading |= 4, e.instance = u, $t(u), u;
          l = Jy(a), (n = Ke.get(n)) && Dd(l, n), u = (t.ownerDocument || t).createElement("link"), $t(u);
          var i = u;
          return i._p = new Promise(function(o, c) {
            i.onload = o, i.onerror = c;
          }), te(u, "link", l), e.state.loading |= 4, oc(u, a.precedence, t), e.instance = u;
        case "script":
          return u = Hu(a.src), (n = t.querySelector(
            Pi(u)
          )) ? (e.instance = n, $t(n), n) : (l = a, (n = Ke.get(u)) && (l = vt({}, a), Md(l, n)), t = t.ownerDocument || t, n = t.createElement("script"), $t(n), te(n, "link", l), t.head.appendChild(n), e.instance = n);
        case "void":
          return null;
        default:
          throw Error(N(443, e.type));
      }
    else
      e.type === "stylesheet" && (e.state.loading & 4) === 0 && (l = e.instance, e.state.loading |= 4, oc(l, a.precedence, t));
    return e.instance;
  }
  function oc(t, e, a) {
    for (var l = a.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = l.length ? l[l.length - 1] : null, u = n, i = 0; i < l.length; i++) {
      var o = l[i];
      if (o.dataset.precedence === e) u = o;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (e = a.nodeType === 9 ? a.head : a, e.insertBefore(t, e.firstChild));
  }
  function Dd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.title == null && (t.title = e.title);
  }
  function Md(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.integrity == null && (t.integrity = e.integrity);
  }
  var cc = null;
  function Wp(t, e, a) {
    if (cc === null) {
      var l = /* @__PURE__ */ new Map(), n = cc = /* @__PURE__ */ new Map();
      n.set(a, l);
    } else
      n = cc, l = n.get(a), l || (l = /* @__PURE__ */ new Map(), n.set(a, l));
    if (l.has(t)) return l;
    for (l.set(t, null), a = a.getElementsByTagName(t), n = 0; n < a.length; n++) {
      var u = a[n];
      if (!(u[Zi] || u[Wt] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(e) || "";
        i = t + i;
        var o = l.get(i);
        o ? o.push(u) : l.set(i, [u]);
      }
    }
    return l;
  }
  function Rr(t, e, a) {
    t = t.ownerDocument || t, t.head.insertBefore(
      a,
      e === "title" ? t.querySelector("head > title") : null
    );
  }
  function rw(t, e, a) {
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
  function Fp(t, e) {
    return t === "img" && e.src != null && e.src !== "" && e.onLoad == null && e.loading !== "lazy";
  }
  function Wy(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function Fy(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function Ip(t, e) {
    typeof e.decode == "function" && (t.imgCount++, e.complete || (t.imgBytes += Fy(e), t.suspenseyImages.push(e)), t = hw.bind(t), e.decode().then(t, t));
  }
  function dw(t, e, a, l) {
    if (a.type === "stylesheet" && (typeof l.media != "string" || matchMedia(l.media).matches !== !1) && (a.state.loading & 4) === 0) {
      if (a.instance === null) {
        var n = Ou(l.href), u = e.querySelector(
          Ii(n)
        );
        if (u) {
          e = u._p, e !== null && typeof e == "object" && typeof e.then == "function" && (t.count++, t = Li.bind(t), e.then(t, t)), a.state.loading |= 4, a.instance = u, $t(u);
          return;
        }
        u = e.ownerDocument || e, l = Jy(l), (n = Ke.get(n)) && Dd(l, n), u = u.createElement("link"), $t(u);
        var i = u;
        i._p = new Promise(function(o, c) {
          i.onload = o, i.onerror = c;
        }), te(u, "link", l), a.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(a, e), (e = a.state.preload) && (a.state.loading & 3) === 0 && (t.count++, a = Li.bind(t), e.addEventListener("load", a), e.addEventListener("error", a));
    }
  }
  var sc = 0;
  function mw(t, e) {
    return t.stylesheets && t.count === 0 && fc(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(a) {
      var l = setTimeout(function() {
        if (t.stylesheets && fc(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + e);
      0 < t.imgBytes && sc === 0 && (sc = 62500 * DN());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && fc(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > sc ? 50 : 800) + e
      );
      return t.unsuspend = a, function() {
        t.unsuspend = null, clearTimeout(l), clearTimeout(n);
      };
    } : null;
  }
  function Iy(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) fc(t, t.stylesheets);
      else if (t.unsuspend) {
        var e = t.unsuspend;
        t.unsuspend = null, e();
      }
    }
  }
  function Li() {
    this.count--, Iy(this);
  }
  function hw() {
    this.imgCount--, Iy(this);
  }
  var Lc = null;
  function fc(t, e) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, Lc = /* @__PURE__ */ new Map(), e.forEach(pw, t), Lc = null, Li.call(t));
  }
  function pw(t, e) {
    if (!(e.state.loading & 4)) {
      var a = Lc.get(t);
      if (a) var l = a.get(null);
      else {
        a = /* @__PURE__ */ new Map(), Lc.set(t, a);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (a.set(i.dataset.precedence, i), l = i);
        }
        l && a.set(null, l);
      }
      n = e.instance, i = n.getAttribute("data-precedence"), u = a.get(i) || l, u === l && a.set(null, n), a.set(i, n), this.count++, l = Li.bind(this), n.addEventListener("load", l), n.addEventListener("error", l), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), e.state.loading |= 4;
    }
  }
  var _u = {
    $$typeof: wa,
    Provider: null,
    Consumer: null,
    _currentValue: dn,
    _currentValue2: dn,
    _threadCount: 0
  };
  function vw(t, e, a, l, n, u, i, o, c) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = Is(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = Is(0), this.hiddenUpdates = Is(null), this.identifierPrefix = l, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = c, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function Py(t, e, a, l, n, u, i, o, c, s, f, p) {
    return t = new vw(
      t,
      e,
      a,
      i,
      c,
      s,
      f,
      p,
      o
    ), e = 1, u === !0 && (e |= 24), u = be(3, null, null, e), t.current = u, u.stateNode = t, e = Ir(), e.refCount++, t.pooledCache = e, e.refCount++, u.memoizedState = {
      element: l,
      isDehydrated: a,
      cache: e
    }, ed(u), t;
  }
  function t0(t) {
    return t ? (t = lu, t) : lu;
  }
  function e0(t, e, a, l, n, u) {
    n = t0(n), l.context === null ? l.context = n : l.pendingContext = n, l = kl(e), l.payload = { element: a }, u = u === void 0 ? null : u, u !== null && (l.callback = u), a = Al(t, l, e), a !== null && (Se(a, t, e), gi(a, t, e));
  }
  function Pp(t, e) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var a = t.retryLane;
      t.retryLane = a !== 0 && a < e ? a : e;
    }
  }
  function Bd(t, e) {
    Pp(t, e), (t = t.alternate) && Pp(t, e);
  }
  function a0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Cn(t, 67108864);
      e !== null && Se(e, t, 67108864), Bd(t, 67108864);
    }
  }
  function tv(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Be();
      e = jr(e);
      var a = Cn(t, e);
      a !== null && Se(a, t, e), Bd(t, e);
    }
  }
  var Cu = !0;
  function gw(t, e, a, l) {
    var n = G.T;
    G.T = null;
    var u = it.p;
    try {
      it.p = 2, Rd(t, e, a, l);
    } finally {
      it.p = u, G.T = n;
    }
  }
  function yw(t, e, a, l) {
    var n = G.T;
    G.T = null;
    var u = it.p;
    try {
      it.p = 8, Rd(t, e, a, l);
    } finally {
      it.p = u, G.T = n;
    }
  }
  function Rd(t, e, a, l) {
    if (Cu) {
      var n = Ur(l);
      if (n === null)
        wf(
          t,
          e,
          l,
          jc,
          a
        ), ev(t, l);
      else if (Sw(
        n,
        t,
        e,
        a,
        l
      ))
        l.stopPropagation();
      else if (ev(t, l), e & 4 && -1 < bw.indexOf(t)) {
        for (; n !== null; ) {
          var u = Du(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = on(u.pendingLanes);
                  if (i !== 0) {
                    var o = u;
                    for (o.pendingLanes |= 2, o.entangledLanes |= 2; i; ) {
                      var c = 1 << 31 - Me(i);
                      o.entanglements[1] |= c, i &= ~c;
                    }
                    Aa(u), (ut & 6) === 0 && (Rc = Ae() + 500, Fi(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                o = Cn(u, 2), o !== null && Se(o, u, 2), as(), Bd(u, 2);
            }
          if (u = Ur(l), u === null && wf(
            t,
            e,
            l,
            jc,
            a
          ), u === n) break;
          n = u;
        }
        n !== null && l.stopPropagation();
      } else
        wf(
          t,
          e,
          l,
          null,
          a
        );
    }
  }
  function Ur(t) {
    return t = Qr(t), Ud(t);
  }
  var jc = null;
  function Ud(t) {
    if (jc = null, t = fn(t), t !== null) {
      var e = Gi(t);
      if (e === null) t = null;
      else {
        var a = e.tag;
        if (a === 13) {
          if (t = ov(e), t !== null) return t;
          t = null;
        } else if (a === 31) {
          if (t = cv(e), t !== null) return t;
          t = null;
        } else if (a === 3) {
          if (e.stateNode.current.memoizedState.isDehydrated)
            return e.tag === 3 ? e.stateNode.containerInfo : null;
          t = null;
        } else e !== t && (t = null);
      }
    }
    return jc = t, null;
  }
  function l0(t) {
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
        switch (Bb()) {
          case hv:
            return 2;
          case pv:
            return 8;
          case pc:
          case Rb:
            return 32;
          case vv:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var Hr = !1, Rl = null, Ul = null, Hl = null, ji = /* @__PURE__ */ new Map(), Yi = /* @__PURE__ */ new Map(), Sl = [], bw = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function ev(t, e) {
    switch (t) {
      case "focusin":
      case "focusout":
        Rl = null;
        break;
      case "dragenter":
      case "dragleave":
        Ul = null;
        break;
      case "mouseover":
      case "mouseout":
        Hl = null;
        break;
      case "pointerover":
      case "pointerout":
        ji.delete(e.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        Yi.delete(e.pointerId);
    }
  }
  function ii(t, e, a, l, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: e,
      domEventName: a,
      eventSystemFlags: l,
      nativeEvent: u,
      targetContainers: [n]
    }, e !== null && (e = Du(e), e !== null && a0(e)), t) : (t.eventSystemFlags |= l, e = t.targetContainers, n !== null && e.indexOf(n) === -1 && e.push(n), t);
  }
  function Sw(t, e, a, l, n) {
    switch (e) {
      case "focusin":
        return Rl = ii(
          Rl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "dragenter":
        return Ul = ii(
          Ul,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "mouseover":
        return Hl = ii(
          Hl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return ji.set(
          u,
          ii(
            ji.get(u) || null,
            t,
            e,
            a,
            l,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, Yi.set(
          u,
          ii(
            Yi.get(u) || null,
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
  function n0(t) {
    var e = fn(t.target);
    if (e !== null) {
      var a = Gi(e);
      if (a !== null) {
        if (e = a.tag, e === 13) {
          if (e = ov(a), e !== null) {
            t.blockedOn = e, _h(t.priority, function() {
              tv(a);
            });
            return;
          }
        } else if (e === 31) {
          if (e = cv(a), e !== null) {
            t.blockedOn = e, _h(t.priority, function() {
              tv(a);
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
  function rc(t) {
    if (t.blockedOn !== null) return !1;
    for (var e = t.targetContainers; 0 < e.length; ) {
      var a = Ur(t.nativeEvent);
      if (a === null) {
        a = t.nativeEvent;
        var l = new a.constructor(
          a.type,
          a
        );
        Lf = l, a.target.dispatchEvent(l), Lf = null;
      } else
        return e = Du(a), e !== null && a0(e), t.blockedOn = a, !1;
      e.shift();
    }
    return !0;
  }
  function av(t, e, a) {
    rc(t) && a.delete(e);
  }
  function Nw() {
    Hr = !1, Rl !== null && rc(Rl) && (Rl = null), Ul !== null && rc(Ul) && (Ul = null), Hl !== null && rc(Hl) && (Hl = null), ji.forEach(av), Yi.forEach(av);
  }
  function Vo(t, e) {
    t.blockedOn === e && (t.blockedOn = null, Hr || (Hr = !0, Yt.unstable_scheduleCallback(
      Yt.unstable_NormalPriority,
      Nw
    )));
  }
  var Zo = null;
  function lv(t) {
    Zo !== t && (Zo = t, Yt.unstable_scheduleCallback(
      Yt.unstable_NormalPriority,
      function() {
        Zo === t && (Zo = null);
        for (var e = 0; e < t.length; e += 3) {
          var a = t[e], l = t[e + 1], n = t[e + 2];
          if (typeof l != "function") {
            if (Ud(l || a) === null)
              continue;
            break;
          }
          var u = Du(a);
          u !== null && (t.splice(e, 3), e -= 3, er(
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
  function ku(t) {
    function e(c) {
      return Vo(c, t);
    }
    Rl !== null && Vo(Rl, t), Ul !== null && Vo(Ul, t), Hl !== null && Vo(Hl, t), ji.forEach(e), Yi.forEach(e);
    for (var a = 0; a < Sl.length; a++) {
      var l = Sl[a];
      l.blockedOn === t && (l.blockedOn = null);
    }
    for (; 0 < Sl.length && (a = Sl[0], a.blockedOn === null); )
      n0(a), a.blockedOn === null && Sl.shift();
    if (a = (t.ownerDocument || t).$$reactFormReplay, a != null)
      for (l = 0; l < a.length; l += 3) {
        var n = a[l], u = a[l + 1], i = n[we] || null;
        if (typeof u == "function")
          i || lv(a);
        else if (i) {
          var o = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[we] || null)
              o = i.formAction;
            else if (Ud(n) !== null) continue;
          } else o = i.action;
          typeof o == "function" ? a[l + 1] = o : (a.splice(l, 3), l -= 3), lv(a);
        }
      }
  }
  function u0() {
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
  function Hd(t) {
    this._internalRoot = t;
  }
  us.prototype.render = Hd.prototype.render = function(t) {
    var e = this._internalRoot;
    if (e === null) throw Error(N(409));
    var a = e.current, l = Be();
    e0(a, l, t, e, null, null);
  };
  us.prototype.unmount = Hd.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var e = t.containerInfo;
      e0(t.current, 2, null, t, null, null), as(), e[Au] = null;
    }
  };
  function us(t) {
    this._internalRoot = t;
  }
  us.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var e = wv();
      t = { blockedOn: null, target: t, priority: e };
      for (var a = 0; a < Sl.length && e !== 0 && e < Sl[a].priority; a++) ;
      Sl.splice(a, 0, t), a === 0 && n0(t);
    }
  };
  var nv = uv.version;
  if (nv !== "19.3.1")
    throw Error(
      N(
        527,
        nv,
        "19.3.1"
      )
    );
  it.findDOMNode = function(t) {
    var e = t._reactInternals;
    if (e === void 0)
      throw typeof t.render == "function" ? Error(N(188)) : (t = Object.keys(t).join(","), Error(N(268, t)));
    return t = wb(e), t = t !== null ? sv(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var ww = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: G,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (oi = __REACT_DEVTOOLS_GLOBAL_HOOK__, !oi.isDisabled && oi.supportsFiber))
    try {
      Qi = oi.inject(
        ww
      ), De = oi;
    } catch {
    }
  var oi;
  is.createRoot = function(t, e) {
    if (!iv(t)) throw Error(N(299));
    var a = !1, l = "", n = Lg, u = jg, i = Yg;
    return e != null && (e.unstable_strictMode === !0 && (a = !0), e.identifierPrefix !== void 0 && (l = e.identifierPrefix), e.onUncaughtError !== void 0 && (n = e.onUncaughtError), e.onCaughtError !== void 0 && (u = e.onCaughtError), e.onRecoverableError !== void 0 && (i = e.onRecoverableError)), e = Py(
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
      u0
    ), t[Au] = e.current, _d(t), new Hd(e);
  };
  is.hydrateRoot = function(t, e, a) {
    if (!iv(t)) throw Error(N(299));
    var l = !1, n = "", u = Lg, i = jg, o = Yg, c = null;
    return a != null && (a.unstable_strictMode === !0 && (l = !0), a.identifierPrefix !== void 0 && (n = a.identifierPrefix), a.onUncaughtError !== void 0 && (u = a.onUncaughtError), a.onCaughtError !== void 0 && (i = a.onCaughtError), a.onRecoverableError !== void 0 && (o = a.onRecoverableError), a.formState !== void 0 && (c = a.formState)), e = Py(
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
      u0
    ), e.context = t0(null), a = e.current, l = Be(), l = jr(l), n = kl(l), n.callback = null, Al(a, n, l), a = l, e.current.lanes = a, Vi(e, a), Aa(e), t[Au] = e.current, _d(t), new us(e);
  };
  is.version = "19.3.1";
});

// node_modules/react-dom/client.js
var s0 = pa((k2, c0) => {
  "use strict";
  function o0() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(o0);
      } catch (t) {
        console.error(t);
      }
  }
  o0(), c0.exports = i0();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var r0 = pa((os) => {
  "use strict";
  var Tw = /* @__PURE__ */ Symbol.for("react.transitional.element"), Ew = /* @__PURE__ */ Symbol.for("react.fragment");
  function f0(t, e, a) {
    var l = null;
    if (a !== void 0 && (l = "" + a), e.key !== void 0 && (l = "" + e.key), "key" in e) {
      a = {};
      for (var n in e)
        n !== "key" && (a[n] = e[n]);
    } else a = e;
    return e = a.ref, {
      $$typeof: Tw,
      type: t,
      key: l,
      ref: e !== void 0 ? e : null,
      props: a
    };
  }
  os.Fragment = Ew;
  os.jsx = f0;
  os.jsxs = f0;
});

// node_modules/react/jsx-runtime.js
var H = pa((M2, d0) => {
  "use strict";
  d0.exports = r0();
});

// screens/index.jsx
var Y1 = k(wo(), 1), G1 = k(s0(), 1);

// screens/decided.jsx
import * as sm from "../../api.js";
import { draft as Bw, drafts as Rw } from "../../kit.js";
import * as ol from "../now-rules.js";

// design/react/kit/build.jsx
var rs = k(Xt(), 1);

// design/react/kit/pane.jsx
var Gd = k(Xt(), 1);

// design/react/kit/names.js
var st = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var Da = k(H(), 1);
function Xl({ small: t, children: e }) {
  return /* @__PURE__ */ (0, Da.jsx)("svg", { className: st("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: e });
}
var m0 = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function Ma({ state: t, label: e }) {
  return /* @__PURE__ */ (0, Da.jsx)("svg", { className: st("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...e ? { role: "img", "aria-label": e } : { "aria-hidden": !0 }, children: m0[t] ? /* @__PURE__ */ (0, Da.jsx)("path", { d: m0[t] }) : /* @__PURE__ */ (0, Da.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var al = ({ label: t }) => /* @__PURE__ */ (0, Da.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function Te() {
  return /* @__PURE__ */ (0, Da.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, Da.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var Je = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, Da.jsx)("span", { className: "dot", role: "img", "aria-label": t }), ll = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, Da.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var h0 = k(Xt(), 1), cs = (0, h0.createContext)(null);

// design/react/kit/sizes.jsx
var ie = k(Xt(), 1), xd = k(wo(), 1);
var ca = k(H(), 1), ss = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, zw = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, Ow = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, _w = 1100, nl = (0, ie.createContext)(null), qd = /* @__PURE__ */ new Map(), Cw = (t) => {
  try {
    return qd.get(t) || localStorage.getItem(`design-size:${t}`);
  } catch {
    return qd.get(t);
  }
}, p0 = (t, e) => {
  qd.set(t, e);
  try {
    localStorage.setItem(`design-size:${t}`, e);
  } catch {
  }
};
function Ld(t, e, a) {
  let [l, n] = (0, ie.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [u, i] = (0, ie.useState)(null), [, o] = (0, ie.useState)(0), c = (0, ie.useRef)(0), s = (0, ie.useRef)(null), f = () => {
    let D = e.current, tt = D?.closest(".app");
    if (!tt) return;
    let ce = D.querySelector(".zone"), se = ce?.querySelector(":scope > .below");
    se?.offsetHeight && (c.current = se.offsetHeight);
    let qe = { width: tt.clientWidth, zone: ce?.clientHeight || 0, below: c.current };
    n((ha) => ha.width === qe.width && ha.zone === qe.zone && ha.below === qe.below ? ha : qe);
  };
  (0, ie.useLayoutEffect)(f), (0, ie.useLayoutEffect)(() => {
    let D = e.current?.closest(".app");
    if (!D) return;
    let tt = 0, ce = new ResizeObserver(() => {
      cancelAnimationFrame(tt), tt = requestAnimationFrame(() => p(f));
    });
    return ce.observe(D), () => {
      cancelAnimationFrame(tt), ce.disconnect();
    };
  }, []), (0, ie.useLayoutEffect)(() => () => {
    s.current && (s.current(), i(null));
  }, [t]);
  function p(D) {
    let tt = e.current?.closest(".app");
    tt && globalThis.redraw ? globalThis.redraw.around(tt, () => (0, xd.flushSync)(D)) : (0, xd.flushSync)(D);
  }
  let d = l.width < 900, h = !!t && !d, b = t === "build", T = b ? ["contracted", "standard", "expanded"] : l.width >= _w ? ["narrow", "half", "full"] : ["narrow", "full"], R = (D) => T.includes(D) ? D : T[0], m = zw[t] || a, r = h ? u?.size || R(Cw(t) || m) : null, v = (D) => {
    if (b) return D === "contracted" ? 45 : D === "standard" ? Math.max(264, Math.round(l.zone / 2)) : l.zone - l.below;
    let tt = l.width - (e.current.querySelector(".side")?.offsetWidth || 0);
    return D === "narrow" ? l.width < 1200 ? 300 : 372 : D === "half" ? Math.round(tt / 2) : tt;
  }, y = (D) => e.current.matches(D) ? e.current : e.current.querySelector(D), O = () => y(b ? ".buildpart" : ".sized"), U = (D) => b ? { height: `${D.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(D).gridTemplateColumns }, B = (D) => {
    let tt = O(), ce = matchMedia("(prefers-reduced-motion: reduce)").matches, se = tt && !ce && U(tt);
    if (p(D), !se) return;
    let qe = getComputedStyle(tt);
    tt.animate([se, U(tt)], { duration: parseFloat(qe.getPropertyValue("--t-regular")) || 0, easing: qe.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, A = (D) => {
    !T.includes(D) || D === r || B(() => {
      p0(t, D), o((tt) => tt + 1);
    });
  };
  return {
    active: h,
    phone: d,
    build: b,
    size: r,
    ladder: T,
    drag: u,
    extent: v,
    set: A,
    start: (D) => {
      if (D.button || s.current) return;
      D.preventDefault(), D.currentTarget.focus({ preventScroll: !0 });
      let tt = y(b ? ".zone" : ".sized").getBoundingClientRect(), ce = { x: D.clientX, y: D.clientY }, se = null, qe = (ln) => {
        if (!se && Math.abs(ln.clientX - ce.x) + Math.abs(ln.clientY - ce.y) < 3) return;
        let X1 = b ? ln.clientY - tt.top : tt.right - ln.clientX, Bs = Math.round(Math.min(Math.max(X1, v(T[0])), v(T.at(-1)))), V1 = T.reduce((Gm, Qm) => Math.abs(v(Qm) - Bs) < Math.abs(v(Gm) - Bs) ? Qm : Gm);
        se = { px: Bs, size: V1 }, p(() => i(se));
      }, ha = () => {
        removeEventListener("pointermove", qe), removeEventListener("pointerup", Ln), removeEventListener("pointercancel", Ms), removeEventListener("keydown", Ym, !0), s.current = null;
      }, Ln = () => {
        ha(), se && B(() => {
          p0(t, se.size), i(null);
        });
      }, Ms = () => {
        ha(), se && B(() => i(null));
      }, Ym = (ln) => {
        ln.key === "Escape" && (ln.preventDefault(), Ms());
      };
      addEventListener("pointermove", qe), addEventListener("pointerup", Ln), addEventListener("pointercancel", Ms), addEventListener("keydown", Ym, !0), s.current = ha;
    },
    usual: () => A(R(m)),
    step: (D) => A(T[T.indexOf(r) + D]),
    /* Where a build is low, a question takes one line in Standard. */
    short: b && r === "standard" && l.zone > 0 && l.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => A(T.at(-2)),
    talk: () => {
      r === T.at(-1) && (b || r === "full") && A(T.at(-2)), e.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function jd() {
  let { size: t, ladder: e, build: a, step: l } = (0, ie.useContext)(nl), n = e.indexOf(t), u = (c, s) => {
    let f = e[n + c], p = f ? `${c > 0 ? "Expand" : "Contract"} to ${ss[f]}` : `Already the ${c > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, ca.jsx)("button", { type: "button", className: "icon-btn", "data-f": c > 0 ? "bigger" : "smaller", "aria-disabled": !f, "aria-label": p, title: f ? p : void 0, onClick: () => l(c), children: /* @__PURE__ */ (0, ca.jsx)(Xl, { children: /* @__PURE__ */ (0, ca.jsx)("path", { d: Ow[s] }) }) });
  }, i = u(-1, a ? "up" : "right"), o = u(1, a ? "down" : "left");
  return /* @__PURE__ */ (0, ca.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    a ? i : o,
    /* @__PURE__ */ (0, ca.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: ss[t] }),
    a ? o : i
  ] });
}
function Yd() {
  let { size: t, build: e, start: a, step: l, set: n, ladder: u, usual: i } = (0, ie.useContext)(nl), o = (c) => {
    let s = e ? "ArrowDown" : "ArrowLeft", f = e ? "ArrowUp" : "ArrowRight";
    if (c.key === s) l(1);
    else if (c.key === f) l(-1);
    else if (c.key === "Home") n(u[0]);
    else if (c.key === "End") n(u.at(-1));
    else return;
    c.preventDefault();
  };
  return /* @__PURE__ */ (0, ca.jsx)(
    "div",
    {
      className: `grab ${e ? "y" : "x"}`,
      "data-f": "grab",
      role: "separator",
      tabIndex: 0,
      "aria-orientation": e ? "horizontal" : "vertical",
      "aria-label": `Size: ${ss[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: a,
      onKeyDown: o,
      onDoubleClick: i
    }
  );
}
function fs({ sizes: t }) {
  let { drag: e, ladder: a, extent: l, build: n, size: u } = t;
  return e ? /* @__PURE__ */ (0, ca.jsx)("div", { className: "stops", "aria-hidden": "true", children: a.map((i) => {
    let o = l(i), c = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${o}` : "Expanded \xB7 all but the box" : `${ss[i]} \xB7 ${o}`;
    return /* @__PURE__ */ (0, ca.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: o } : { left: `calc(100% - ${o}px)` }, children: /* @__PURE__ */ (0, ca.jsx)("span", { children: c }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var ae = k(H(), 1);
function Ee({ label: t, title: e, aside: a, actions: l, onClose: n, foot: u, children: i, prose: o }) {
  let c = (0, Gd.useContext)(cs), s = (0, Gd.useContext)(nl);
  return /* @__PURE__ */ (0, ae.jsxs)("aside", { className: "pane", "aria-label": t || e, children: [
    /* @__PURE__ */ (0, ae.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, ae.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, ae.jsx)("h2", { className: "title", children: e }),
      a && s?.size !== "narrow" && /* @__PURE__ */ (0, ae.jsx)("span", { className: "aside", children: a }),
      s && /* @__PURE__ */ (0, ae.jsx)("span", { className: "spacer" }),
      l,
      n && (s ? /* @__PURE__ */ (0, ae.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, ae.jsx)(Xl, { children: /* @__PURE__ */ (0, ae.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, ae.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      s && /* @__PURE__ */ (0, ae.jsx)(jd, {})
    ] }),
    c && /* @__PURE__ */ (0, ae.jsx)("div", { className: "narrow-only", children: c }),
    /* @__PURE__ */ (0, ae.jsx)("div", { className: o ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, ae.jsx)("div", { className: "foot", children: u }),
    s && /* @__PURE__ */ (0, ae.jsx)(Yd, {})
  ] });
}

// design/react/kit/build.jsx
var Qd = k(H(), 1);

// design/react/kit/composer.jsx
var v0 = k(Xt(), 1);
var Ba = k(H(), 1);
function Xd({ label: t = "Message", placeholder: e, value: a, onChange: l, onSend: n, disabled: u, to: i, tools: o, about: c, onDropAbout: s, className: f }) {
  let p = (0, v0.useRef)(null), d = (b) => {
    b.preventDefault();
    let T = a.trim();
    T && !u && n(T);
  }, h = (b) => {
    b.key !== "Enter" || b.shiftKey || b.nativeEvent.isComposing || b.currentTarget.closest(".app")?.clientWidth < 900 || (b.preventDefault(), b.repeat || p.current.requestSubmit());
  };
  return /* @__PURE__ */ (0, Ba.jsxs)("form", { ref: p, className: st("composer", f), onSubmit: d, children: [
    c && /* @__PURE__ */ (0, Ba.jsxs)("div", { className: "about-line", children: [
      /* @__PURE__ */ (0, Ba.jsx)("span", { children: c }),
      s && /* @__PURE__ */ (0, Ba.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: s, children: "\xD7" })
    ] }),
    /* @__PURE__ */ (0, Ba.jsx)("textarea", { rows: 1, "aria-label": t, placeholder: e, value: a, onChange: (b) => l(b.target.value), onKeyDown: h }),
    /* @__PURE__ */ (0, Ba.jsxs)("div", { className: "to", children: [
      /* @__PURE__ */ (0, Ba.jsxs)("span", { children: [
        o,
        i
      ] }),
      /* @__PURE__ */ (0, Ba.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, children: "\u2191" })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var Zd = k(Xt(), 1);

// design/react/kit/button.jsx
var Vd = k(H(), 1);
function _({ variant: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, Vd.jsx)("button", { type: e, className: st("btn", t, a), ...l });
}
function gt({ muted: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, Vd.jsx)("button", { type: e, className: st("link", t && "muted", a), ...l });
}

// design/react/kit/cover.jsx
var g0 = k(H(), 1);

// design/react/kit/field.jsx
var kw = k(Xt(), 1);
var An = k(H(), 1);
function to({ rows: t, onChange: e, className: a, ...l }) {
  return /* @__PURE__ */ (0, An.jsx)(
    t ? "textarea" : "input",
    {
      className: st("field", a),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...l,
      onChange: e && ((u) => e(u.target.value, u))
    }
  );
}
function We({ radio: t, answer: e, hint: a, onChange: l, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, An.jsxs)("label", { className: st("tick", e && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, An.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: l && ((o) => l(o.target.checked, o)) }),
    (u || a) && /* @__PURE__ */ (0, An.jsxs)("span", { children: [
      u,
      a && /* @__PURE__ */ (0, An.jsx)("small", { children: a })
    ] })
  ] });
}

// design/react/kit/list.jsx
var at = k(H(), 1);
function sa({ title: t, words: e, acts: a, children: l }) {
  return /* @__PURE__ */ (0, at.jsxs)("section", { className: "group", children: [
    a || e ? /* @__PURE__ */ (0, at.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, at.jsxs)("h2", { children: [
        t,
        e && /* @__PURE__ */ (0, at.jsx)("span", { children: e })
      ] }),
      a && /* @__PURE__ */ (0, at.jsx)("div", { className: "acts", children: a })
    ] }) : t && /* @__PURE__ */ (0, at.jsx)("h2", { children: t }),
    /* @__PURE__ */ (0, at.jsx)("ul", { children: l })
  ] });
}
function Fe({ id: t, name: e, why: a, mark: l, num: n, tone: u, picked: i, onPick: o, pickLabel: c, grip: s, current: f, onOpen: p, end: d, inside: h, className: b, ...T }) {
  return /* @__PURE__ */ (0, at.jsxs)(at.Fragment, { children: [
    /* @__PURE__ */ (0, at.jsxs)("li", { className: st("line-item", b), "data-row": t, children: [
      o && /* @__PURE__ */ (0, at.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, at.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": c || `Pick ${e}`, onChange: (R) => o(R.target.checked) }) }),
      s && /* @__PURE__ */ (0, at.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, at.jsxs)("button", { type: "button", className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": f ? "true" : void 0, onClick: p, ...T, children: [
        /* @__PURE__ */ (0, at.jsx)("span", { className: "mark", children: l }),
        /* @__PURE__ */ (0, at.jsx)("span", { className: "name", children: e }),
        /* @__PURE__ */ (0, at.jsx)("span", { className: st("why", u), children: a }),
        n && /* @__PURE__ */ (0, at.jsx)("span", { className: "num", children: n })
      ] }),
      d
    ] }),
    h && /* @__PURE__ */ (0, at.jsx)("li", { className: "inside", children: h })
  ] });
}
function eo({ done: t, total: e, label: a, open: l, onOpen: n, ...u }) {
  if (!e && !n) return /* @__PURE__ */ (0, at.jsx)("span", { className: "count-end gap", "aria-hidden": "true" });
  let i = /* @__PURE__ */ (0, at.jsxs)(at.Fragment, { children: [
    e > 0 && /* @__PURE__ */ (0, at.jsx)("span", { className: "meter short", "aria-hidden": "true", children: /* @__PURE__ */ (0, at.jsx)("i", { style: { width: `${t / e * 100}%` } }) }),
    /* @__PURE__ */ (0, at.jsx)("span", { className: "n", children: e > 0 && `${t}/${e}` }),
    n && /* @__PURE__ */ (0, at.jsx)(Te, {})
  ] });
  return n ? /* @__PURE__ */ (0, at.jsx)("button", { type: "button", className: "count-end", "aria-expanded": !!l, "aria-label": e > 0 ? `${a}, ${t} of ${e}` : a, onClick: n, ...u, children: i }) : /* @__PURE__ */ (0, at.jsx)("span", { className: "count-end", children: i });
}
var $d = ({ children: t }) => /* @__PURE__ */ (0, at.jsxs)("span", { className: "drafted", children: [
  /* @__PURE__ */ (0, at.jsx)("span", { children: t }),
  /* @__PURE__ */ (0, at.jsx)("span", { className: "muted", children: " \xB7 draft" })
] });

// design/react/kit/layout.jsx
var xu = k(Xt(), 1);

// design/react/kit/kept.js
var y0 = k(Xt(), 1), ds = "foot", Kd = /* @__PURE__ */ new Map();
function Jd(t, e) {
  return (0, y0.useCallback)((a) => {
    if (!a) return;
    let l = !1, n = () => a.scrollHeight - a.clientHeight, u = () => {
      if (l || !a.clientHeight) return;
      let f = Kd.has(t) ? Kd.get(t) : e ? ds : 0;
      (f === ds ? n() <= 0 : n() < f) || (a.scrollTop = f === ds ? a.scrollHeight : f, c());
    }, i = new ResizeObserver(() => u()), o = new MutationObserver(() => u()), c = () => {
      l = !0, i.disconnect(), o.disconnect();
    }, s = () => {
      a.scrollTop && c(), l && a.clientHeight && Kd.set(t, e && n() - a.scrollTop < 1 ? ds : a.scrollTop);
    };
    return i.observe(a), o.observe(a, { childList: !0, subtree: !0 }), u(), a.addEventListener("scroll", s, { passive: !0 }), () => {
      c(), a.removeEventListener("scroll", s);
    };
  }, [t, e]);
}

// design/react/kit/layout.jsx
var J = k(H(), 1), Wd = (t) => t.closest(".app")?.clientWidth < 900;
function Aw() {
  let t = (0, xu.useRef)(null);
  return (0, xu.useLayoutEffect)(() => {
    let e = t.current.parentElement, a = e.querySelector(":scope > .pane"), l = document.activeElement, n = Wd(e) ? "pushes-in" : "slides-in";
    a.classList.add(n);
    let u = () => a.classList.remove(n);
    return a.addEventListener("animationend", u), Wd(e) && a.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      a.removeEventListener("animationend", u);
      let i = e.querySelector(":scope > .pane"), o = i?.contains(document.activeElement), c = e.querySelector(':scope > .screen > .scroll [aria-current="true"]') || l;
      if (i && e.isConnected && Wd(e) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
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
var Fd = (t, e) => typeof t == "function" ? t(e) : t, b0 = (t) => ({ size: t.size, short: t.short, talk: t.talk }), S0 = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function fa({ name: t, side: e, head: a, banner: l, children: n, foot: u, opened: i, bar: o, cover: c, scrollClass: s, kind: f, usual: p }) {
  let d = Jd(t), h = (0, xu.useRef)(null), b = Ld(f, h, p), T = Fd(i, b0(b)), R = !!T && b.active;
  return /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
    /* @__PURE__ */ (0, J.jsxs)("div", { ref: h, className: st("frame", T && "opened", R && `sized size-${b.size}`, b.drag && "dragging"), style: S0(b.drag), inert: !!c, children: [
      e,
      /* @__PURE__ */ (0, J.jsxs)("section", { className: st("screen", o && "with-bar"), children: [
        /* @__PURE__ */ (0, J.jsx)("header", { className: "head", children: a }),
        l,
        /* @__PURE__ */ (0, J.jsx)("div", { ref: d, className: st("scroll", s), children: n }, t),
        u
      ] }),
      T && /* @__PURE__ */ (0, J.jsx)(Aw, {}),
      /* @__PURE__ */ (0, J.jsx)(cs.Provider, { value: l || null, children: /* @__PURE__ */ (0, J.jsx)(nl.Provider, { value: R ? b : null, children: T }) }),
      R && /* @__PURE__ */ (0, J.jsx)(fs, { sizes: b }),
      o
    ] }),
    c
  ] });
}
var Dw = { narrow: "narrow-pane", wide: "wide" };
function Id({ name: t, side: e, title: a, from: l, tabs: n, actions: u, onBack: i, banner: o, top: c, children: s, below: f, pane: p, size: d = "narrow", onPane: h, onTurn: b, paneNames: T, answering: R, cover: m, kind: r, usual: v }) {
  let y = Jd(`talk:${t}`, !0), O = (0, xu.useRef)(null), U = Ld(r, O, v), B = b0(U), A = Fd(p, B), ft = !!A && U.active, D = ft && U.build, tt = /* @__PURE__ */ (0, J.jsx)("div", { ref: y, className: "talk", children: /* @__PURE__ */ (0, J.jsx)("div", { className: "column", children: s }) }, t), ce = /* @__PURE__ */ (0, J.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, J.jsx)(nl.Provider, { value: ft ? U : null, children: Fd(f, B) }) }), se = /* @__PURE__ */ (0, J.jsx)(nl.Provider, { value: ft ? U : null, children: A }), qe = D ? `build size-${U.size}` : st(A && "with-pane", A && (ft ? `sized size-${U.size}` : Dw[U.build ? "wide" : d]), A && h && "on-pane", A && R && "answering");
  return /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
    /* @__PURE__ */ (0, J.jsxs)("div", { ref: O, className: "frame", inert: !!m, children: [
      e,
      /* @__PURE__ */ (0, J.jsxs)("section", { className: st("chat", qe, U.drag && "dragging"), style: S0(U.drag), children: [
        /* @__PURE__ */ (0, J.jsxs)("header", { className: "head tight stacks", children: [
          /* @__PURE__ */ (0, J.jsxs)("div", { className: "head-row", children: [
            i && /* @__PURE__ */ (0, J.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: i, children: "\u2039" }),
            /* @__PURE__ */ (0, J.jsx)("h1", { children: a })
          ] }),
          (l || n || u) && /* @__PURE__ */ (0, J.jsxs)("div", { className: "head-row", children: [
            l && /* @__PURE__ */ (0, J.jsx)("span", { className: "aside", children: l }),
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
          A && T && /* @__PURE__ */ (0, J.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: T.map((ha, Ln) => /* @__PURE__ */ (0, J.jsx)("button", { type: "button", "aria-pressed": !!h == !!Ln, onClick: () => b(!!Ln), children: ha }, Ln)) })
        ] }),
        D ? /* @__PURE__ */ (0, J.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, J.jsx)(fs, { sizes: U }),
          se,
          tt,
          ce
        ] }) : /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
          tt,
          ce,
          se,
          ft && /* @__PURE__ */ (0, J.jsx)(fs, { sizes: U })
        ] })
      ] })
    ] }),
    m
  ] });
}

// design/react/kit/menu.jsx
var Dn = k(Xt(), 1);
var zt = k(H(), 1), Mw = /* @__PURE__ */ (0, zt.jsx)(Xl, { children: /* @__PURE__ */ (0, zt.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), Pd = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function tm({ item: t }) {
  let { label: e, run: a, href: l, icon: n, tail: u, danger: i, disabled: o, menu: c, className: s, ...f } = t, p = /* @__PURE__ */ (0, zt.jsxs)(zt.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, zt.jsx)("span", { className: "name", children: e }),
    u && /* @__PURE__ */ (0, zt.jsx)("span", { className: "tail", children: u })
  ] }), d = { className: st("nav", i && "danger", s), onClick: a, ...f };
  return l ? /* @__PURE__ */ (0, zt.jsx)("a", { href: l, ...d, children: p }) : /* @__PURE__ */ (0, zt.jsx)("button", { type: "button", disabled: o, ...d, ...c ? { "data-menu": "" } : {}, children: p });
}
var N0 = (t, e) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((a) => N0(a, t.label)) : [{ ...t, label: e ? t.wide || `${e} ${t.label.toLowerCase()}` : t.label }], em = (t) => t.key ?? t.label;
function w0({ items: t }) {
  return /* @__PURE__ */ (0, zt.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((e, a) => {
    if (e === "-") return [/* @__PURE__ */ (0, zt.jsx)("li", { role: "separator" }, `-${a}`)];
    let { items: l, wide: n, key: u, ...i } = e;
    return l ? [
      ...N0(e).map((o, c) => {
        if (o === "-") return /* @__PURE__ */ (0, zt.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${em(e)}-${c}`);
        let { items: s, wide: f, key: p, ...d } = o;
        return /* @__PURE__ */ (0, zt.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, zt.jsx)(tm, { item: d }) }, `wide:${d.label}`);
      }),
      /* @__PURE__ */ (0, zt.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, zt.jsx)(tm, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, zt.jsx)(w0, { items: l })
      ] }, em(e))
    ] : [/* @__PURE__ */ (0, zt.jsx)("li", { children: /* @__PURE__ */ (0, zt.jsx)(tm, { item: i }) }, em(e))];
  }) });
}
function Mn({ label: t, items: e, className: a = "icon-btn", children: l = Mw, ...n }) {
  let u = (0, Dn.useRef)(null), i = (0, Dn.useRef)(null), o = e.filter(Boolean), c = (s) => s?.getAttribute("aria-expanded") === "true";
  return (0, Dn.useLayoutEffect)(() => {
    let s = i.current, f = u.current;
    i.current = f, c(f) ? Pd(f) : !f && c(s) && Pd(document);
  }), (0, Dn.useEffect)(() => () => {
    let s = i.current;
    c(s) && queueMicrotask(() => Pd(document));
  }, []), o.length ? /* @__PURE__ */ (0, zt.jsxs)(zt.Fragment, { children: [
    /* @__PURE__ */ (0, zt.jsx)("button", { ref: u, type: "button", className: a, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: l }),
    /* @__PURE__ */ (0, zt.jsx)(w0, { items: o })
  ] }) : null;
}

// design/react/kit/panel.jsx
var Ie = k(H(), 1);
function Pe({ label: t, onSubmit: e, children: a }) {
  return /* @__PURE__ */ (0, Ie.jsx)(e ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: e && ((n) => {
    n.preventDefault(), e(n);
  }), children: a });
}
function ao({ action: t, children: e }) {
  return /* @__PURE__ */ (0, Ie.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, Ie.jsx)("p", { children: e }),
    t
  ] });
}
function am({ title: t, className: e, children: a }) {
  return /* @__PURE__ */ (0, Ie.jsxs)("div", { className: st("empty", e), children: [
    /* @__PURE__ */ (0, Ie.jsx)("h2", { children: t }),
    a
  ] });
}
function lm({ count: t, said: e = `${t} picked`, onClear: a, children: l }) {
  return /* @__PURE__ */ (0, Ie.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, Ie.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, Ie.jsx)("span", { className: "said", role: "status", children: t ? e : "" }),
    /* @__PURE__ */ (0, Ie.jsxs)("div", { className: "acts", children: [
      l,
      a && /* @__PURE__ */ (0, Ie.jsx)("button", { type: "button", className: "link", onClick: a, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var T0 = k(H(), 1);

// design/react/kit/steps.jsx
var nm = k(H(), 1);

// design/react/kit/talk.jsx
var He = k(H(), 1);
function um({ title: t, label: e = typeof t == "string" ? t : void 0, stacked: a, page: l, answers: n, own: u, children: i }) {
  return /* @__PURE__ */ (0, He.jsxs)("div", { className: st("question", a && "stacked", l && "open-page"), role: e && "group", "aria-label": e, children: [
    /* @__PURE__ */ (0, He.jsxs)("div", { className: "what", children: [
      t && /* @__PURE__ */ (0, He.jsx)("h3", { children: t }),
      i
    ] }),
    n && /* @__PURE__ */ (0, He.jsx)("div", { className: "acts", children: n }),
    u && /* @__PURE__ */ (0, He.jsx)("div", { className: "own", children: u })
  ] });
}
var im = ({ children: t }) => /* @__PURE__ */ (0, He.jsx)("ul", { className: "findings", children: t });
function om({ title: t, weight: e, must: a, state: l = "todo", label: n, children: u }) {
  return /* @__PURE__ */ (0, He.jsxs)("li", { children: [
    e && /* @__PURE__ */ (0, He.jsx)("span", { className: st("weight", a && "must"), children: e }),
    /* @__PURE__ */ (0, He.jsx)(Ma, { state: l, label: n }),
    /* @__PURE__ */ (0, He.jsxs)("div", { children: [
      /* @__PURE__ */ (0, He.jsx)("b", { children: t }),
      u
    ] })
  ] });
}

// screens/shell.jsx
var qu = k(H(), 1), ta = /* @__PURE__ */ (0, qu.jsx)("div", { className: "side", "aria-hidden": "true" }), Vl = /* @__PURE__ */ (0, qu.jsx)("span", {}), ul = () => matchMedia("(max-width: 899px)").matches, Ra = (t) => t.down && /* @__PURE__ */ (0, qu.jsxs)(ao, { children: [
  /* @__PURE__ */ (0, qu.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function Zl(t, e, a) {
  let l = history.state;
  location.hash === e ? (location.hash = a, history.replaceState({ list: e }, "")) : history.replaceState(l, "", a), t.draw();
}
function Ua(t, e) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", e), t.draw();
}

// screens/decided.jsx
var W = k(H(), 1), $l = { kept: 0, undone: 0 }, Lu = [], il = null, lo = "", no = "#decided", cm = (t) => `${no}/${encodeURIComponent(t)}`;
function E0() {
  $l.kept = $l.undone = Lu.length = 0, il = null, lo = "";
}
function z0({ context: t, at: e }) {
  let { now: a, kept: l } = t, n = t.down, u = a?.decided || [], i = u.find((r) => r.id === e.id);
  i?.id === lo && (lo = ""), i && il?.id !== i.id && (il = { id: i.id, since: Date.now() }), e.id && e.id !== lo && a && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((r) => r.id === e.id) && location.hash === cm(e.id) && Ua(t, no);
  });
  let o = () => !n && (!il || ol.settled(il.since, Date.now())), c = (r) => {
    r.repeat && (r.key === "Enter" || r.key === " ") && r.preventDefault();
  }, s = (r) => () => {
    o() && (il && (il.since = Date.now()), t.tell(r));
  }, f = (r) => Zl(t, no, cm(r)), p = (r, v) => s(async () => {
    let y = u.map((A) => A.id), O = y.indexOf(r[0].id);
    for (let A of r)
      await sm.post("look_over", { decided: A.id, how: v }), $l[v] += 1, v === "kept" && Lu.push(A.id);
    if (!e.id || location.hash !== cm(e.id)) return;
    let U = new Set(r.map((A) => A.id)), B = [...y.slice(O + 1), ...y.slice(0, O)].find((A) => !U.has(A));
    B ? f(B) : Ua(t, no);
  }), d = s(async () => {
    let r = Lu[Lu.length - 1];
    await sm.post("look_over", { decided: r, how: "again" }), Lu.pop(), $l.kept -= 1, lo = r, f(r);
  }), h = (r, v, y, O) => /* @__PURE__ */ (0, W.jsx)(_, { "data-f": r, variant: v, disabled: n, onKeyDown: c, onClick: O, children: y }), b = Lu.length > 0 && /* @__PURE__ */ (0, W.jsx)(gt, { "data-f": "oneBack", disabled: n, onKeyDown: c, onClick: d, children: "Back to the one before" }), T = u.filter((r) => !r.undoing), R = $l.kept + $l.undone, m = null;
  if (i) {
    let r = ol.preview(a, i), v = l.projects.get(i.project)?.name || "", y = i.chat ? /* @__PURE__ */ (0, W.jsx)("a", { className: "btn", href: ol.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => Bw(i.chat, ol.aboutDecided(i.what, Rw[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      o() && (il && (il.since = Date.now()), t.start(i.project, a.opens[i.stream] ? i.stream : void 0, { words: ol.aboutDecided(i.what) }));
    });
    m = /* @__PURE__ */ (0, W.jsxs)(
      Ee,
      {
        title: i.what,
        onClose: () => Ua(t, no),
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
            /* @__PURE__ */ (0, W.jsx)("ol", { children: r.tickets.map((O, U) => /* @__PURE__ */ (0, W.jsxs)("li", { className: O.added ? "added" : void 0, children: [
              O.title,
              O.added && /* @__PURE__ */ (0, W.jsx)("em", { children: "added" })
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
    fa,
    {
      name: "decided",
      side: ta,
      bar: Vl,
      kind: "decided",
      usual: "half",
      banner: Ra(t),
      opened: m,
      head: /* @__PURE__ */ (0, W.jsxs)(W.Fragment, { children: [
        /* @__PURE__ */ (0, W.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, W.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(ul() && i) && /* @__PURE__ */ (0, W.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, W.jsx)(sa, { title: `${u.length} left`, children: u.map((r) => /* @__PURE__ */ (0, W.jsx)(Fe, { id: r.id, name: r.what, why: l.projects.get(r.project)?.name || "", tone: "muted", "data-f": `decided:${r.id}`, current: r.id === e.id, onOpen: () => f(r.id) }, r.id)) }) : a && /* @__PURE__ */ (0, W.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, W.jsx)("h2", { children: R ? "That was all of it" : "Nothing to look over" }),
          R > 0 && /* @__PURE__ */ (0, W.jsx)("p", { children: `${$l.kept} kept, ${$l.undone} undone.` }),
          /* @__PURE__ */ (0, W.jsx)("a", { className: "btn", href: "#now", "data-f": "home", children: "Back to Now" })
        ] }),
        /* @__PURE__ */ (0, W.jsxs)("p", { className: "lp-under", children: [
          T.length > 1 && /* @__PURE__ */ (0, W.jsx)(gt, { "data-f": "keepAll", disabled: n, onKeyDown: c, onClick: p(T, "kept"), children: `Keep all ${T.length}` }),
          b
        ] })
      ]
    }
  );
}

// screens/health.jsx
var ps = k(Xt(), 1);
import { about as Hw, facts as xw, hundredths as _0, limitOf as qw, PARTS as hs, roughly as fm, SAYS as C0, sizeOf as Lw, WRONG_LIMIT as O0 } from "../../health-rules.js";
import * as Y from "../health.js";
import { say as jw } from "../../kit.js";
import { many as Rn } from "../../rules.js";
var S = k(H(), 1), rm = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, dm = (t, e) => `#health/${encodeURIComponent(t)}${e ? `/${e}` : ""}`, Kl = (t) => /* @__PURE__ */ (0, S.jsx)("p", { className: "muted", children: t }), ms = (t) => /* @__PURE__ */ (0, S.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, S.jsx)(al, {}),
  " ",
  t
] });
function Yw({ all: t }, e) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, S.jsx)(ll, {}) } : t.says?.length ? { why: C0[t.says[0].what](t.says[0], t, Y.took)[0], mark: /* @__PURE__ */ (0, S.jsx)(ll, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${Y.took(t.middle)} in the middle of the last ${Rn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: e ? "ae isn't running." : "Working it out.", mark: e ? null : /* @__PURE__ */ (0, S.jsx)(al, {}) };
}
function Gw({ all: t }) {
  let e = t && !t.wrong ? Object.values(t.share).reduce((l, n) => l + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !e) return { why: "Nothing merged here yet" };
  let a = _0(hs.map(([l]) => t.share[l]), e);
  return { why: hs.map(([, l], n) => [l, a[n]]).sort((l, n) => n[1] - l[1]).slice(0, 2).map(([l, n]) => `${l} ${n}%`).join(", ") };
}
function Qw({ trees: t, clearing: e }) {
  if (e) return { why: `Clearing ${Rn(e, "worktree")}.`, mark: /* @__PURE__ */ (0, S.jsx)(al, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, S.jsx)(ll, {}) };
  let a = t.worktrees.filter((l) => !l.why).length;
  return { why: t.worktrees.length ? `${Rn(t.worktrees.length, "worktree")}, ${a} can go` : "None" };
}
var Xw = { tests: Yw, time: Gw, trees: Qw }, ju = 320, Yu = 56, Bn = 5;
function Vw({ runs: t, limit: e }) {
  let a = t.map((o) => o.seconds), l = Math.max(...a, e || 0) || 1, n = (ju - 2 * Bn) / Math.max(1, t.length - 1), u = (o) => (Bn + (t.length > 1 ? o * n : ju - 2 * Bn)).toFixed(1), i = (o) => (Yu - Bn - o / l * (Yu - 2 * Bn)).toFixed(1);
  return /* @__PURE__ */ (0, S.jsxs)("svg", { className: "spark", viewBox: `0 0 ${ju} ${Yu}`, role: "img", "aria-label": `${Rn(t.length, "run")}, from ${Y.took(Math.min(...a))} to ${Y.took(Math.max(...a))}. The last took ${Y.took(a.at(-1))}.`, children: [
    /* @__PURE__ */ (0, S.jsx)("line", { className: "floor", x1: "0", x2: ju, y1: Yu - Bn, y2: Yu - Bn }),
    e > 0 && /* @__PURE__ */ (0, S.jsx)("line", { className: "limit", x1: "0", x2: ju, y1: i(e), y2: i(e) }),
    /* @__PURE__ */ (0, S.jsx)("polyline", { points: a.map((o, c) => `${u(c)},${i(o)}`).join(" ") }),
    /* @__PURE__ */ (0, S.jsx)("circle", { cx: u(t.length - 1), cy: i(a.at(-1)), r: "4" }),
    a.map((o, c) => /* @__PURE__ */ (0, S.jsx)("rect", { className: "hit", x: (u(c) - n / 2).toFixed(1), y: "0", width: Math.min(n, ju).toFixed(1), height: Yu, children: /* @__PURE__ */ (0, S.jsx)("title", { children: `${Y.took(o)}, run ${c + 1} of ${t.length}` }) }, c))
  ] });
}
function Zw({ context: t, project: e, limit: a, typed: l }) {
  let n = l ?? (a || "");
  return /* @__PURE__ */ (0, S.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = qw(String(n).trim());
    i ? Y.setLimit(e, i) : (Y.ui.limitWrong = e, jw(O0), t.draw());
  }, children: [
    /* @__PURE__ */ (0, S.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, S.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      Y.type(e, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, S.jsx)(_, { type: "submit", disabled: t.down, children: a ? "Change it" : "Set it" }),
    a > 0 && /* @__PURE__ */ (0, S.jsx)(_, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => Y.setLimit(e, 0), children: "No limit" }),
    Y.ui.limitWrong === e && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: O0 })
  ] });
}
function $w({ context: t, project: e, all: a, typed: l }) {
  let { runs: n, limit: u } = a, i = n.map((c) => c.seconds), o = Y.ui.shownRuns === e;
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    a.says?.length > 0 && /* @__PURE__ */ (0, S.jsxs)("div", { className: "lp-says", children: [
      a.says.map((c) => {
        let [s, f] = C0[c.what](c, a, Y.took);
        return /* @__PURE__ */ (0, S.jsxs)("p", { children: [
          /* @__PURE__ */ (0, S.jsx)("b", { children: s }),
          f
        ] }, c.what);
      }),
      /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "askhealth", disabled: t.down, onClick: () => Y.haveLookedInto(e, a), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsxs)("p", { children: [
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(a.middle) }),
        ` is the middle of the last ${Rn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(a.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, S.jsx)(Vw, { runs: n, limit: u }),
      Kl(`First ${Y.took(i[0])}, last ${Y.took(i.at(-1))}, fastest ${Y.took(Math.min(...i))}, slowest ${Y.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${Y.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, S.jsxs)("div", { children: [
        /* @__PURE__ */ (0, S.jsxs)(gt, { muted: !0, "data-f": "eachrun", "aria-expanded": o, onClick: () => {
          Y.ui.shownRuns = o ? "" : e, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, S.jsx)(Te, {})
        ] }),
        o && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
          Kl("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, S.jsx)("ul", { className: "runs", children: [...i].reverse().map((c, s) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
            /* @__PURE__ */ (0, S.jsx)("span", { children: s ? `${s + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, S.jsx)("span", { children: Y.took(c) })
          ] }, s)) })
        ] })
      ] })
    ] }) : Kl("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, S.jsx)(Zw, { context: t, project: e, limit: u, typed: l })
  ] });
}
function Kw({ all: { share: t, pieces: e } }) {
  let a = Object.values(t).reduce((n, u) => n + u, 0);
  if (!e || !a) return Kl("Nothing was merged here yet that ae kept all the times of.");
  let l = _0(hs.map(([n]) => t[n]), a);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("p", { children: e > 1 ? `The last ${e} merged pieces of work, from proposed to merged. They took ${fm(a / e)} on average.` : `The one merged piece of work, from proposed to merged. It took ${fm(a)}.` }),
    /* @__PURE__ */ (0, S.jsx)("ul", { className: "shares", children: hs.map(([n, u], i) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
      /* @__PURE__ */ (0, S.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, S.jsx)("i", { style: { width: `${t[n] / a * 100}%` } }) }),
      /* @__PURE__ */ (0, S.jsx)("span", { children: `${l[i]}%` }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "muted", children: fm(t[n] / e) })
    ] }, n)) }),
    Kl("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function Jw({ context: t, project: e, one: a, on: l, looking: n }) {
  let u = /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("small", { children: xw(a) }),
    /* @__PURE__ */ (0, S.jsx)("small", { id: `about-${a.id}`, children: a.why || Hw(a) })
  ] });
  return a.why ? /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)("b", { children: a.name }),
    u
  ] }) : /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)(
      We,
      {
        "data-f": `tree${a.id}`,
        "aria-describedby": `about-${a.id}`,
        checked: l.has(a.id),
        disabled: t.down || Y.ui.sure === e || n,
        onChange: (i) => Y.tick(e, a, i),
        children: /* @__PURE__ */ (0, S.jsx)("b", { children: a.name })
      }
    ),
    u
  ] });
}
function Ww({ context: t, project: e, going: a }) {
  let l = a.length === 1, n = a.filter((o) => o.branch_goes), u = a.some((o) => o.origin_goes), i = n.length ? ` ${l ? "Its branch goes" : n.length < a.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, S.jsxs)(Pe, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, S.jsxs)("p", { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: `Delete ${l ? "this folder" : `these ${a.length} folders`} for good? ` }),
      `${a.map((o) => o.name).join(", ")}, with all that's in ${l ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, S.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "nevermind", onClick: () => {
        Y.ui.sure = "", t.draw(), Y.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "clearsure", disabled: t.down, onClick: () => Y.clear(e, a.map((o) => o.id)), children: l ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function Fw({ context: t, project: e, trees: a, looking: l, clearing: n, came: u, ticked: i }) {
  let o = u && /* @__PURE__ */ (0, S.jsx)("ul", { className: "bullets", children: u.map((m) => /* @__PURE__ */ (0, S.jsx)("li", { children: m }, m)) });
  if (n) return ms(`Clearing ${Rn(n, "worktree")}. ae looks at each again first.`);
  if (!a) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    ms("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let c = l ? ms("Looking again.") : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(gt, { "data-f": "treesagain", disabled: t.down, onClick: () => Y.lookAgain(e), children: "Look again" }) });
  if (a.wrong) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: `They couldn't be looked at. ${a.wrong}` }),
    c
  ] });
  let { worktrees: s, problems: f } = a, p = s.filter((m) => !m.why), d = s.filter((m) => m.why), h = s.reduce((m, r) => m + r.size, 0), b = s.every((m) => m.whole), T = p.filter((m) => i.has(m.id)), R = (m) => /* @__PURE__ */ (0, S.jsx)(Jw, { context: t, project: e, one: m, on: i, looking: l }, m.id);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: s.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: Rn(s.length, "worktree") }),
      `, ${Lw(h, b)}${b || h >= 1e6 ? " together" : ""}. ${p.length ? `${p.length} can go.` : "None can go now."}`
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
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: p.map(R) }),
      Y.ui.sure === e && T.length ? /* @__PURE__ */ (0, S.jsx)(Ww, { context: t, project: e, going: T }) : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "cleartrees", disabled: t.down || !T.length || l, onClick: () => {
        Y.ui.sure = e, t.draw(), Y.focus("nevermind");
      }, children: T.length ? `Clear the ${T.length} ticked` : "Nothing is ticked" }) }),
      Kl("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    d.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: d.map(R) })
    ] })
  ] });
}
function k0({ context: t, at: e, back: a }) {
  let l = t.kept.projects.get(e.project), n = [...t.kept.projects.values()].filter((f) => Y.withRepo(f) || f.id === e.project), u = l && rm[e.open] ? e.open : "";
  l && queueMicrotask(() => Y.wanted(e.project, !0));
  let i = () => Ua(t, dm(e.project));
  u !== "trees" && (Y.ui.sure = "");
  let o = (0, ps.useRef)(null);
  (0, ps.useEffect)(() => {
    if (!l) return;
    let f = o.current;
    o.current = { project: e.project, part: u }, !u && !f?.part && f?.project !== e.project && document.querySelector(`#screens [data-row="${e.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [e.project, u, !!l]);
  let c = u && Y.of(e.project), s = null;
  if (u) {
    let { all: f } = c, p = u === "trees" ? /* @__PURE__ */ (0, S.jsx)(Fw, { context: t, project: e.project, ...c }) : t.down && (!f || f.wrong) ? Kl("ae isn't running.") : f ? f.wrong ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("p", { children: `It couldn't be worked out. ${f.wrong}` }),
      /* @__PURE__ */ (0, S.jsx)(_, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => Y.again(e.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, S.jsx)($w, { context: t, project: e.project, all: f, typed: c.typed }) : /* @__PURE__ */ (0, S.jsx)(Kw, { all: f }) : ms("Working it out.");
    s = /* @__PURE__ */ (0, S.jsxs)(Ee, { title: rm[u], aside: l.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      p
    ] }, `${e.project}/${u}`);
  }
  return /* @__PURE__ */ (0, S.jsxs)(
    fa,
    {
      name: "health",
      side: ta,
      bar: Vl,
      kind: "health",
      usual: "half",
      banner: Ra(t),
      opened: s,
      head: /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
        /* @__PURE__ */ (0, S.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, S.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !l && t.ready && Kl("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((f) => {
          let p = Y.of(f.id);
          return /* @__PURE__ */ (0, S.jsx)(sa, { title: f.name, children: Object.entries(rm).map(([d, h]) => {
            let b = Xw[d](p, t.down);
            return /* @__PURE__ */ (0, S.jsx)(
              Fe,
              {
                id: `${f.id}/${d}`,
                name: h,
                why: b.why,
                tone: b.tone || "muted",
                mark: b.mark,
                "data-f": `health:${f.id}:${d}`,
                current: f.id === e.project && d === u,
                onOpen: () => Zl(t, dm(e.project), dm(f.id, d))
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
import * as M0 from "../../api.js";
import { draft as da, drafts as oe, say as B0 } from "../../kit.js";
import { route as Iw } from "../chat-rules.js";
import { talk as Pw } from "../now-rules.js";
var V = k(H(), 1), io = "new", vs = "new:where", uo = "new:tries", Gu = "new:for", mm = "new:mode", Wl = {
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
}, tT = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], ra = !1, Jl = "", oo = !1, Fl = "", co = "", hm = !1;
async function R0(t, e, a, l, n) {
  ra = !0, t.draw();
  let u = JSON.stringify(l), i = oe[uo]?.[u] || crypto.randomUUID();
  da(uo, { ...oe[uo], [u]: i });
  let o, c = await t.tell(async () => {
    o = await M0.post(e, { ...a, once: i }), t.merge({ conversations: [o] });
  });
  if (ra = !1, c) {
    let { [u]: s, ...f } = oe[uo] || {};
    da(uo, Object.keys(f).length ? f : ""), n();
  }
  t.draw(), c && Iw(location.hash).view === "new" && (location.hash = Pw(o.id));
}
var U0 = (t) => t.kept.projects.has(oe[vs]) ? oe[vs] : [...t.kept.projects.keys()][0] || "";
async function A0(t) {
  let e = String(oe[io] || "").trim(), a = U0(t);
  if (!(ra || !a)) {
    if (co = "words", oo = !e, oo) {
      t.draw(), B0("There's nothing in it yet."), pm();
      return;
    }
    da(vs, a), await R0(t, "start_chat", { project: a, words: e }, [a, e], () => da(io, ""));
  }
}
async function D0(t, e) {
  let a = String(oe[Wl[e].words] || "").trim() || Wl[e].otherwise || "", l = t.kept.projects.has(oe[Gu]) ? oe[Gu] : "", n = e === "bug" && oe[mm] || "prove";
  if (!ra) {
    if (co = e, Fl = !l && "Choose a project." || !a && Wl[e].none || "", Fl) {
      t.draw(), B0(Fl), document.getElementById(`new-${l ? "what" : "project"}-${e}`)?.focus();
      return;
    }
    await R0(t, "start_flow", { project: l, kind: e, words: a, mode: n }, e === "bug" ? [e, n, l, a] : [e, l, a], () => {
      da(Wl[e].words, ""), da(Gu, ""), Jl = "";
    });
  }
}
function eT({ context: t, kind: e, told: a }) {
  let l = Wl[e], n = oe[mm] || "prove", u = t.kept.projects.has(oe[Gu]) ? oe[Gu] : "", i = (o, c, s) => /* @__PURE__ */ (0, V.jsx)(We, { radio: !0, name: "new-mode", value: o, hint: s, checked: n === o, disabled: ra, onChange: () => {
    da(mm, o), t.draw();
  }, children: c });
  return /* @__PURE__ */ (0, V.jsxs)("form", { className: "setup", onSubmit: (o) => {
    o.preventDefault(), D0(t, e);
  }, children: [
    /* @__PURE__ */ (0, V.jsx)("label", { htmlFor: `new-project-${e}`, children: "Project" }),
    /* @__PURE__ */ (0, V.jsxs)("select", { className: "field", id: `new-project-${e}`, value: u, disabled: ra, onChange: (o) => {
      da(Gu, o.target.value), Fl = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, V.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((o) => /* @__PURE__ */ (0, V.jsx)("option", { value: o.id, children: o.name }, o.id))
    ] }),
    /* @__PURE__ */ (0, V.jsx)("label", { htmlFor: `new-what-${e}`, children: l.ask }),
    /* @__PURE__ */ (0, V.jsx)(
      to,
      {
        rows: 2,
        id: `new-what-${e}`,
        placeholder: l.hint,
        value: oe[l.words] || "",
        readOnly: ra,
        onChange: (o) => {
          da(l.words, o), Fl = "", t.draw();
        },
        onKeyDown: (o) => {
          o.key !== "Enter" || o.shiftKey || o.nativeEvent?.isComposing || ul() || (o.preventDefault(), o.repeat || D0(t, e));
        }
      }
    ),
    e === "bug" && /* @__PURE__ */ (0, V.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, V.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: `Steps: ${l.steps}.` }),
    a && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: a }),
    /* @__PURE__ */ (0, V.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, V.jsx)(_, { type: "submit", variant: "go", "aria-disabled": ra, children: "Start" }) })
  ] });
}
function H0({ context: t, back: e }) {
  let a = [...t.kept.projects.values()], l = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!Jl && co === Jl, u = oo && "There's nothing in it yet." || (n ? "" : l), i = /* @__PURE__ */ (0, V.jsx)(Ee, { title: "Flows", children: tT.map(([o, c]) => /* @__PURE__ */ (0, V.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, V.jsx)("h2", { children: o }),
    /* @__PURE__ */ (0, V.jsx)("div", { children: c.length ? c.map(([s, f, p]) => /* @__PURE__ */ (0, V.jsxs)("div", { children: [
      /* @__PURE__ */ (0, V.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${s}`,
          disabled: !(s in Wl) || !a.length,
          "aria-expanded": s in Wl ? Jl === s : void 0,
          onClick: () => {
            Jl = Jl === s ? "" : s, Fl = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, V.jsxs)("b", { children: [
              f,
              !(s in Wl) && /* @__PURE__ */ (0, V.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, V.jsx)("span", { children: p })
          ]
        }
      ),
      Jl === s && /* @__PURE__ */ (0, V.jsx)(eT, { context: t, kind: s, told: co === s ? Fl || (n ? l : "") : "" })
    ] }, s)) : /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, o)) });
  return /* @__PURE__ */ (0, V.jsxs)(
    Id,
    {
      name: "new",
      side: ta,
      title: "New",
      kind: "writeup",
      onBack: e,
      banner: Ra(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: hm,
      onTurn: (o) => {
        hm = o, t.draw();
      },
      below: ({ size: o }) => /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
        o === "full" && (t.now ? u : l) && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : l }),
        t.now && (a.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, V.jsx)("div", { onSubmit: () => {
            String(oe[io] || "").trim() || A0(t);
          }, children: /* @__PURE__ */ (0, V.jsx)(
            Xd,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: oe[io] || "",
              disabled: ra,
              onChange: (c) => {
                ra || (da(io, c), oo = !1, t.draw());
              },
              onSend: () => A0(t),
              to: /* @__PURE__ */ (0, V.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: U0(t), disabled: ra, onChange: (c) => {
                da(vs, c.target.value), t.draw();
              }, children: a.map((c) => /* @__PURE__ */ (0, V.jsx)("option", { value: c.id, children: c.name }, c.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, V.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, V.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, V.jsx)(_, { onClick: () => t.newProject(), children: "New project" })
        ] }))
      ] }),
      children: [
        /* @__PURE__ */ (0, V.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", children: l }),
        /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        u && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: u })
      ]
    }
  );
}
function x0() {
  Jl = "", oo = !1, hm = !1, Fl = co = "";
}
var pm = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/now.jsx
import * as gm from "../../api.js";
import * as bs from "../ask.js";
import { arrivals as $0 } from "../moves.js";
import * as ot from "../now-rules.js";
import { hasDraft as iT } from "../sheet.js";
import { builderChat as oT } from "../work.js";

// screens/card.jsx
var L0 = k(Xt(), 1);
import { drawWith as lT } from "../../kit.js";
var nT = {
  class: "className",
  tabindex: "tabIndex",
  autocomplete: "autoComplete",
  onclick: "onClick",
  onchange: "onChange",
  oninput: "onInput",
  onkeydown: "onKeyDown",
  onsubmit: "onSubmit",
  ontoggle: "onToggle"
}, q0 = (t, e) => (a) => {
  !a || a.saidAs === String(e) || (a.saidAs = String(e), a[t] !== e && (a[t] = e));
};
function uT(t, e = {}, ...a) {
  let l = { key: e["data-f"] || e["data-row"] || void 0 };
  for (let [n, u] of Object.entries(e))
    u === !1 || u == null || (n === "onwheel" ? l.ref = (i) => {
      i && (i.onwheel = u);
    } : n === "value" && t === "textarea" ? (l.defaultValue = u, l.ref = q0("value", u)) : n !== "selected" && (l[nT[n] || n] = u), n === "class" && u === "btn yes" && (l.className = "btn needs yes"), n === "class" && u === "underlined" && (l.className = "link underlined"));
  if (t === "input" && ["checkbox", "radio"].includes(e.type) && (l.checked = !!e.checked, l.onChange ||= () => {
  }), t === "textarea" && (l.className = "field"), t === "select") {
    let n = a.flat(9).find((u) => u?.props?.["data-chosen"])?.props.value;
    n !== void 0 && (l.defaultValue = n, l.ref = q0("value", n));
  }
  return t === "option" && e.selected && (l["data-chosen"] = !0), (0, L0.createElement)(t, l, ...a);
}
var vm = (t) => lT(uT, t);

// screens/now.jsx
var z = k(H(), 1), j0 = 500, ys = { id: "", at: 0 }, gs = null, cT = (t, e) => {
  let a = oT(t.kept, e);
  return a ? ot.talk(a.id) : ot.piece(e);
}, K0 = (t, e) => ot.opens(e, cT(t, e.task));
function J0({ context: t, one: e, f: a }) {
  if (!e.task) return e.title;
  let l = !["", "yes", "kept", void 0].includes(t.kept.tasks.get(e.task)?.tidied), n = e.chat || !l && e.conversation;
  return /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: n ? ot.talk(n) : ot.piece(e.task), "data-f": a, children: e.title });
}
var Y0 = { running: "at work", ready: "getting ready", pausing: "pausing" }, G0 = { paused: "paused", stopped: "stopped", refused: "not merged", off: "switched off" }, Q0 = { limit: "waits", turn: "waits" }, X0 = (t, e) => /* @__PURE__ */ (0, z.jsx)("svg", { className: t, viewBox: "0 0 12 12", "aria-hidden": "true", children: /* @__PURE__ */ (0, z.jsx)("path", { d: e }) });
function sT(t) {
  return Y0[t] ? /* @__PURE__ */ (0, z.jsx)(al, { label: Y0[t] }) : G0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    X0("state-mark", "M4 2.5v7M8 2.5v7"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: G0[t] })
  ] }) : Q0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    X0("state-mark todo", "M6 2.2a3.8 3.8 0 1 0 .01 0z"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: Q0[t] })
  ] }) : null;
}
var so = (t, e, a) => e || t?.kind === "held" ? /* @__PURE__ */ (0, z.jsx)(ll, {}) : t ? /* @__PURE__ */ (0, z.jsx)(Je, {}) : sT(a);
function fo({ f: t, mark: e, name: a, why: l, num: n, tone: u, current: i, href: o, onPress: c, sub: s, children: f, end: p, ...d }) {
  let h = o ? "a" : "button";
  return /* @__PURE__ */ (0, z.jsxs)("li", { className: ["line-item", s && "sub", n !== void 0 && "timed"].filter(Boolean).join(" "), children: [
    /* @__PURE__ */ (0, z.jsxs)(h, { className: "line", "data-f": t, ...o ? { href: o } : { type: "button", onClick: c }, "aria-current": i ? "true" : void 0, ...d, children: [
      /* @__PURE__ */ (0, z.jsx)("span", { className: "mark", children: e }),
      /* @__PURE__ */ (0, z.jsx)("span", { className: "name", children: a }),
      /* @__PURE__ */ (0, z.jsx)("span", { className: u ? `why ${u}` : "why", children: l }),
      n && /* @__PURE__ */ (0, z.jsx)("span", { className: "num", children: n }),
      f
    ] }),
    p
  ] });
}
function fT({ view: t, row: { wait: e, name: a, projectName: l } }) {
  let n = t.ui.lost.has(e.decision), u = [a && l, ot.waitSays(e, t.needs(e))].filter(Boolean).join(" \xB7 "), i = /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    n ? "Your answer didn't get through. " : "",
    u
  ] });
  return /* @__PURE__ */ (0, z.jsx)(
    fo,
    {
      f: `line:${e.decision}`,
      "data-line": e.decision,
      href: `#now/${e.decision}`,
      current: t.ui.shown === e.decision,
      mark: so(e),
      name: a || l,
      tone: n ? "bad" : "",
      why: iT(e) ? /* @__PURE__ */ (0, z.jsx)($d, { children: i }) : i
    }
  );
}
function W0({ context: t, row: e }) {
  return /* @__PURE__ */ (0, z.jsx)(
    fo,
    {
      sub: e.sub,
      f: `t:${e.flight.task}`,
      href: K0(t, e.flight),
      mark: so(null, e.stuck, e.stands),
      name: e.name,
      tone: e.stuck ? "bad" : "muted",
      why: [e.projectName, e.says].filter(Boolean).join(" \xB7 "),
      num: e.time || ""
    }
  );
}
function V0({ view: t, id: e, label: a, done: l, total: n }) {
  return /* @__PURE__ */ (0, z.jsx)(eo, { "data-f": e, done: l, total: n, label: n ? a : `${a}: what's lined up`, open: t.ui.open.has(e), onOpen: () => t.toggle(e) });
}
function Z0(t, e) {
  let a = (n) => n.ticket || n.title, l = $0(`next:${t}`, e.map(a));
  return e.map((n) => {
    let u = l(a(n));
    return /* @__PURE__ */ (0, z.jsx)("li", { className: u === null ? void 0 : "just", "data-since": u === null ? void 0 : Date.now() - u, children: n.title }, a(n));
  });
}
function rT({ context: t, view: e, s: a, next: l }) {
  let n = new Map((t.now.done || []).map((o) => [o.task, o])), u = (a.finished || []).map((o) => ({ ...n.get(o.task), ...o })), i = a.state === "paused";
  return /* @__PURE__ */ (0, z.jsxs)("li", { className: "inside", children: [
    a.next.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: `${a.next.length} ${a.state === "planned" ? "not started" : "lined up"}` }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: l })
    ] }),
    u.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: "Done" }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: u.map((o) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)(J0, { context: t, one: o, f: `was:${o.ticket}` }) }, o.ticket)) })
    ] }),
    !t.down && a.state !== "planned" && /* @__PURE__ */ (0, z.jsxs)("p", { className: "acts", children: [
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `pause:${a.id}`, onClick: () => t.tell(() => gm.post(i ? "resume" : "pause", { stream: a.id })), children: i ? "Continue" : "Pause" }),
      ot.finishing(a) && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `stopnow:${a.id}`, onClick: () => t.tell(() => gm.post("pause", { stream: a.id, now: !0 })), children: "Stop now" })
    ] })
  ] });
}
function dT({ context: t, view: e, group: a, row: l }) {
  if (l.type === "agent") return /* @__PURE__ */ (0, z.jsx)(W0, { context: t, row: l });
  let n = { why: l.says, tone: "muted" };
  if (l.type === "planning")
    return /* @__PURE__ */ (0, z.jsx)(fo, { f: `planning:${a.project}`, href: ot.talk(l.conversation), mark: so(null, l.stuck), name: l.name, ...n, end: /* @__PURE__ */ (0, z.jsx)(eo, {}) });
  if (l.type === "fixes") {
    let p = l.fixes, d = `in:fixes:${a.project}`, h = e.ui.open.has(d), b = Z0(`fixes:${a.project}`, p.next);
    return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)(
        fo,
        {
          f: `next:fixes:${a.project}`,
          "aria-expanded": h,
          onPress: () => e.toggle(d),
          mark: so(null, l.stuck, l.stands),
          name: l.name,
          ...n,
          end: /* @__PURE__ */ (0, z.jsx)(V0, { view: e, id: d, label: l.name, done: 0, total: 0 })
        }
      ),
      h && /* @__PURE__ */ (0, z.jsxs)("li", { className: "inside", children: [
        p.next.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
          /* @__PURE__ */ (0, z.jsx)("h3", { children: `${p.next.length} lined up` }),
          /* @__PURE__ */ (0, z.jsx)("ul", { children: b })
        ] }),
        p.done_since > 0 && /* @__PURE__ */ (0, z.jsx)("p", { children: `${p.done_since} done since you left` })
      ] })
    ] });
  }
  let u = l.stream, i = `in:${u.id}`, o = u.planned ? [] : Z0(u.id, u.next), { chat: c, plan: s } = t.now.opens[u.id] || {}, f = e.isBuild(u.id) ? e.planAt(a.project) : c ? ot.talk(c, s) : "";
  return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    /* @__PURE__ */ (0, z.jsx)(
      fo,
      {
        f: `open:${u.id}`,
        href: f || void 0,
        onPress: f ? void 0 : () => e.firstChat(a.project, u.id),
        mark: so(null, !1, l.stands),
        name: l.name,
        ...n,
        end: u.planned ? /* @__PURE__ */ (0, z.jsx)(eo, {}) : /* @__PURE__ */ (0, z.jsx)(V0, { view: e, id: i, label: u.title, done: u.done, total: u.total })
      }
    ),
    !u.planned && e.ui.open.has(i) && /* @__PURE__ */ (0, z.jsx)(rT, { context: t, view: e, s: u, next: o })
  ] });
}
var F0 = (t, e) => vm(() => bs.receipt({ now: t.now, tell: t.tell, draw: t.draw, down: t.down, words: e.lineWords, undone: e.undone }));
function mT({ context: t, view: e }) {
  let { now: a } = t, l = ot.heading(a), n = ot.needs(a, [...t.kept.projects.values()]).find((o) => o.type === "wait"), u = ot.stuckAgents(a)[0], i = n ? `#now/${n.wait.decision}` : u ? K0(t, u.flight) : "#now";
  return /* @__PURE__ */ (0, z.jsxs)("div", { className: "page-head", children: [
    /* @__PURE__ */ (0, z.jsx)("h1", { className: "headline", children: ot.waiting(a) ? /* @__PURE__ */ (0, z.jsxs)("a", { "data-f": "jump", className: "jump", href: i, children: [
      /* @__PURE__ */ (0, z.jsx)(Je, {}),
      l
    ] }) : l }),
    F0(t, e),
    /* @__PURE__ */ (0, z.jsxs)("p", { className: "asides", children: [
      a.done.length > 0 && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", "data-f": "since", className: "link muted", "aria-expanded": e.ui.open.has("since"), onClick: () => e.toggle("since"), children: `${a.done.length} done since you left` }),
      a.decided.length > 0 && /* @__PURE__ */ (0, z.jsx)("a", { className: "link muted", href: "#decided", "data-f": "decided", children: `${a.decided.length} decided without you` })
    ] })
  ] });
}
var hT = ({ over: t, answers: e, boxes: a }) => /* @__PURE__ */ (0, z.jsx)(um, { stacked: !0, answers: e, own: a.length > 0 && a, children: t.flat().some(Boolean) && /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: t }) }), pT = (t) => /* @__PURE__ */ (0, z.jsx)(im, { children: t.map(({ f: e, word: a, head: l, said: n }) => /* @__PURE__ */ (0, z.jsxs)(
  om,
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
function vT(t, e) {
  let { ui: a } = e, { now: l } = t;
  if (!a.shown) return null;
  let n = l.waits.find((i) => i.decision === a.shown), u = !n && gs?.shown === a.shown && l.waits.find((i) => i.kind === "work" && i.task === gs.task);
  if (u) {
    let i = gs.shown;
    return queueMicrotask(() => {
      a.shown === i && location.replace(`#now/${u.decision}`);
    }), null;
  }
  return n?.kind === "work" && (gs = { shown: a.shown, task: n.task }), !n && a.answering !== a.shown && queueMicrotask(() => {
    a.shown && !t.now.waits.some((i) => i.decision === a.shown) && /^#now\//.test(location.hash) && location.replace("#now");
  }), n || null;
}
function gT(t, e, a) {
  ys.id !== a.decision && (ys = { id: a.decision, at: Date.now() }, setTimeout(t.draw, j0));
  let l = Date.now() - ys.at < j0 ? "settling" : void 0, n = t.kept.projects.get(a.project)?.name || "", [u, i] = vm(() => bs.card(a, { ...e.forPanel(), pinned: hT, found: (s) => pT(s) })), o = ul() && F0(t, e), c = o && o.props.children ? o : null;
  return /* @__PURE__ */ (0, z.jsxs)(Ee, { title: [n, a.title].filter(Boolean).join(", "), onClose: () => {
    location.hash = "#now";
  }, foot: /* @__PURE__ */ (0, z.jsx)("div", { className: l, children: i }), children: [
    c,
    /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: u }),
    a.kind === "merge" && a.task && /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: ot.merging(a.task), "data-f": "mergesteps", children: "Read its steps" })
  ] }, a.decision);
}
function I0({ context: t, view: e }) {
  let { now: a, kept: l, down: n } = t, { ui: u } = e, i = [...l.projects.values()], o = ot.needs(a, i), c = vT(t, e);
  c || (ys = { id: "", at: 0 });
  for (let f of a.projects) f.fixes || $0(`next:fixes:${f.project}`, []);
  let s = ot.held(a);
  return /* @__PURE__ */ (0, z.jsxs)(fa, { name: "now", side: ta, bar: Vl, kind: "now", usual: "half", opened: c && gT(t, e, c), head: /* @__PURE__ */ (0, z.jsx)("h1", { children: "Now" }), children: [
    n && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.refused || "ae isn't running. This is how it was." }),
    /* @__PURE__ */ (0, z.jsx)(mT, { context: t, view: e }),
    !n && s && /* @__PURE__ */ (0, z.jsx)("p", { className: "held", role: "status", children: s }),
    u.problem && u.problem !== u.refused && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", children: u.problem }),
    u.hint && !u.shown && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.hint }),
    u.open.has("since") && /* @__PURE__ */ (0, z.jsx)("div", { className: "since-list", children: ot.doneBy(a).map((f) => /* @__PURE__ */ (0, z.jsxs)("section", { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: f.name }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: f.done.map((p) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)(J0, { context: t, one: p, f: `pop:${p.task}` }) }, p.task)) })
    ] }, f.name)) }),
    o.length > 0 && /* @__PURE__ */ (0, z.jsx)(sa, { title: "Waits for you", children: o.map((f) => f.type === "wait" ? /* @__PURE__ */ (0, z.jsx)(fT, { view: e, row: f }, f.wait.decision) : /* @__PURE__ */ (0, z.jsx)(W0, { context: t, row: f }, f.flight.task)) }),
    ot.rows(a, i).map((f) => /* @__PURE__ */ (0, z.jsx)(sa, { title: f.name, children: f.rows.map((p) => /* @__PURE__ */ (0, z.jsx)(dT, { context: t, view: e, group: f, row: p }, `${p.type}:${p.stream?.id || p.flight?.task || p.conversation || ""}`)) }, f.project)),
    l.projects.size ? !a.projects.length && !a.waits.length && !a.planned.length && /* @__PURE__ */ (0, z.jsx)("p", { className: "muted", children: "Nothing is under way." }) : /* @__PURE__ */ (0, z.jsxs)("div", { className: "empty", children: [
      /* @__PURE__ */ (0, z.jsx)("h2", { children: "A project is where work begins." }),
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": "firstproject", onClick: t.newProject, children: "New project" })
    ] })
  ] });
}

// screens/plan/screen.jsx
var N1 = k(Xt(), 1);
import { talk as xT } from "../lead-chat.js";
import * as en from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as _T } from "../design.js";
import { clock as CT } from "../../kit.js";
import { talk as c1 } from "../lead-chat.js";
import { talk as s1 } from "../now-rules.js";
import * as Dt from "../live-rules.js";

// screens/plan/store.js
var Em = {};
F1(Em, {
  address: () => Qu,
  answer: () => Ut,
  ctx: () => Gt,
  draw: () => $,
  everyList: () => mo,
  forget: () => Sm,
  jot: () => wm,
  jotted: () => Tm,
  listOf: () => Zu,
  move: () => Ot,
  on: () => xe,
  pause: () => Xu,
  pick: () => Ns,
  send: () => yt,
  show: () => Nm,
  shut: () => cl,
  stale: () => Pl,
  step: () => ho,
  targets: () => Ha,
  toggle: () => Un,
  ui: () => E,
  where: () => Vu
});
import * as Il from "../../api.js";
import { say as yT } from "../../kit.js";
var bT = 3e4, ST = 3e3, ma = /* @__PURE__ */ new Map(), bm = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = bm(), Ss = /* @__PURE__ */ new Map(), xe = "", Gt = null, ym = !1, ro = 0, $ = () => Gt.draw(), Ut = () => ma.get(xe)?.answer || null, Qu = (t, e) => `#plan/${encodeURIComponent(t)}${e ? `/${encodeURIComponent(e)}` : ""}`;
async function NT(t) {
  ma.set(t, { ...ma.get(t), asked: Date.now() });
  try {
    let e = await Il.get("live", { project: t });
    ma.get(t).asked !== -1 && ma.set(t, { asked: Date.now(), answer: e });
  } catch (e) {
    e instanceof Il.Down || ma.set(t, { asked: Date.now(), answer: { ...ma.get(t).answer || { builds: null }, problem: e.message } });
  }
  $();
}
function Pl(t) {
  let e = ma.get(t);
  e && ma.set(t, { ...e, asked: 0 });
}
function Sm() {
  E = bm(), xe = "", clearTimeout(ro), ro = 0;
}
function Nm(t, e, a = "") {
  Gt = t, e !== xe && (E = bm(), xe = e), a !== E.open && (E.open = a, E.edit = null);
  let l = ma.get(e);
  !Gt.down && Gt.ready && (!l || Date.now() - l.asked >= bT) && NT(e);
  let n = Ut(), u = (i) => i === "looking" || i === "planning";
  !ro && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (ro = setTimeout(() => {
    ro = 0, Pl(e), $();
  }, ST));
}
function Un(t) {
  E.open === t ? cl() : Zl(Gt, Qu(xe), Qu(xe, t));
}
var cl = () => Ua(Gt, Qu(xe));
function wm(t) {
  return Ss.has(t) || Ss.set(t, { title: "", label: "" }), Ss.get(t);
}
var Tm = (t) => Ss.set(t, { title: "", label: "" });
async function yt(t, e) {
  if (ym) return !1;
  ym = !0;
  let a = xe, l = !1;
  try {
    let n = await Il.post(t, { project: a, ...e });
    ma.set(a, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? e.to : "" }, l = !0;
  } catch (n) {
    E.receipt = { words: n instanceof Il.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? e.press : "" }, Pl(a);
  }
  return ym = !1, yT(E.receipt.words), $(), l;
}
async function Ot(t, e, a = {}) {
  await yt("live_move", { tickets: t, to: e, ...a }) && (E.picked.clear(), t.includes(E.open) ? cl() : $());
}
var Xu = async (t, e) => {
  try {
    await Il.post(e ? "resume" : "pause", t);
  } catch (a) {
    E.receipt = { words: a.message, bad: !0 };
  }
  Pl(xe), $();
}, P0 = () => Ut().running || [], mo = () => [...P0().map((t) => [t.id, t.tickets]), ...Ut().builds.map((t) => [t.id, t.tickets]), ["backlog", Ut().backlog]], Ha = () => [...P0(), ...Ut().builds], Vu = (t) => mo().find(([, e]) => e.some((a) => a.id === t))?.[0], Zu = (t) => mo().find(([e]) => e === t)?.[1] || [];
function ho(t, e) {
  let a = Vu(t), l = Zu(a), n = l.findIndex((o) => o.id === t), u = n + e;
  if (u < 0 || u >= l.length) return;
  let i = l[e < 0 ? u : u + 1]?.id;
  Ot([t], a, i ? { before: i } : {});
}
function Ns(t, e) {
  e ? E.picked.add(t) : E.picked.delete(t), $();
}

// screens/plan/parts.jsx
var $u = k(H(), 1);
function tn(t, e, a, l) {
  let n = a.filter(Boolean).map(([u, i, o]) => ({ label: u, "data-f": o, run: () => {
    i(), $();
  } }));
  return l ? /* @__PURE__ */ (0, $u.jsxs)(Mn, { label: e, items: n, className: "btn", "data-f": t, children: [
    l,
    /* @__PURE__ */ (0, $u.jsx)(Te, {})
  ] }) : /* @__PURE__ */ (0, $u.jsx)(Mn, { label: e, items: n, "data-f": t });
}
var xa = ({ into: t, name: e, f: a, rows: l, onWords: n, ...u }) => /* @__PURE__ */ (0, $u.jsx)(to, { rows: l, "data-f": a, value: t[e], onChange: (i) => {
  t[e] = i, n ? n() : $();
}, ...u }), zm = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as sl from "../live-rules.js";
var q = k(H(), 1), wT = (t) => (e) => {
  e.dataTransfer.setData("text/plain", `ticket:${t}`), e.dataTransfer.effectAllowed = "move";
}, _m = (t) => {
  let [e, a] = String(t.dataTransfer.getData("text/plain")).split(":");
  return e === "ticket" ? a : "";
}, t1 = (t) => t?.querySelectorAll(".grip").forEach((e) => e.setAttribute("draggable", "true")), Om = (t, e) => t.currentTarget.parentNode.classList[e ? "add" : "remove"]("drop-here"), e1 = (t) => ({ picked: E.picked.has(t.id), onPick: (e) => Ns(t.id, e), pickLabel: `Select ${t.title}` });
function a1({ t, list: e }) {
  let a = e === "backlog" ? null : Ut().builds.find((u) => u.id === e), l = [...Ha().map((u) => [u.name, () => Ot([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => Ot([t.id], "new"), `add:${t.id}:new`]], n = !a && !E.selecting && !t.minutes && (Ha().length ? tn(`add:${t.id}`, `Add ${t.title} to a build`, l, "Add to\u2026") : /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `start:${t.id}`, onClick: () => Ot([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, q.jsx)(
    Fe,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, q.jsx)(Ma, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [sl.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? sl.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && e1(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? Ns(t.id, !E.picked.has(t.id)) : Un(t.id);
      },
      draggable: !0,
      onDragStart: wT(t.id),
      onDragOver: (u) => {
        u.preventDefault(), Om(u, !0);
      },
      onDragLeave: (u) => Om(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), Om(u, !1);
        let i = _m(u);
        i && i !== t.id && Ot([i], e, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), ho(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var TT = { merged: /* @__PURE__ */ (0, q.jsx)(Ma, { state: "done" }), building: /* @__PURE__ */ (0, q.jsx)(al, {}), held: /* @__PURE__ */ (0, q.jsx)(ll, {}) };
function l1({ t, b: e }) {
  return /* @__PURE__ */ (0, q.jsx)(
    Fe,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, q.jsx)(Ma, { state: "paused" }) : TT[t.state] || /* @__PURE__ */ (0, q.jsx)(Ma, { state: "todo" }),
      why: [sl.state(t, e), sl.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && Un(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && e1(t),
      current: E.open === t.id,
      onOpen: () => Un(t.id)
    }
  );
}
var n1 = ({ t }) => !t.tried && /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `right:${t.id}`, onClick: () => yt("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `wrong:${t.id}`, onClick: () => yt("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), u1 = (t) => (e, a, l) => () => {
  E.edit = { ticket: t.id, mode: e, name: a, text: l, was: { title: t.title, text: t.text } }, $();
}, i1 = (t) => Object.entries(sl.LABELS).filter(([e]) => e !== t.type).map(([e, a]) => [`Label: ${a}`, () => yt("live_edit", { ticket: t.id, label: e }), `lb:${e}`]);
function ET(t, e, a) {
  let l = Zu(e), n = l.findIndex((f) => f.id === t.id), u = a ? l.slice(n).map((f) => f.id) : [], i = Ha().filter((f) => f.id !== e), o = a && Ut().builds.at(-1) === a, c = [
    ...i.map((f) => [f.name, () => Ot([t.id], f.id), `to:${f.id}`]),
    a && o && l.length > 1 && ["A follow-up build", () => Ot([t.id], "new", { after: e }), "tonext"],
    !a && ["A new build", () => Ot([t.id], "new"), "tonew"],
    a && ["Backlog", () => Ot([t.id], "backlog", { top: !0 }), "toback"]
  ], s = u1(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => Ot([t.id], e, { top: !0 }), "top"],
      n > 0 && ["Move up", () => ho(t.id, -1), "up"],
      n < l.length - 1 && ["Move down", () => ho(t.id, 1), "down"],
      ["Split in two", s("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      a && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => Ot(u, "new", { after: e }), "here"],
      ...i1(t),
      ["Drop", () => yt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `editw:${t.id}`, onClick: s("edit", t.title, t.text), children: "Edit" }),
      tn(`v:${t.id}`, `Move ${t.title}`, c, a ? "Move" : "Add to")
    ] })
  };
}
function zT(t, e) {
  let a = u1(t), l = t.held && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      l,
      /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, q.jsx)(n1, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
        l,
        /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => Xu({ task: t.task }, t.paused), "pause"],
        ["Edit words", a("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `stop:${t.id}`, onClick: () => yt("live_stop", { build: e.id, ticket: t.id }), children: `Stop and move to ${e.follow}` })
    };
  let n = [
    ...Ha().filter((o) => o.id !== e.id).map((o) => [o.name, () => Ot([t.id], o.id), `to:${o.id}`]),
    ["A follow-up build", () => Ot([t.id], "new", { after: e.id }), "tonext"],
    ["Backlog", () => Ot([t.id], "backlog", { top: !0 }), "toback"]
  ], u = e.tickets.findIndex((o) => o.id === t.id), i = e.tickets.slice(u).filter((o) => ["waiting", "new", "held"].includes(o.state)).map((o) => o.id);
  return {
    words: l,
    more: [
      ["Split in two", a("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => Ot(i, "new", { after: e.id }), "here"],
      ...i1(t),
      ["Drop", () => yt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `editw:${t.id}`, onClick: a("edit", t.title, t.text), children: "Edit" }),
      tn(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function Cm(t) {
  let e = Ut();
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
function o1({ found: t, project: e, talk: a }) {
  let { t: l, running: n, build: u, key: i, finished: o } = t, c = E.edit?.ticket === l.id, s = o ? { words: /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: sl.state({ ...l, state: "merged" }, o) }), more: [], acts: l.tried ? null : /* @__PURE__ */ (0, q.jsx)(n1, { t: l }) } : n ? zT(l, n) : ET(l, i, u);
  return /* @__PURE__ */ (0, q.jsx)(
    Ee,
    {
      title: l.title,
      onClose: cl,
      actions: !c && s.more.some(Boolean) ? tn(`m:${l.id}`, `More for ${l.title}`, s.more) : null,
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
        c ? /* @__PURE__ */ (0, q.jsx)(OT, { t: l }) : /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
          /* @__PURE__ */ (0, q.jsx)("p", { children: l.text || "No words yet." }),
          s.words
        ] })
      ] })
    }
  );
}
function OT({ t }) {
  let e = E.edit.mode === "split", a = E.edit;
  return /* @__PURE__ */ (0, q.jsxs)("form", { className: "lp-more", onSubmit: async (n) => {
    n.preventDefault();
    let u = a.name.trim(), i = a.text.trim();
    if (!u || e && !i) {
      E.receipt = { words: e ? "Both parts need a title." : "A ticket needs a title.", bad: !0 }, $();
      return;
    }
    let o = e ? null : { ...u !== a.was.title && { title: u }, ...i !== a.was.text.trim() && { text: i } };
    if (o && !Object.keys(o).length) {
      E.edit = null, $();
      return;
    }
    await yt(e ? "live_split" : "live_edit", { ticket: t.id, ...e ? { first: u, second: i } : o }) && (E.edit = null, $());
  }, children: [
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "First part" : "Title" }),
      /* @__PURE__ */ (0, q.jsx)(xa, { into: a, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, q.jsx)(xa, { into: a, name: "text", f: "edit:text", rows: e ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, q.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": "editok", variant: "go", type: "submit", children: e ? "Split" : "Save" }),
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, $();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var w = k(H(), 1);
function km({ tickets: t, list: e, none: a }) {
  return /* @__PURE__ */ (0, w.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      ref: t1,
      onDragOver: (l) => l.preventDefault(),
      onDragStart: (l) => {
        if (!l.target.classList?.contains("grip")) return;
        let n = l.target.closest("[data-row]");
        l.dataTransfer.setData("text/plain", `ticket:${n.dataset.row}`), l.dataTransfer.effectAllowed = "move", l.dataTransfer.setDragImage?.(n, 0, 0);
      },
      onDrop: (l) => {
        l.preventDefault();
        let n = _m(l), u = l.target.closest?.("[data-row]")?.dataset.row;
        n && n !== u && Ot([n], e, u ? { before: u } : {});
      },
      children: t.length ? t.map((l) => /* @__PURE__ */ (0, w.jsx)(a1, { t: l, list: e }, l.id)) : /* @__PURE__ */ (0, w.jsx)("li", { className: "muted", children: a })
    }
  );
}
var po = () => {
  E.panel = null, $();
}, f1 = (t) => /* @__PURE__ */ (0, w.jsx)(_, { "data-f": t, variant: "quiet", onClick: po, children: "Keep it as it is" }), r1 = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([e, a]) => /* @__PURE__ */ (0, w.jsx)(We, { radio: !0, name: "lp-to", "data-f": `to:${e}`, checked: E.panel.to === e, onChange: () => {
  E.panel.to = e, $();
}, children: a }, e));
function kT({ b: t }) {
  let e = E.panel, a = Dt.plural(t.tickets.length);
  return /* @__PURE__ */ (0, w.jsxs)(Pe, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `Nothing has merged. ${a} not started.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${a}, goes` }),
      r1("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await yt("live_cancel", { build: t.id, to: e.to }) && po();
      }, children: "Cancel the build" }),
      f1("keepit")
    ] })
  ] });
}
function AT({ b: t }) {
  let e = E.panel, a = (i) => t.tickets.filter((o) => o.state === i).length, l = a("merged"), n = a("building"), u = t.tickets.length - l - n;
  return /* @__PURE__ */ (0, w.jsxs)(Pe, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: l ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: [l ? `${Dt.plural(l)} merged, and stay merged.` : "Nothing has merged.", n ? `${Dt.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${Dt.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${Dt.plural(n + u)}, goes` }),
      r1(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await yt("live_finish", { build: t.id, to: e.to }) && po();
      }, children: l ? "Finish here" : "Cancel the build" }),
      f1("keepit")
    ] })
  ] });
}
function DT({ b: t }) {
  let e = E.edit;
  return /* @__PURE__ */ (0, w.jsxs)(Pe, { onSubmit: async (a) => {
    a.preventDefault(), await yt("live_rename", { build: t.id, name: e.name, outcome: e.outcome }) && (E.edit = null, $());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(xa, { into: e, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, w.jsx)(xa, { into: e, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, $();
      }, children: "Not now" })
    ] })
  ] });
}
function d1({ b: t }) {
  let e = Ut().backlog, a = t.review ? t.review.look : t.look;
  if (!e.length || a === "looking" || a === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, w.jsx)(gt, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, $();
  }, children: "+ Add from the backlog" }) });
  let l = E.picking.ids;
  return /* @__PURE__ */ (0, w.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, w.jsx)("ul", { children: e.map((n) => /* @__PURE__ */ (0, w.jsx)("li", { children: /* @__PURE__ */ (0, w.jsxs)(We, { "data-f": `p:${n.id}`, checked: l.has(n.id), onChange: (u) => {
      u ? l.add(n.id) : l.delete(n.id), $();
    }, children: [
      /* @__PURE__ */ (0, w.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, w.jsxs)("span", { className: "muted", children: [
        " ",
        Dt.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = e.filter((u) => l.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? Ot(n, t.id) : $();
      }, children: l.size ? `Add ${l.size}` : "Add" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, $();
      }, children: "Not now" })
    ] })
  ] });
}
function m1(t, e) {
  let a = !e && !Ut().running?.length, l = () => yt("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `start:${t.id}`, variant: a ? "needs" : void 0, onClick: () => yt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: l, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `plan:${t.id}`, variant: "needs", onClick: l, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `retry:${t.id}`, onClick: l, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", $(), zm(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function h1({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, w.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (e) => {
    e.preventDefault();
    let a = E.words.trim();
    if (!a) {
      zm(`reply:${t.id}`)?.focus();
      return;
    }
    await yt("live_answer", { build: t.id, words: a }) && (E.answering = null, E.words = "", $());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(xa, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var p1 = (t) => () => {
  let e = Gt.kept.design_sets.get(t.design.set);
  e && _T(e, t.design.key);
}, v1 = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], MT = (t, e) => /* @__PURE__ */ (0, w.jsx)(gt, { "data-f": e, onClick: () => {
  location.hash = s1(t);
}, children: "Open its chat" }), BT = "The design is being changed. This build waits for your sign-off.", g1 = (t) => t.redesign && /* @__PURE__ */ (0, w.jsxs)("p", { className: "muted", children: [
  BT,
  " ",
  MT(t.design_chat, `signat:${t.id}`)
] });
function y1({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let e = Ha().filter((a) => a.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, w.jsxs)(Pe, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: Dt.redesign(e) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `redo:${t.id}`, onClick: async () => {
        await yt("live_redesign", { build: t.id }) && po();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: po, children: "Keep the design" })
    ] })
  ] });
}
function RT({ b: t }) {
  if (!t.gone?.length) return null;
  let e = Dt.without(t), a = t.gone.length === 1 && Ut().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((o) => o.id === t.gone[0].id)), l = async (u) => {
    await yt("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, $());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, w.jsxs)(Pe, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(Je, {}),
      " ",
      e.asks
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: e.agreed }),
    t.without && /* @__PURE__ */ (0, w.jsxs)("p", { children: [
      /* @__PURE__ */ (0, w.jsx)("b", { children: "Recommended: change the outcome " }),
      `to \u201C${t.without.replace(/\.$/, "")}\u201D${a ? `, and build ${t.gone[0].title} next.` : "."}`
    ] }),
    n ? /* @__PURE__ */ (0, w.jsxs)("form", { onSubmit: (u) => {
      u.preventDefault(), l(n.outcome);
    }, children: [
      /* @__PURE__ */ (0, w.jsx)(xa, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, $();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? l(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, $());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `putback:${t.id}`, onClick: () => yt("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => c1(xe, Gt), children: "Talk about it" })
    ] })
  ] });
}
function UT({ b: t }) {
  if (!t.ask) return null;
  let e = t.tickets.filter((l) => l.state === "held"), a = Ut().builds[0];
  return /* @__PURE__ */ (0, w.jsxs)(Pe, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(Je, {}),
      " ",
      `${t.name} takes ${Dt.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `${Dt.plural(e.length)} more than you agreed to: ${e.map((l) => l.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => yt("live_keep", { build: t.id }), children: `Keep, about ${Dt.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `putnext:${t.id}`, onClick: () => Ot(e.map((l) => l.id), a ? a.id : "new", a ? { top: !0 } : { after: t.id }), children: a ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => c1(xe, Gt), children: "Talk about it" })
    ] })
  ] });
}
var HT = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, w.jsx)(Je, {});
function b1({ b: t, index: e }) {
  let a = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      !a && /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, w.jsx)(HT, { b: t }),
        " ",
        Dt.status(t, e, CT)
      ] }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, w.jsx)(gt, { "data-f": `design:${t.id}`, onClick: p1(t), children: "Design" }),
        !t.redesign && m1(t, e),
        tn(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          v1(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    a ? /* @__PURE__ */ (0, w.jsx)(DT, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Dt.reason(t) }),
    g1(t),
    /* @__PURE__ */ (0, w.jsx)(h1, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(y1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(kT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(km, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, w.jsx)(d1, { b: t })
  ] });
}
var Am = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: () => yt("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function S1({ b: t }) {
  let e = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, a = t.tickets.some((l) => l.state === "merged");
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsx)("span", { className: "lp-count", children: Dt.running(t) }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `restart:${t.id}`, onClick: () => yt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        Am(t) || ["question", "plan", "failed"].includes(e.look) && m1(e, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `pause:${t.id}`, onClick: () => Xu({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        tn(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => Xu({ stream: t.stream }, t.paused), `pause:${t.id}`],
          Gt.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = s1(Gt.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", p1(t), `open:${t.id}`],
          v1(t),
          [a ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    e.why && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Dt.reason(e) }),
    g1(t),
    /* @__PURE__ */ (0, w.jsx)(h1, { b: e }),
    /* @__PURE__ */ (0, w.jsx)(y1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(AT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(RT, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, w.jsx)(UT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((l) => /* @__PURE__ */ (0, w.jsx)(l1, { t: l, b: t }, l.id)) }),
    /* @__PURE__ */ (0, w.jsx)(d1, { b: t })
  ] });
}

// screens/plan/screen.jsx
var M = k(H(), 1);
function qT({ project: t }) {
  let e = (0, N1.useReducer)((l) => l + 1, 0)[1], a = wm(t);
  return /* @__PURE__ */ (0, M.jsxs)("form", { className: "lp-adder", onSubmit: async (l) => {
    l.preventDefault();
    let n = a.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await yt("live_add", { title: n, ...a.label && { label: a.label } }) && (Tm(t), $());
  }, children: [
    /* @__PURE__ */ (0, M.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, M.jsx)(xa, { into: a, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: e }),
      /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, M.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !a.title, children: Object.entries(en.LABELS).map(([l, n]) => /* @__PURE__ */ (0, M.jsx)(_, { "data-f": `new:${l}`, "aria-pressed": a.label === l, onClick: () => {
      a.label = a.label === l ? "" : l, $();
    }, children: n }, l)) })
  ] });
}
function LT() {
  let t = Ut()?.builds ? mo().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], e = t.map((n) => n.id), a = e.length ? Vu(e[0]) : "", l = !a || a === "backlog" ? [] : Zu(a).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, M.jsx)(lm, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "selnew", variant: "go", onClick: () => Ot(e, "new", a === "backlog" ? {} : { after: a }), children: a === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    Ha().filter((n) => e.some((u) => Vu(u) !== n.id)).map((n) => /* @__PURE__ */ (0, M.jsx)(_, { "data-f": `sel-to:${n.id}`, onClick: () => Ot(e, n.id), children: `To ${n.name}` }, n.id)),
    e.some((n) => Vu(n) !== "backlog") && /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "selback", onClick: () => Ot(e, "backlog", { top: !0 }), children: "To backlog" }),
    l.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "selallnew", onClick: () => {
      l.forEach((n) => E.picked.add(n.id)), $();
    }, children: `Select all ${l.length} new features` }),
    /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), $();
    }, children: "Clear" })
  ] }) });
}
function jT({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, M.jsx)("section", { className: "group", children: t.map((e) => /* @__PURE__ */ (0, M.jsxs)("div", { "data-build": e.id, children: [
    /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${e.id}`, "aria-expanded": E.shown === e.id, onClick: () => {
      E.shown = E.shown === e.id ? "" : e.id, $();
    }, children: `${e.name}, finished. ${e.note}` }),
    E.shown === e.id && /* @__PURE__ */ (0, M.jsx)("ul", { children: e.tickets.map((a) => /* @__PURE__ */ (0, M.jsx)(Fe, { id: a.id, name: a.title, "data-f": `t:${a.id}`, mark: /* @__PURE__ */ (0, M.jsx)(Ma, { state: "done" }), why: en.state({ ...a, state: "merged" }, e), tone: "muted", current: E.open === a.id, onOpen: () => Un(a.id) }, a.id)) })
  ] }, e.id)) }) : null;
}
function YT() {
  let t = Ut(), e = t.running || [], a = t.finished || [];
  return !t.builds.length && !e.length && !t.backlog.length && !t.dropped.length && !a.length ? /* @__PURE__ */ (0, M.jsx)(am, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    e.map((l) => /* @__PURE__ */ (0, M.jsx)(S1, { b: l }, `running-${l.id}`)),
    t.builds.map((l, n) => /* @__PURE__ */ (0, M.jsx)(b1, { b: l, index: n }, `build-${l.id}`)),
    /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, M.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, M.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "lp-count", children: `${en.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, M.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, M.jsx)(km, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, M.jsx)(jT, { done: a }, "finished"),
    t.dropped.length > 0 && /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", children: [
      /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": "dropped", "aria-expanded": E.dropped, onClick: () => {
        E.dropped = !E.dropped, $();
      }, children: `Dropped, ${t.dropped.length}` }),
      E.dropped && /* @__PURE__ */ (0, M.jsx)("ul", { children: t.dropped.map((l) => /* @__PURE__ */ (0, M.jsxs)("li", { className: "lp-dropped", children: [
        /* @__PURE__ */ (0, M.jsx)("span", { children: l.title }),
        /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": `back:${l.id}`, onClick: () => yt("live_put_back", { ticket: l.id }), children: "Put back" })
      ] }, l.id)) })
    ] }, "dropped")
  ] });
}
function GT() {
  let t = Ut(), e = en.waiting(t.builds, t.running || []);
  return e.length ? /* @__PURE__ */ (0, M.jsxs)(_, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % e.length, $(), document.getElementById("screens")?.querySelector(`[data-build="${e[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, M.jsx)(Je, {}),
    ` ${e.length} ${e.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function QT({ project: t, name: e, needs: a }) {
  if (!ul()) return /* @__PURE__ */ (0, M.jsx)("h1", { children: e });
  let l = [...Gt.kept.projects.values()].map((n) => ({
    label: n.name,
    href: Qu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: a(n.id) ? /* @__PURE__ */ (0, M.jsx)(Je, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, M.jsx)("h1", { children: /* @__PURE__ */ (0, M.jsxs)(Mn, { label: `Project: ${e}`, items: l, className: "lp-pick", "data-f": "pick", children: [
    e,
    /* @__PURE__ */ (0, M.jsx)(Te, {})
  ] }) });
}
function w1({ project: t, needs: e }) {
  let a = Gt.kept.projects.get(t)?.name || "", l = Ut(), n = E.receipt, u = !!l?.builds, i = () => xT(t, Gt), o = u && E.open ? Cm(E.open) : null;
  return u && E.open && !o && queueMicrotask(() => {
    E.open && Ut()?.builds && !Cm(E.open) && cl();
  }), /* @__PURE__ */ (0, M.jsxs)(
    fa,
    {
      name: `plan:${t}`,
      side: ta,
      bar: Vl,
      kind: "ticket",
      head: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        /* @__PURE__ */ (0, M.jsx)(QT, { project: t, name: a, needs: e }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "spacer" }),
        u && (l.builds.length > 0 || l.backlog.length > 0) && /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), $();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, M.jsx)(GT, {}),
        /* @__PURE__ */ (0, M.jsx)(_, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: ul() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (Gt.down || n) && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        Ra(Gt),
        n && /* @__PURE__ */ (0, M.jsxs)(ao, { action: n.press ? /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "undo", onClick: () => yt("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, M.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, M.jsx)("span", { children: n.words }),
          n.joined && Am(l?.running?.find((c) => c.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, M.jsx)(LT, {}),
      opened: o ? /* @__PURE__ */ (0, M.jsx)(o1, { found: o, project: a, talk: i }, o.t.id) : null,
      children: [
        l?.problem && /* @__PURE__ */ (0, M.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, M.jsxs)("span", { children: [
          l.problem,
          " ",
          /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "again", onClick: () => {
            Pl(t), $();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
          /* @__PURE__ */ (0, M.jsx)(qT, { project: t }),
          /* @__PURE__ */ (0, M.jsx)(YT, {})
        ] }) : !l && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/settings/screen.jsx
import * as Lm from "../alerts.js";
import * as j from "../settings.js";

// screens/settings/laptop.jsx
var z1 = k(Xt(), 1);
import * as La from "../alerts.js";
import * as lt from "../settings.js";
import * as vo from "../setup.js";

// screens/settings/parts.jsx
import * as kt from "../settings.js";
var et = k(H(), 1), Dm = (...t) => t.filter(Boolean).join(" "), ws = () => /* @__PURE__ */ (0, et.jsxs)("span", { className: "unsaved", children: [
  /* @__PURE__ */ (0, et.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }),
  "not saved"
] }), Hn = (t, e) => kt.edits.get(t)?.[e] != null, qa = (t, e) => Hn(t, e) && /* @__PURE__ */ (0, et.jsx)(ws, {});
function fl({ scope: t, field: e }) {
  let a = kt.ui.wrong[t]?.[e];
  return a ? /* @__PURE__ */ (0, et.jsx)("p", { className: "trouble", role: "alert", id: `why-${e}`, children: a }) : null;
}
var Ts = (t, e) => kt.ui.wrong[t]?.[e] ? { "aria-invalid": "true", "aria-describedby": `why-${e}` } : {}, pe = ({ title: t, id: e, children: a }) => /* @__PURE__ */ (0, et.jsxs)("section", { className: "lp-part", id: e, children: [
  t && /* @__PURE__ */ (0, et.jsx)("h3", { children: t }),
  a
] }), Qt = ({ children: t }) => /* @__PURE__ */ (0, et.jsx)("p", { className: "hint", children: t }), Es = ({ f: t, id: e, title: a, open: l, unsaved: n }) => /* @__PURE__ */ (0, et.jsx)("h3", { children: /* @__PURE__ */ (0, et.jsxs)("button", { type: "button", className: "fold-head", "data-f": t, "aria-expanded": l, onClick: () => kt.fold(e, l), children: [
  a,
  n && /* @__PURE__ */ (0, et.jsx)(ws, {}),
  /* @__PURE__ */ (0, et.jsx)(Te, {})
] }) }), XT = (t) => Array.isArray(t) ? t.map((e, a) => e.code ? /* @__PURE__ */ (0, et.jsx)("code", { children: e.code }, a) : e) : t, zs = ({ field: t, about: e }) => e ? /* @__PURE__ */ (0, et.jsx)("p", { className: "hint", id: `hint-${t}`, children: XT(e) }) : null;
function Mm({ context: t, scope: e, field: a, short: l, ...n }) {
  let u = Dm(kt.HINTS[a] && `hint-${a}`, kt.ui.wrong[e]?.[a] && `why-${a}`);
  return /* @__PURE__ */ (0, et.jsx)(
    "input",
    {
      type: "text",
      className: Dm("field", l && "short"),
      autoComplete: "off",
      spellCheck: !1,
      "data-f": `${e}${a}`,
      placeholder: kt.HINTS[a]?.[1],
      ...Ts(e, a),
      ...n,
      "aria-describedby": u || void 0,
      value: kt.valueOf(e, a) ?? "",
      onChange: (i) => kt.change(e, a, i.target.value),
      onKeyDown: (i) => {
        i.key === "Enter" && !t.down && (i.preventDefault(), kt.enter(e, a));
      }
    }
  );
}
function Ku({ context: t, scope: e, field: a, label: l, about: n = kt.HINTS[a]?.[0], ...u }) {
  return /* @__PURE__ */ (0, et.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, et.jsxs)("label", { children: [
      /* @__PURE__ */ (0, et.jsxs)("span", { className: "label", children: [
        l,
        qa(e, a)
      ] }),
      /* @__PURE__ */ (0, et.jsx)(Mm, { context: t, scope: e, field: a, ...u })
    ] }),
    /* @__PURE__ */ (0, et.jsx)(fl, { scope: e, field: a }),
    /* @__PURE__ */ (0, et.jsx)(zs, { field: a, about: n })
  ] });
}
function rl({ scope: t, field: e, label: a, options: l, about: n, now: u = kt.valueOf(t, e), pick: i = (o) => kt.change(t, e, o) }) {
  return /* @__PURE__ */ (0, et.jsxs)("fieldset", { className: "set", ...Ts(t, e), children: [
    /* @__PURE__ */ (0, et.jsxs)("legend", { className: "label", children: [
      a,
      qa(t, e)
    ] }),
    /* @__PURE__ */ (0, et.jsx)("div", { className: "segmented", children: l.map(([o, c, s]) => /* @__PURE__ */ (0, et.jsxs)("label", { children: [
      /* @__PURE__ */ (0, et.jsx)("input", { type: "radio", name: `${t}${e}`, value: o, checked: o === u, disabled: !!s, "data-f": `${t}${e}${o}`, onChange: () => i(o) }),
      /* @__PURE__ */ (0, et.jsx)("span", { children: c })
    ] }, o)) }),
    /* @__PURE__ */ (0, et.jsx)(fl, { scope: t, field: e }),
    [n].flat().filter(Boolean).map((o) => /* @__PURE__ */ (0, et.jsx)(Qt, { children: o }, o))
  ] });
}
function Os({ scope: t, field: e, options: a, className: l, ...n }) {
  return /* @__PURE__ */ (0, et.jsx)("select", { className: Dm("field", l), "data-f": `${t}${e}`, ...Ts(t, e), ...n, value: kt.valueOf(t, e) ?? "", onChange: (u) => kt.change(t, e, u.target.value), children: a.map(([u, i]) => /* @__PURE__ */ (0, et.jsx)("option", { value: u, children: i }, u)) });
}
function _s({ scope: t, field: e, label: a, about: l, off: n = !1 }) {
  let u = kt.valueOf(t, e) === "yes" && !n;
  return /* @__PURE__ */ (0, et.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, et.jsxs)(We, { checked: u, disabled: n, "data-f": `${t}${e}`, hint: l, ...Ts(t, e), onChange: () => kt.change(t, e, u ? "no" : "yes"), children: [
      a,
      qa(t, e)
    ] }),
    /* @__PURE__ */ (0, et.jsx)(fl, { scope: t, field: e })
  ] });
}

// screens/settings/laptop.jsx
var C = k(H(), 1), { LAPTOP: bt, WORK: T1, USUAL: VT } = lt;
function ZT() {
  let { mode: t } = globalThis;
  return /* @__PURE__ */ (0, C.jsx)(pe, { title: "How ae looks", children: /* @__PURE__ */ (0, C.jsx)(
    rl,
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
function $T() {
  let { on: t, shut: e, how: a, why: l, still: n, example: u, kinds: i } = La.shownNow();
  return /* @__PURE__ */ (0, C.jsxs)(pe, { title: "Alerts", children: [
    /* @__PURE__ */ (0, C.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, C.jsx)("p", { className: "label", children: t ? "Alerts are on" : e ? /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
        /* @__PURE__ */ (0, C.jsx)("span", { className: "words-bad", children: "! " }),
        "Alerts are blocked"
      ] }) : "Alerts are off" }),
      /* @__PURE__ */ (0, C.jsx)(Qt, { children: l }),
      e && a === "denied" ? /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
        /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "alertscheck", onClick: La.check, children: "Check again" }),
        n && /* @__PURE__ */ (0, C.jsx)("p", { className: "hint", role: "status", children: "Checked just now: this browser still blocks them." })
      ] }) : a !== "none" && (t ? /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "alertsoff", onClick: La.turnOff, children: "Turn them off" }) : /* @__PURE__ */ (0, C.jsx)(_, { variant: "go", "data-f": "alertson", onClick: La.turnOn, children: "Turn them on" })),
      u && /* @__PURE__ */ (0, C.jsxs)("div", { className: "note-box", role: "status", children: [
        /* @__PURE__ */ (0, C.jsx)("small", { children: "How one looks, from your computer:" }),
        /* @__PURE__ */ (0, C.jsx)("b", { children: "Alerts are on" }),
        /* @__PURE__ */ (0, C.jsx)("span", { children: "This is how one looks." })
      ] })
    ] }),
    t && /* @__PURE__ */ (0, C.jsxs)("fieldset", { className: "set", children: [
      /* @__PURE__ */ (0, C.jsx)("legend", { className: "label", children: "Tell me when" }),
      i.map(({ id: o, name: c, about: s, checked: f }) => /* @__PURE__ */ (0, C.jsx)(We, { checked: f, "data-f": `alert${o}`, hint: s, onChange: () => La.flip(o), children: c }, o)),
      /* @__PURE__ */ (0, C.jsx)(Qt, { children: "Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb." })
    ] }),
    /* @__PURE__ */ (0, C.jsx)(Qt, { children: "Saved at once, for this browser only." })
  ] });
}
var KT = () => /* @__PURE__ */ (0, C.jsxs)("div", { className: "note-box", children: [
  /* @__PURE__ */ (0, C.jsxs)("p", { children: [
    /* @__PURE__ */ (0, C.jsx)("b", { children: vo.CANT.title }),
    vo.CANT.what
  ] }),
  /* @__PURE__ */ (0, C.jsxs)("details", { children: [
    /* @__PURE__ */ (0, C.jsx)("summary", { children: vo.CANT.how }),
    /* @__PURE__ */ (0, C.jsx)("ol", { className: "numbered", children: vo.CANT.steps.map((t) => /* @__PURE__ */ (0, C.jsx)("li", { children: t }, t)) })
  ] })
] });
function O1({ context: t }) {
  let { most: e, folder_note: a, screens_note: l } = lt.told.get(bt);
  return /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)(ZT, {}),
    /* @__PURE__ */ (0, C.jsx)($T, {}),
    /* @__PURE__ */ (0, C.jsxs)(pe, { title: "This laptop", children: [
      /* @__PURE__ */ (0, C.jsx)(Ku, { context: t, scope: bt, field: "agents_at_once", label: "Agents at once", about: `Over all projects. ${e} at most.`, inputMode: "numeric", short: !0 }),
      /* @__PURE__ */ (0, C.jsx)(Ku, { context: t, scope: bt, field: "projects_folder", label: "Projects folder", about: `Where your repos are. A whole path, or one starting with ~.${a ? ` ${a}` : ""}` }),
      l && /* @__PURE__ */ (0, C.jsx)(KT, {})
    ] })
  ] });
}
function JT() {
  let t = !lt.toolOf("codex")?.there, e = t ? "claude,codex" : lt.valueOf(bt, "reviewers"), a = lt.valueOf(bt, "review_out"), [l, n] = e.split(",").map(lt.labelOf);
  return /* @__PURE__ */ (0, C.jsxs)(pe, { title: "Reviews", children: [
    /* @__PURE__ */ (0, C.jsx)(rl, { scope: bt, field: "reviewers", label: "Reviews by", now: e, options: [["codex,claude", t ? "Codex (not on this laptop)" : lt.labelOf("codex"), t], ["claude,codex", lt.labelOf("claude")]] }),
    /* @__PURE__ */ (0, C.jsx)(
      rl,
      {
        scope: bt,
        field: "review_out",
        label: "When the reviewer is out of usage",
        options: [["next", "Use the next one", t], ["wait", "Wait for it", t]],
        about: t ? "Only Claude Code is here, so there is no one to wait for." : a === "wait" ? `Reviews wait for ${l}, then go on by themselves.` : `${n} reviews instead. Risky work waits for ${l}.`
      }
    )
  ] });
}
function E1(t, e, a, l) {
  let n = `${t.name}.${e}.${a}`, u = e === "reviews" ? "by level" : VT[t.name]?.[e]?.[a] || "its own", i = [.../* @__PURE__ */ new Set([...t[`${a}s`], lt.told.get(bt).values[n]])];
  return /* @__PURE__ */ (0, C.jsx)(
    Os,
    {
      scope: bt,
      field: n,
      options: i.map((o) => [o, o === "auto" ? `auto (${u})` : o]),
      "aria-label": `${t.label}, ${l}, ${a}`,
      className: Hn(bt, n) ? "edited" : ""
    }
  );
}
function WT() {
  return lt.told.get(bt).tools.filter((t) => t.there || t.name !== "codex").map((t) => {
    let e = T1.some(([a]) => (/* @__PURE__ */ new Set([...t.models, lt.told.get(bt).values[`${t.name}.${a}.model`]])).size > 1);
    return /* @__PURE__ */ (0, C.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, C.jsx)("h4", { className: "label", children: `${t.label}${t.there ? "" : " (not on this laptop)"}` }),
      /* @__PURE__ */ (0, C.jsxs)("div", { className: "matrix", children: [
        /* @__PURE__ */ (0, C.jsx)("span", { className: "col-head" }),
        /* @__PURE__ */ (0, C.jsx)("span", { className: "col-head", children: e && "model" }),
        /* @__PURE__ */ (0, C.jsx)("span", { className: "col-head", children: "effort" }),
        T1.map(([a, l, n]) => /* @__PURE__ */ (0, C.jsxs)(z1.Fragment, { children: [
          /* @__PURE__ */ (0, C.jsxs)("span", { className: "label", children: [
            l,
            qa(bt, `${t.name}.${a}.model`) || qa(bt, `${t.name}.${a}.effort`)
          ] }),
          e ? E1(t, a, "model", l) : /* @__PURE__ */ (0, C.jsx)("span", { className: "none" }),
          E1(t, a, "effort", l),
          ["model", "effort"].map((u) => lt.ui.wrong[bt]?.[`${t.name}.${a}.${u}`] && /* @__PURE__ */ (0, C.jsx)("div", { className: "under", children: /* @__PURE__ */ (0, C.jsx)(fl, { scope: bt, field: `${t.name}.${a}.${u}` }) }, u)),
          t.name === "claude" && /* @__PURE__ */ (0, C.jsx)("p", { className: "hint under", children: n })
        ] }, a))
      ] }),
      !e && /* @__PURE__ */ (0, C.jsx)(Qt, { children: `ae can't list ${t.label}'s models, so it picks its own.` })
    ] }, t.name);
  });
}
function FT() {
  return /* @__PURE__ */ (0, C.jsx)(pe, { title: "Models and effort", children: lt.chosenThemselves() ? /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)(WT, {}),
    /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "bylevel", onClick: lt.byLevel, children: "Go back to by level" })
  ] }) : /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)("p", { children: "ae picks them by the level of each ticket. Risky work gets the stronger model and more effort." }),
    /* @__PURE__ */ (0, C.jsx)(_, { "data-f": "choosemodels", onClick: lt.chooseMyself, children: "Choose them myself" })
  ] }) });
}
function IT() {
  let t = lt.told.get(bt).tools.map((l) => [l, `${l.name}.permissions`]).filter(([, l]) => lt.told.get(bt).values[l] !== void 0);
  if (!t.length) return null;
  let e = t.some(([, l]) => Hn(bt, l)), a = lt.unfolded.has(bt) || e || t.some(([, l]) => lt.ui.wrong[bt]?.[l]);
  return /* @__PURE__ */ (0, C.jsxs)(pe, { children: [
    /* @__PURE__ */ (0, C.jsx)(Es, { f: "terminal", id: bt, title: "Only for agents in a terminal", open: a, unsaved: e }),
    !a && /* @__PURE__ */ (0, C.jsx)(Qt, { children: `${t.map(([l]) => l.label).join(" and ")}'s permissions.` }),
    a && /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
      /* @__PURE__ */ (0, C.jsx)(Qt, { children: "No agent of this app goes by these." }),
      t.map(([l, n]) => /* @__PURE__ */ (0, C.jsx)(
        rl,
        {
          scope: bt,
          field: n,
          label: `${l.label}: permissions`,
          options: [["ask", "ask me"], ["auto", "auto"]],
          about: lt.valueOf(bt, n) === "auto" ? "It decides what is safe, and asks about the rest." : "It asks before it changes files or runs commands."
        },
        n
      ))
    ] })
  ] });
}
function _1() {
  let t = lt.valueOf(bt, "tool");
  return /* @__PURE__ */ (0, C.jsxs)(C.Fragment, { children: [
    /* @__PURE__ */ (0, C.jsx)(JT, {}),
    /* @__PURE__ */ (0, C.jsx)(FT, {}),
    /* @__PURE__ */ (0, C.jsx)(pe, { title: "Leads", children: /* @__PURE__ */ (0, C.jsx)(
      rl,
      {
        scope: bt,
        field: "tool",
        label: "The leads' AI tool",
        options: lt.told.get(bt).tools.map((e) => [e.name, `${e.label}${e.there ? "" : " (not on this laptop)"}`, !e.there && e.name !== t]),
        about: ["Leads and builders run on it.", !lt.toolOf(t)?.there && lt.toolOf(t)?.install]
      }
    ) }),
    /* @__PURE__ */ (0, C.jsx)(IT, {})
  ] });
}

// screens/settings/phone.jsx
import { when as PT } from "../../kit.js";
import * as dl from "../phone-settings.js";
var X = k(H(), 1), Cs = (t, e, a, l, n, u) => /* @__PURE__ */ (0, X.jsx)(_, { variant: l, "data-f": e, disabled: !!dl.ui.busy || t.down, onClick: () => dl.press(a, u), children: n }), go = (t) => /* @__PURE__ */ (0, X.jsx)("p", { className: "muted", children: t });
function Bm(t) {
  let [e, ...a] = t.split(/(?<=\.) +/), l = a.length > 1 && a.pop();
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("p", { className: "trouble", role: "alert", children: [
      /* @__PURE__ */ (0, X.jsx)("b", { children: e }),
      a.length > 0 && ` ${a.join(" ")}`
    ] }),
    l && /* @__PURE__ */ (0, X.jsx)("p", { children: l })
  ] });
}
function t2({ context: t }) {
  let { said: e, busy: a, failed: l } = dl.ui, n = l || e.problem, u = (i) => Cs(t, "phonesetup", "phone_setup", "go", a === "phone_setup" ? "Setting up\u2026" : i);
  return n ? /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    Bm(n),
    u("Try again")
  ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)("p", { children: "Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet." }),
    /* @__PURE__ */ (0, X.jsx)("p", { children: "This runs, once:" }),
    /* @__PURE__ */ (0, X.jsx)("pre", { children: e.command }),
    go("It's never opened to the internet: ae doesn't use Funnel."),
    u("Set it up")
  ] });
}
function e2({ rows: t }) {
  let e = t.length + 8, a = t.flatMap((l, n) => [...l].map((u, i) => u === "1" ? `M${i} ${n}h1v1h-1z` : "")).join("");
  return /* @__PURE__ */ (0, X.jsxs)("svg", { className: "qr", viewBox: `-4 -4 ${e} ${e}`, role: "img", "aria-label": "A code for the phone's camera", shapeRendering: "crispEdges", children: [
    /* @__PURE__ */ (0, X.jsx)("rect", { x: "-4", y: "-4", width: e, height: e, fill: "#fff" }),
    /* @__PURE__ */ (0, X.jsx)("path", { fill: "#000", d: a })
  ] });
}
function a2({ context: t }) {
  let { code: e, address: a } = dl.ui.said;
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)("p", { children: "Scan this with the phone's camera." }),
    /* @__PURE__ */ (0, X.jsx)(e2, { rows: e.qr }),
    /* @__PURE__ */ (0, X.jsxs)("p", { className: "muted", children: [
      "Or open ",
      /* @__PURE__ */ (0, X.jsx)("b", { children: a }),
      " on your phone and type"
    ] }),
    /* @__PURE__ */ (0, X.jsx)("p", { className: "codebig", children: e.code }),
    go("It works once, for 5 minutes."),
    Cs(t, "phonecancel", "phone_cancel", "quiet", "Cancel")
  ] });
}
var l2 = (t) => new Date(t).toDateString() === (/* @__PURE__ */ new Date()).toDateString(), n2 = (t) => l2(t) ? "Paired today." : `Paired ${new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long" })}.`;
function Rm(t) {
  let e = dl.ui.said.phones;
  return e.length > 0 && /* @__PURE__ */ (0, X.jsx)("ul", { className: "holdings", children: e.map((a) => /* @__PURE__ */ (0, X.jsxs)("li", { children: [
    /* @__PURE__ */ (0, X.jsxs)("span", { children: [
      /* @__PURE__ */ (0, X.jsx)("b", { children: a.name }),
      " ",
      /* @__PURE__ */ (0, X.jsxs)("span", { className: "muted", children: [
        n2(a.paired),
        " ",
        a.here ? "Here now." : `Last here at ${PT(a.seen)}.`
      ] })
    ] }),
    Cs(t, `phoneremove${a.id}`, "phone_remove", void 0, "Remove", { id: a.id })
  ] }, a.id)) });
}
function u2({ context: t }) {
  let { said: e, failed: a, removed: l } = dl.ui, n = e.phones.length > 0, u = (i, o) => Cs(t, "phonepair", "phone_pair", i, o);
  return e.ran_out ? /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    Rm(t),
    a && Bm(a),
    /* @__PURE__ */ (0, X.jsx)("p", { children: "That code wasn't used in 5 minutes, so it no longer works." }),
    u("go", "Show a new code")
  ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    Rm(t) || /* @__PURE__ */ (0, X.jsx)("p", { children: l ? "The phone was removed. It shows nothing of your work any more." : "No phone is paired." }),
    a && Bm(a),
    u(n ? void 0 : "go", n ? "Pair another phone" : "Pair a phone"),
    go("A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here."),
    go("Your Mac does the work, so it has to be awake.")
  ] });
}
function C1({ context: t }) {
  let { said: e } = dl.ui;
  return e ? /* @__PURE__ */ (0, X.jsx)("div", { className: "lp-phone", children: e.code ? /* @__PURE__ */ (0, X.jsx)(a2, { context: t }) : e.ready ? /* @__PURE__ */ (0, X.jsx)(u2, { context: t }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)(t2, { context: t }),
    Rm(t)
  ] }) }) : /* @__PURE__ */ (0, X.jsx)("div", { className: "lp-phone", children: go("Looking at Tailscale.") });
}

// screens/settings/project.jsx
var ks = k(Xt(), 1);
import * as B1 from "../../api.js";
import * as R1 from "../health.js";
import { homeless as i2, when as o2 } from "../../kit.js";
import * as U1 from "../now-rules.js";
import * as L from "../settings.js";
import { seeing as c2, tried as s2 } from "../../rules.js";
import * as qn from "../setup.js";
import * as Et from "../work-settings.js";
var g = k(H(), 1), k1 = "what you said yes to. To change them, tell the lead.", ea = { main: "Main branch", check_command: "Checked with", page_command: "Starts the app", page_address: "Answers at", page_files: "The browser gets", page_setup: "Fetches what it needs", page_data: "Which files are your data", page_listen: "How its command takes the address and port", tickets_repo: "The repo for its tickets" };
function f2({ context: t, id: e, name: a, ask: l, asked: n }) {
  let { ui: u } = Et, i = Et.onIn(e), o = Et.terminal(e), c = o.length === 1, s = t.down || u.going, f = Et.atWork(e), p = (d, h) => u.failed?.id === e && u.failed.part === d && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `${h} ${u.failed.why}` });
  return /* @__PURE__ */ (0, g.jsxs)(pe, { title: "Work", id: "at-work", children: [
    i ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on. " }),
        "Agents build here what you approve."
      ] }),
      u.asking === e ? /* @__PURE__ */ (0, g.jsxs)(Pe, { label: "Switch work off?", children: [
        /* @__PURE__ */ (0, g.jsxs)("p", { children: [
          /* @__PURE__ */ (0, g.jsx)("b", { children: `Switch work off in ${a}? ` }),
          f > 0 && `${f === 1 ? "The builder that's at work is" : `The ${f} at work are`} stopped. `,
          "Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again."
        ] }),
        /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "nevermind", onClick: Et.shut, children: "Never mind" }),
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoffsure", disabled: s, onClick: () => Et.switchOff(e), children: "Switch it off" })
        ] })
      ] }) : /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoff", disabled: s, onClick: () => Et.ask(e), children: "Switch work off" }),
      p("work", "Not switched off."),
      o.length > 0 && /* @__PURE__ */ (0, g.jsx)(Qt, { children: `${Et.names(o)} may still be open in a terminal. ae can't see what ${c ? "it does" : "they do"} there, or stop ${c ? "it" : "them"}: let ${c ? "it" : "them"} finish, or close ${c ? "it" : "them"}.` })
    ] }) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is off. " }),
        "You can talk to the lead, and nothing is built here."
      ] }),
      !n && /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "asklead", disabled: s || !l, onClick: () => Et.askLead(l), children: "Have the lead ask me" })
    ] }),
    /* @__PURE__ */ (0, g.jsxs)("div", { children: [
      /* @__PURE__ */ (0, g.jsxs)(gt, { muted: !0, "data-f": "holds", "aria-expanded": u.holds, onClick: Et.holds, children: [
        "What holds an agent, and what doesn't",
        /* @__PURE__ */ (0, g.jsx)(Te, {})
      ] }),
      u.holds && /* @__PURE__ */ (0, g.jsx)("ul", { className: "bullets", children: Et.held(e).map((d) => /* @__PURE__ */ (0, g.jsx)("li", { children: d }, d)) })
    ] })
  ] });
}
function r2({ context: t, id: e }) {
  let { ui: a } = Et, l = Et.foldersIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(pe, { title: "Folders the lead may read", children: [
    l.length ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(Qt, { children: "Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut." }),
      /* @__PURE__ */ (0, g.jsx)("ul", { className: "holdings", children: l.map((n, u) => /* @__PURE__ */ (0, g.jsxs)("li", { children: [
        /* @__PURE__ */ (0, g.jsx)("code", { children: i2(n) }),
        /* @__PURE__ */ (0, g.jsx)(_, { "data-f": `take${u}`, disabled: t.down || a.going, onClick: () => Et.takeBack(e, n, u), children: "Take it back" })
      ] }, n)) })
    ] }) : /* @__PURE__ */ (0, g.jsx)(Qt, { children: "None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here." }),
    a.failed?.id === e && a.failed.part === "folders" && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `Not taken back. ${a.failed.why}` }),
    a.took?.id === e && !l.includes(a.took.folder) && /* @__PURE__ */ (0, g.jsx)("p", { className: "hint folderhead", tabIndex: -1, role: "status", children: "Taken back. The lead asks again from its next look on. What it has read stays in its conversation." })
  ] });
}
var yo = (t) => /* @__PURE__ */ (0, g.jsx)("code", { children: t });
function Um(t, e, a, l, n) {
  let u = ea[a], i = `${e}|${a}`, o = L.told.get(e).values[a] ?? "", c = L.ui.editing === i || !!L.ui.wrong[e]?.[a] || Hn(e, a), s = l ?? o, p = l != null && o !== l && (o || a === "check_command") && ["main", "check_command"].includes(a) && (a === "check_command" ? /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved here: ",
    o ? yo(o) : "nothing",
    ". Used when work is next switched on, if the lead names no check. To change it now, have the lead look again."
  ] }) : /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved for next time: ",
    yo(o),
    ". It counts once you switch work off and on again, unless the lead names another."
  ] }));
  if (c) {
    let d = L.valueOf(e, a);
    return /* @__PURE__ */ (0, g.jsxs)(ks.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
      /* @__PURE__ */ (0, g.jsx)("dd", { children: /* @__PURE__ */ (0, g.jsxs)("div", { className: "edit", "data-key": i, children: [
        l != null && s !== d && /* @__PURE__ */ (0, g.jsxs)("small", { children: [
          "Now: ",
          s ? yo(s) : "nothing"
        ] }),
        a === "main" ? /* @__PURE__ */ (0, g.jsx)(xm, { id: e }) : /* @__PURE__ */ (0, g.jsx)(Mm, { context: t, scope: e, field: a, "aria-label": u }),
        /* @__PURE__ */ (0, g.jsx)(fl, { scope: e, field: a }),
        /* @__PURE__ */ (0, g.jsx)(zs, { field: a, about: L.HINTS[a][0] }),
        qa(e, a),
        /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": `cancel${i}`, onClick: () => L.cancel(e, a), children: "Cancel" })
      ] }) })
    ] }, a);
  }
  return /* @__PURE__ */ (0, g.jsxs)(ks.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
    /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
      /* @__PURE__ */ (0, g.jsxs)("div", { className: "value", children: [
        s ? yo(s) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
        /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": `change${i}`, "aria-label": `Change: ${u}`, onClick: () => L.opens(e, a), children: "Change" })
      ] }),
      n,
      p
    ] })
  ] }, a);
}
var xn = (t, e, a) => /* @__PURE__ */ (0, g.jsxs)(ks.Fragment, { children: [
  /* @__PURE__ */ (0, g.jsx)("dt", { children: t }),
  /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
    e ? yo(e) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
    a
  ] })
] }, t);
function xm({ id: t }) {
  let e = L.told.get(t), a = ["hint-main", L.ui.wrong[t]?.main && "why-main"].filter(Boolean).join(" ");
  return /* @__PURE__ */ (0, g.jsx)(Os, { scope: t, field: "main", options: (e.branches.length ? e.branches : [e.values.main]).map((l) => [l, l]), "aria-label": ea.main, "aria-describedby": a });
}
function d2({ context: t, see: e }) {
  let a = qn.pictureUrl(e, t.draw);
  return a ? /* @__PURE__ */ (0, g.jsx)("figure", { className: "shot small-shot", children: /* @__PURE__ */ (0, g.jsx)("img", { src: a, width: e.width, height: e.height, alt: "Picture of the app" }) }) : /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: qn.noPicture(a) });
}
function m2(t, e) {
  let a = L.told.get(e), l = L.onIn(e), n = l || L.lastYes(e), u = L.askedOf(e), i = L.leadOf(e, n), o = { tell: t.tell }, c = () => qn.tell(o, i, "Please look at how the project is set up again."), s = (U, B, A, ft) => /* @__PURE__ */ (0, g.jsx)(_, { "data-f": U, variant: A, disabled: t.down || !i, onClick: B, children: ft }), f = (U, B) => s("openchat", () => {
    location.hash = U1.talk(u?.conversation || n.outcome.see?.planning || n.conversation);
  }, B, U);
  if (u) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      "The lead has found how. ",
      /* @__PURE__ */ (0, g.jsx)("b", { children: "It waits for your yes." })
    ] }),
    f("Read and answer", "needs")
  ] });
  if (!n) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once." }),
    s("setup", () => qn.tell(o, i, "I'd like to set this project up. Look up how it's run and checked, and ask me."), void 0, "Set it up now")
  ] });
  let { about: p, outcome: d } = n, h = c2(n), b = s2(n), T = d.see || {}, R = l && p.page_command && /* @__PURE__ */ (0, g.jsx)(Qt, { children: `Its app's command, address, files and fetch command are ${k1}` });
  if (l && L.trying(n)) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "ae is trying it now." }),
    R,
    f("See how it goes")
  ] });
  if (l && h === "failed") return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "! Agents can't see this app. " }),
      T.why,
      " Planning here waits."
    ] }),
    R,
    /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
      f("See what to do", "go"),
      s("tryagain", () => t.tell(() => B1.post("retry", { decision: n.id, part: "try" })), void 0, "Try again")
    ] })
  ] });
  let m = { passed: "Passed", failed: "Didn't pass when ae tried it", anyway: "Didn't pass, and you said to go on" }[b], r = p.own?.length > 0 && /* @__PURE__ */ (0, g.jsx)("small", { children: `${p.own.join(", ")} is your own data.` }), v = !a.why_not, y = v && L.valueOf(e, "stays") === "yes" && !a.gone, O = () => p.page_command ? l || !v ? [
    xn(ea.page_command, p.page_command),
    xn(ea.page_address, p.page_address),
    xn(ea.page_files, p.page_files, r),
    xn(ea.page_setup, p.page_setup, l && /* @__PURE__ */ (0, g.jsx)("small", { children: `These four are ${k1}` }))
  ] : L.APP.map((U) => Um(t, e, U, null)) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: "The app" }),
    /* @__PURE__ */ (0, g.jsx)("dd", { children: a.values?.page_command ? "Run as set under More settings." : "No screen yet. ae asks when the first one appears." })
  ] });
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    v && /* @__PURE__ */ (0, g.jsx)(Qt, { children: l ? "Work is on: ae goes by what you said yes to." : "Work is off, so no yes counts. Lines with Change are what's saved here, and the others are from your last yes." }),
    /* @__PURE__ */ (0, g.jsxs)("dl", { className: "pairs", children: [
      y ? Um(t, e, "main", l ? p.into : null) : xn(ea.main, p.into),
      p.setup && xn("Gets a copy ready", p.setup),
      v ? Um(t, e, "check_command", l ? p.checks : null, l && p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })) : xn(ea.check_command, p.checks, p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })),
      O()
    ] }),
    h === "cant" ? /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "No agent can look at it on this laptop. " }),
      "Planning goes on."
    ] }) : h === "passed" && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(d2, { context: t, see: T }),
      /* @__PURE__ */ (0, g.jsx)(Qt, { children: `Seen ${o2(T.at)}. ae looks again each time planning starts.` })
    ] }),
    /* @__PURE__ */ (0, g.jsx)("div", { children: s("lookagain", c, void 0, "Have the lead look again") })
  ] });
}
function h2({ context: t, id: e }) {
  let a = L.told.get(e), l = L.moreFields(e), n = L.onIn(e) || L.lastYes(e), u = L.valueOf(e, "stays") === "yes", i = l.some((f) => Hn(e, f)), o = L.unfolded.has(e) || i || l.some((f) => L.ui.wrong[e]?.[f]), c = l.includes("check_command") ? "Its check command, how its app is run, and what's only for a terminal." : l.includes("page_command") ? "How its app is run, and what's only for a terminal." : "Pictures for a walkthrough, and what's only for a terminal.", s = (f) => /* @__PURE__ */ (0, g.jsx)(Ku, { context: t, scope: e, field: f, label: ea[f] }, f);
  return /* @__PURE__ */ (0, g.jsxs)(pe, { id: "at-more", children: [
    /* @__PURE__ */ (0, g.jsx)(Es, { f: `${e}more`, id: e, title: "More settings", open: o, unsaved: i }),
    !o && /* @__PURE__ */ (0, g.jsx)(Qt, { children: c }),
    o && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      l.includes("main") && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            ea.main,
            qa(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(xm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(fl, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(zs, { field: "main", about: L.HINTS.main[0] })
      ] }),
      l.includes("check_command") && s("check_command"),
      l.includes("page_command") && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        /* @__PURE__ */ (0, g.jsx)("h4", { children: "How its app is run" }),
        /* @__PURE__ */ (0, g.jsx)(Qt, { children: "Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these." }),
        L.APP.map(s)
      ] }),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "For a walkthrough's pictures" }),
      s("page_data"),
      s("page_listen"),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "Only for agents in a terminal" }),
      /* @__PURE__ */ (0, g.jsx)(Qt, { children: "No agent of this app goes by these." }),
      /* @__PURE__ */ (0, g.jsx)(_s, { scope: e, field: "install_dependencies", label: "Install dependencies in each new worktree", about: n?.about.setup ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        "This app gets its copies ready with ",
        /* @__PURE__ */ (0, g.jsx)("code", { children: n.about.setup }),
        "."
      ] }) : "This app uses the command that you say yes to." }),
      /* @__PURE__ */ (0, g.jsx)(_s, { scope: e, field: "copy_env_files", label: "Copy .env files into each new worktree", about: "This app never does: they stay out of an agent's folder." }),
      /* @__PURE__ */ (0, g.jsx)(
        _s,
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
var Hm = (t, e) => /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": `jump${t}`, onClick: () => document.querySelector(`#at-${t}`)?.scrollIntoView({ block: "start" }), children: e }), A1 = ({ id: t }) => /* @__PURE__ */ (0, g.jsx)(pe, { children: /* @__PURE__ */ (0, g.jsx)("p", { children: /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": "tohealth", onClick: () => {
  location.hash = R1.address(t);
}, children: "Health: tests, time and old folders \u203A" }) }) });
function D1(t, e, a) {
  let l = L.onIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    (!a.why_not || l) && /* @__PURE__ */ (0, g.jsx)(f2, { context: t, id: e, name: L.nameOf(e), ask: L.leadOf(e, l), asked: !!L.askedOf(e) }),
    /* @__PURE__ */ (0, g.jsx)(r2, { context: t, id: e })
  ] });
}
var M1 = (t, e) => /* @__PURE__ */ (0, g.jsx)(pe, { title: "How it's set up", id: "at-setup", children: m2(t, e) });
function H1({ context: t, id: e }) {
  let a = L.told.get(e);
  if (!a) return /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: L.ui.trouble || "Looking at it." });
  if (a.why_not) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: a.why_not }),
    /* @__PURE__ */ (0, g.jsx)(A1, { id: e }),
    D1(t, e, a),
    M1(t, e)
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
      Hm("work", "Work"),
      Hm("setup", "How it's set up"),
      Hm("more", "More settings")
    ] }),
    /* @__PURE__ */ (0, g.jsxs)(pe, { children: [
      /* @__PURE__ */ (0, g.jsx)(rl, { scope: e, field: "stays", label: "Its work", options: [["yes", "stays on this laptop"], ["no", a.on_github ? "goes to GitHub" : "may be pushed", !a.may_leave]], about: !a.may_leave && "It has no copy anywhere else." }),
      a.gone && l && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            ea.main,
            qa(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(xm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(fl, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(Qt, { children: /* @__PURE__ */ (0, g.jsx)("b", { children: `It was ${a.gone}, which isn't there any more. Choose where finished work goes.` }) })
      ] }),
      /* @__PURE__ */ (0, g.jsx)(
        rl,
        {
          scope: e,
          field: "tickets",
          label: "Its tickets",
          options: [["files", "files on this laptop", !a.has_gh && n], ["github", "GitHub Issues", !a.has_gh]],
          about: [!a.has_gh && "GitHub Issues need gh, which isn't on this laptop or doesn't run.", "Tickets it has now stay where they are. It counts at once."]
        }
      ),
      n && /* @__PURE__ */ (0, g.jsx)(Ku, { context: t, scope: e, field: "tickets_repo", label: ea.tickets_repo })
    ] }),
    /* @__PURE__ */ (0, g.jsx)(A1, { id: e }),
    D1(t, e, a),
    M1(t, e),
    /* @__PURE__ */ (0, g.jsx)(h2, { context: t, id: e })
  ] });
}

// screens/settings/screen.jsx
var x = k(H(), 1), { LAPTOP: Ju, LIST: jm } = j, x1 = (t, e) => `${jm}/${t}${e ? `/${encodeURIComponent(e)}` : ""}`, q1 = (t) => /* @__PURE__ */ (0, x.jsx)("ul", { children: t.map((e, a) => /* @__PURE__ */ (0, x.jsxs)("li", { children: [
  e.what,
  e.now && /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
    ": ",
    /* @__PURE__ */ (0, x.jsx)("span", { className: "muted", children: e.was }),
    " \u2192 ",
    /* @__PURE__ */ (0, x.jsx)("b", { children: e.now })
  ] })
] }, a)) }), As = (t) => j.narrow() && t.length > 1 ? /* @__PURE__ */ (0, x.jsxs)("details", { open: j.ui.listOpen, onToggle: (e) => {
  j.ui.listOpen = e.target.open;
}, children: [
  /* @__PURE__ */ (0, x.jsx)("summary", { children: `${t.length} changes` }),
  q1(t)
] }) : q1(t), qm = (t) => /* @__PURE__ */ (0, x.jsx)("p", { className: "trouble", role: "alert", children: t });
function p2(t) {
  let { asking: e, saved: a, saving: l, trouble: n, failed: u, wrong: i, elsewhere: o } = j.ui, c = t.down;
  if (e) {
    let [h, ...b] = e.question.split(`
`).sort((R, m) => m.endsWith("?") - R.endsWith("?")), T = j.pending();
    return /* @__PURE__ */ (0, x.jsx)("div", { className: "savebar", role: "group", "aria-label": h, children: /* @__PURE__ */ (0, x.jsxs)("div", { className: "confirm", children: [
      /* @__PURE__ */ (0, x.jsx)("h3", { tabIndex: -1, children: `${j.nameOf(e.scope)}: ${h}` }),
      b.map((R) => /* @__PURE__ */ (0, x.jsx)("p", { children: R }, R)),
      a && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Already saved:" }),
        As(a.list)
      ] }),
      T.length > 0 && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Yes saves:" }),
        As(T)
      ] }),
      /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, x.jsx)(_, { variant: "needs", "data-f": "agree", disabled: c, onClick: j.agree, children: "Yes, and save" }),
        /* @__PURE__ */ (0, x.jsx)(_, { "data-f": "goback", onClick: j.goBack, children: "No, go back" })
      ] })
    ] }) });
  }
  let s = j.pending(), f = Object.values(i).reduce((h, b) => h + Object.keys(b).length, 0);
  if (!s.length && !a && !n && !u && !o.size) return null;
  let p = Object.keys(i).filter((h) => i[h].tickets?.includes("Change this once")).map(j.nameOf), d = c || u || n || o.size > 0 || f > 0 || s.length > 0;
  return /* @__PURE__ */ (0, x.jsx)("div", { className: "savebar", children: /* @__PURE__ */ (0, x.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, x.jsxs)("div", { className: "said", children: [
      a && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        /* @__PURE__ */ (0, x.jsxs)("p", { children: [
          /* @__PURE__ */ (0, x.jsx)("b", { children: "Saved." }),
          ` ${j.whenItCounts(a.list)} ${j.besides(a.list)}`,
          " ",
          /* @__PURE__ */ (0, x.jsx)(gt, { "data-f": "closesaved", onClick: j.closeSaved, children: "Close" })
        ] }),
        As(a.list)
      ] }),
      d && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        c && qm("ae isn't running. What you changed stays here, and can be saved once it's back."),
        u && !c && qm(`Not saved. ${u}`),
        n && !c && qm(`ae couldn't read them. ${n}`),
        [...o].map(([h, b]) => /* @__PURE__ */ (0, x.jsxs)("p", { className: "trouble", role: "alert", children: [
          `${h === Ju ? "" : `${j.nameOf(h)}: `}${b} `,
          /* @__PURE__ */ (0, x.jsx)(gt, { "data-f": `read${h}`, onClick: () => j.readAgain(h), children: "Read them again" })
        ] }, h)),
        f > 0 && /* @__PURE__ */ (0, x.jsx)("p", { className: "trouble", children: p.length ? `Not saved. ${p.join(" and ")}: its tickets can't move yet. Why is under \u201CIts tickets\u201D.` : "Not saved. Put right what's marked, and save again." }),
        s.length > 0 && /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
          /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Not saved yet:" }),
          As(s)
        ] })
      ] })
    ] }),
    s.length > 0 && /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, x.jsx)(_, { variant: "quiet", "data-f": "putback", disabled: l, onClick: j.putBack, children: "Put it back" }),
      /* @__PURE__ */ (0, x.jsx)(_, { variant: "go", "data-f": "savesettings", disabled: l || c || o.size > 0, onClick: () => j.save(), children: l ? "Saving..." : "Save" })
    ] })
  ] }) });
}
var L1 = (t) => [...j.edits].some(([e, a]) => e === Ju && Object.keys(a).some((l) => (/^(projects_folder|agents_at_once)$/.test(l) ? "general" : "tools") === t));
function v2(t) {
  if (t === "general") return Lm.trouble() ? `Light or dark, ${Lm.trouble()}, this laptop` : "Light or dark, alerts, this laptop";
  if (t === "phone") return "Use ae from your phone";
  if (!j.told.get(Ju)) return "";
  let a = j.toolOf("codex")?.there ? j.valueOf(Ju, "reviewers").split(",")[0] : "claude";
  return `${j.labelOf(j.valueOf(Ju, "tool"))} builds, ${j.labelOf(a)} reviews`;
}
function g2(t, e) {
  return e.id === "projects" ? t.down && !j.told.has(e.project) ? /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "ae isn't running." }) : /* @__PURE__ */ (0, x.jsx)(H1, { context: t, id: e.project }) : e.id === "phone" ? /* @__PURE__ */ (0, x.jsx)(C1, { context: t }) : j.told.get(Ju) ? e.id === "tools" ? /* @__PURE__ */ (0, x.jsx)(_1, {}) : /* @__PURE__ */ (0, x.jsx)(O1, { context: t }) : /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: t.down ? "ae isn't running." : j.ui.trouble || "Looking at what's on this laptop." });
}
function j1({ context: t, at: e, back: a }) {
  let l = [...t.kept.projects.values()], n = () => Ua(t, jm), u = p2(t), i = (c, s, f, p, d, h) => /* @__PURE__ */ (0, x.jsx)(
    Fe,
    {
      id: c,
      name: f,
      why: d ? `${p ? `${p} \xB7 ` : ""}not saved` : p,
      tone: "muted",
      "data-f": s,
      mark: d ? /* @__PURE__ */ (0, x.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }) : void 0,
      current: h === location.hash,
      onOpen: () => Zl(t, jm, h)
    },
    c
  ), o = null;
  if (e.id) {
    let c = e.id !== "projects" || t.kept.projects.has(e.project), s = e.id === "projects" ? j.nameOf(e.project) : j.SECTIONS[e.id], f = e.id === "projects" ? j.edits.has(e.project) : L1(e.id);
    o = /* @__PURE__ */ (0, x.jsx)(Ee, { label: s || "Settings", title: /* @__PURE__ */ (0, x.jsx)("span", { tabIndex: -1, "data-f": "setitle", children: s || "Settings" }), aside: f && /* @__PURE__ */ (0, x.jsx)(ws, {}), onClose: n, foot: u, children: /* @__PURE__ */ (0, x.jsx)("div", { className: "lp-form", "data-f": `settings:${e.id}/${e.project}`, inert: j.ui.saving, children: c ? g2(t, e) : t.ready && /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "This project isn't here." }) }) }, `${e.id}/${e.project}`);
  }
  return /* @__PURE__ */ (0, x.jsxs)(
    fa,
    {
      name: "settings",
      side: ta,
      kind: "settings",
      usual: "half",
      banner: Ra(t),
      opened: o,
      foot: !o && u,
      head: /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
        /* @__PURE__ */ (0, x.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "setback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, x.jsx)("h1", { tabIndex: -1, children: "Settings" })
      ] }),
      children: [
        /* @__PURE__ */ (0, x.jsx)(sa, { title: "This laptop", children: Object.entries(j.SECTIONS).map(([c, s]) => i(c, `sec:${c}`, s, v2(c), L1(c), x1(c))) }),
        /* @__PURE__ */ (0, x.jsx)(sa, { title: "Projects", children: l.map((c) => i(`project:${c.id}`, `set${c.id}`, c.name, j.standing(c.id), j.edits.has(c.id), x1("projects", c.id))) }),
        !l.length && t.ready && /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "There are no projects yet." })
      ]
    }
  );
}

// screens/index.jsx
var an = k(H(), 1);
import * as Q1 from "../settings.js";
var y2 = ["now", "decided", "health", "new", "plan", "settings"], Sz = pm, Nz = Pl, Wu = null, Ds = null, bo = "";
function wz(t, e, a) {
  let l = y2.includes(e.view) ? e.view : "";
  if (Wu || (Wu = document.getElementById("screens")), l !== bo && (bo === "plan" && (Sm(), document.body.classList.remove("selecting")), bo === "decided" && E0(), bo === "new" && x0(), bo = l), Wu.hidden = !l, !l && !Ds) return;
  Ds || (Ds = (0, G1.createRoot)(Wu)), l === "plan" && Nm(t, e.project, e.open);
  let n = l && /* @__PURE__ */ (0, an.jsx)("div", { className: "app", children: l === "now" ? /* @__PURE__ */ (0, an.jsx)(I0, { context: t, view: a.now }) : l === "plan" ? /* @__PURE__ */ (0, an.jsx)(w1, { project: e.project, needs: a.needs }) : l === "health" ? /* @__PURE__ */ (0, an.jsx)(k0, { context: t, at: e, back: a.back }) : l === "decided" ? /* @__PURE__ */ (0, an.jsx)(z0, { context: t, at: e }) : l === "settings" ? /* @__PURE__ */ (0, an.jsx)(j1, { context: t, at: e, back: a.settingsBack }) : /* @__PURE__ */ (0, an.jsx)(H0, { context: t, back: a.newBack }) });
  globalThis.redraw.around(Wu, () => (0, Y1.flushSync)(() => Ds.render(n || null)));
}
function Tz(t, e) {
  let { ui: a } = Em;
  if (e.view === "plan") {
    if (a.edit || a.panel || a.picking || a.answering) a.edit = a.panel = a.picking = a.answering = null;
    else if (a.open) {
      cl();
      return;
    } else if (a.picked.size) a.picked.clear();
    else return;
    t.draw();
    return;
  }
  if (e.view === "settings") {
    if (Q1.shutAsk()) return;
    if (!e.id) {
      location.hash = "#now";
      return;
    }
  }
  Wu?.querySelector(".pane .head .back")?.click?.();
}
export {
  y2 as VIEWS,
  wz as draw,
  Tz as escape,
  Sz as focusNew,
  Nz as stale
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
