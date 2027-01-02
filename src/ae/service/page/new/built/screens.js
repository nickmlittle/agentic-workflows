var cb = Object.create;
var Zs = Object.defineProperty;
var sb = Object.getOwnPropertyDescriptor;
var fb = Object.getOwnPropertyNames;
var rb = Object.getPrototypeOf, db = Object.prototype.hasOwnProperty;
var wa = (t, e) => () => {
  try {
    return e || t((e = { exports: {} }).exports, e), e.exports;
  } catch (a) {
    throw e = 0, a;
  }
}, mb = (t, e) => {
  for (var a in e)
    Zs(t, a, { get: e[a], enumerable: !0 });
}, hb = (t, e, a, l) => {
  if (e && typeof e == "object" || typeof e == "function")
    for (let n of fb(e))
      !db.call(t, n) && n !== a && Zs(t, n, { get: () => e[n], enumerable: !(l = sb(e, n)) || l.enumerable });
  return t;
};
var k = (t, e, a) => (a = t != null ? cb(rb(t)) : {}, hb(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  e || !t || !t.__esModule ? Zs(a, "default", { value: t, enumerable: !0 }) : a,
  t
));

// node_modules/react/cjs/react.production.js
var ph = wa((X) => {
  "use strict";
  var Js = /* @__PURE__ */ Symbol.for("react.transitional.element"), pb = /* @__PURE__ */ Symbol.for("react.portal"), vb = /* @__PURE__ */ Symbol.for("react.fragment"), gb = /* @__PURE__ */ Symbol.for("react.strict_mode"), yb = /* @__PURE__ */ Symbol.for("react.profiler"), bb = /* @__PURE__ */ Symbol.for("react.consumer"), Sb = /* @__PURE__ */ Symbol.for("react.context"), Nb = /* @__PURE__ */ Symbol.for("react.forward_ref"), wb = /* @__PURE__ */ Symbol.for("react.suspense"), Tb = /* @__PURE__ */ Symbol.for("react.memo"), oh = /* @__PURE__ */ Symbol.for("react.lazy"), Eb = /* @__PURE__ */ Symbol.for("react.activity"), zb = /* @__PURE__ */ Symbol.for("react.view_transition"), lh = Symbol.iterator;
  function Ob(t) {
    return t === null || typeof t != "object" ? null : (t = lh && t[lh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var ch = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, sh = Object.assign, fh = {};
  function Kn(t, e, a) {
    this.props = t, this.context = e, this.refs = fh, this.updater = a || ch;
  }
  Kn.prototype.isReactComponent = {};
  Kn.prototype.setState = function(t, e) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, e, "setState");
  };
  Kn.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function rh() {
  }
  rh.prototype = Kn.prototype;
  function Ws(t, e, a) {
    this.props = t, this.context = e, this.refs = fh, this.updater = a || ch;
  }
  var Fs = Ws.prototype = new rh();
  Fs.constructor = Ws;
  sh(Fs, Kn.prototype);
  Fs.isPureReactComponent = !0;
  var nh = Array.isArray;
  function Ks() {
  }
  var Nt = { H: null, A: null, T: null, S: null }, dh = Object.prototype.hasOwnProperty;
  function Is(t, e, a) {
    var l = a.ref;
    return {
      $$typeof: Js,
      type: t,
      key: e,
      ref: l !== void 0 ? l : null,
      props: a
    };
  }
  function kb(t, e) {
    return Is(t.type, e, t.props);
  }
  function Ps(t) {
    return typeof t == "object" && t !== null && t.$$typeof === Js;
  }
  function Cb(t) {
    var e = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(a) {
      return e[a];
    });
  }
  var uh = /\/+/g;
  function $s(t, e) {
    return typeof t == "object" && t !== null && t.key != null ? Cb("" + t.key) : e.toString(36);
  }
  function _b(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(Ks, Ks) : (t.status = "pending", t.then(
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
  function $n(t, e, a, l, n) {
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
            case Js:
            case pb:
              i = !0;
              break;
            case oh:
              return i = t._init, $n(
                i(t._payload),
                e,
                a,
                l,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = l === "" ? "." + $s(t, 0) : l, nh(n) ? (a = "", i != null && (a = i.replace(uh, "$&/") + "/"), $n(n, e, a, "", function(s) {
        return s;
      })) : n != null && (Ps(n) && (n = kb(
        n,
        a + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          uh,
          "$&/"
        ) + "/") + i
      )), e.push(n)), 1;
    i = 0;
    var o = l === "" ? "." : l + ":";
    if (nh(t))
      for (var c = 0; c < t.length; c++)
        l = t[c], u = o + $s(l, c), i += $n(
          l,
          e,
          a,
          u,
          n
        );
    else if (c = Ob(t), typeof c == "function")
      for (t = c.call(t), c = 0; !(l = t.next()).done; )
        l = l.value, u = o + $s(l, c++), i += $n(
          l,
          e,
          a,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return $n(
          _b(t),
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
  function Co(t, e, a) {
    if (t == null) return t;
    var l = [], n = 0;
    return $n(t, l, "", "", function(u) {
      return e.call(a, u, n++);
    }), l;
  }
  function Ab(t) {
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
  var ih = typeof reportError == "function" ? reportError : function(t) {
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
  function mh(t) {
    var e = Nt.T, a = {};
    a.types = e !== null ? e.types : null, Nt.T = a;
    try {
      var l = t(), n = Nt.S;
      n !== null && n(a, l), typeof l == "object" && l !== null && typeof l.then == "function" && l.then(Ks, ih);
    } catch (u) {
      ih(u);
    } finally {
      e !== null && a.types !== null && (e.types = a.types), Nt.T = e;
    }
  }
  function hh(t) {
    var e = Nt.T;
    if (e !== null) {
      var a = e.types;
      a === null ? e.types = [t] : a.indexOf(t) === -1 && a.push(t);
    } else mh(hh.bind(null, t));
  }
  var Db = {
    map: Co,
    forEach: function(t, e, a) {
      Co(
        t,
        function() {
          e.apply(this, arguments);
        },
        a
      );
    },
    count: function(t) {
      var e = 0;
      return Co(t, function() {
        e++;
      }), e;
    },
    toArray: function(t) {
      return Co(t, function(e) {
        return e;
      }) || [];
    },
    only: function(t) {
      if (!Ps(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  X.Activity = Eb;
  X.Children = Db;
  X.Component = Kn;
  X.Fragment = vb;
  X.Profiler = yb;
  X.PureComponent = Ws;
  X.StrictMode = gb;
  X.Suspense = wb;
  X.ViewTransition = zb;
  X.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = Nt;
  X.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return Nt.H.useMemoCache(t);
    }
  };
  X.addTransitionType = hh;
  X.cache = function(t) {
    return function() {
      return t.apply(null, arguments);
    };
  };
  X.cacheSignal = function() {
    return null;
  };
  X.cloneElement = function(t, e, a) {
    if (t == null)
      throw Error(
        "The argument must be a React element, but you passed " + t + "."
      );
    var l = sh({}, t.props), n = t.key;
    if (e != null)
      for (u in e.key !== void 0 && (n = "" + e.key), e)
        !dh.call(e, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && e.ref === void 0 || (l[u] = e[u]);
    var u = arguments.length - 2;
    if (u === 1) l.children = a;
    else if (1 < u) {
      for (var i = Array(u), o = 0; o < u; o++)
        i[o] = arguments[o + 2];
      l.children = i;
    }
    return Is(t.type, n, l);
  };
  X.createContext = function(t) {
    return t = {
      $$typeof: Sb,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: bb,
      _context: t
    }, t;
  };
  X.createElement = function(t, e, a) {
    var l, n = {}, u = null;
    if (e != null)
      for (l in e.key !== void 0 && (u = "" + e.key), e)
        dh.call(e, l) && l !== "key" && l !== "__self" && l !== "__source" && (n[l] = e[l]);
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
    return Is(t, u, n);
  };
  X.createRef = function() {
    return { current: null };
  };
  X.forwardRef = function(t) {
    return { $$typeof: Nb, render: t };
  };
  X.isValidElement = Ps;
  X.lazy = function(t) {
    return {
      $$typeof: oh,
      _payload: { _status: -1, _result: t },
      _init: Ab
    };
  };
  X.memo = function(t, e) {
    return {
      $$typeof: Tb,
      type: t,
      compare: e === void 0 ? null : e
    };
  };
  X.startTransition = mh;
  X.unstable_useCacheRefresh = function() {
    return Nt.H.useCacheRefresh();
  };
  X.use = function(t) {
    return Nt.H.use(t);
  };
  X.useActionState = function(t, e, a) {
    return Nt.H.useActionState(t, e, a);
  };
  X.useCallback = function(t, e) {
    return Nt.H.useCallback(t, e);
  };
  X.useContext = function(t) {
    return Nt.H.useContext(t);
  };
  X.useDebugValue = function() {
  };
  X.useDeferredValue = function(t, e) {
    return Nt.H.useDeferredValue(t, e);
  };
  X.useEffect = function(t, e) {
    return Nt.H.useEffect(t, e);
  };
  X.useEffectEvent = function(t) {
    return Nt.H.useEffectEvent(t);
  };
  X.useId = function() {
    return Nt.H.useId();
  };
  X.useImperativeHandle = function(t, e, a) {
    return Nt.H.useImperativeHandle(t, e, a);
  };
  X.useInsertionEffect = function(t, e) {
    return Nt.H.useInsertionEffect(t, e);
  };
  X.useLayoutEffect = function(t, e) {
    return Nt.H.useLayoutEffect(t, e);
  };
  X.useMemo = function(t, e) {
    return Nt.H.useMemo(t, e);
  };
  X.useOptimistic = function(t, e) {
    return Nt.H.useOptimistic(t, e);
  };
  X.useReducer = function(t, e, a) {
    return Nt.H.useReducer(t, e, a);
  };
  X.useRef = function(t) {
    return Nt.H.useRef(t);
  };
  X.useState = function(t) {
    return Nt.H.useState(t);
  };
  X.useSyncExternalStore = function(t, e, a) {
    return Nt.H.useSyncExternalStore(
      t,
      e,
      a
    );
  };
  X.useTransition = function() {
    return Nt.H.useTransition();
  };
  X.version = "19.3.1";
});

// node_modules/react/index.js
var qt = wa((H2, vh) => {
  "use strict";
  vh.exports = ph();
});

// node_modules/react-dom/cjs/react-dom.production.js
var bh = wa((se) => {
  "use strict";
  var Mb = qt();
  function yh(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function wl() {
  }
  var ge = {
    d: {
      f: wl,
      r: function() {
        throw Error(yh(522));
      },
      D: wl,
      C: wl,
      L: wl,
      m: wl,
      X: wl,
      S: wl,
      M: wl
    },
    p: 0,
    findDOMNode: null
  }, Bb = /* @__PURE__ */ Symbol.for("react.portal"), Rb = /* @__PURE__ */ Symbol.for("react.recoverable"), gh = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function Ub(t, e, a) {
    var l = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: Bb,
      key: l == null ? null : l === gh ? gh : "" + l,
      children: t,
      containerInfo: e,
      implementation: a
    };
  }
  var ni = Mb.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function _o(t, e) {
    if (t === "font") return "";
    if (typeof e == "string")
      return e === "use-credentials" ? e : "";
  }
  se.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = ge;
  se.browser = function(t) {
    return { $$typeof: Rb, _reason: t };
  };
  se.createPortal = function(t, e) {
    var a = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!e || e.nodeType !== 1 && e.nodeType !== 9 && e.nodeType !== 11)
      throw Error(yh(299));
    return Ub(t, e, null, a);
  };
  se.flushSync = function(t) {
    var e = ni.T, a = ge.p;
    try {
      if (ni.T = null, ge.p = 2, t) return t();
    } finally {
      ni.T = e, ge.p = a, ge.d.f();
    }
  };
  se.preconnect = function(t, e) {
    typeof t == "string" && (e ? (e = e.crossOrigin, e = typeof e == "string" ? e === "use-credentials" ? e : "" : void 0) : e = null, ge.d.C(t, e));
  };
  se.prefetchDNS = function(t) {
    typeof t == "string" && ge.d.D(t);
  };
  se.preinit = function(t, e) {
    if (typeof t == "string" && e && typeof e.as == "string") {
      var a = e.as, l = _o(a, e.crossOrigin), n = typeof e.integrity == "string" ? e.integrity : void 0, u = typeof e.fetchPriority == "string" ? e.fetchPriority : void 0;
      a === "style" ? ge.d.S(
        t,
        typeof e.precedence == "string" ? e.precedence : void 0,
        {
          crossOrigin: l,
          integrity: n,
          fetchPriority: u
        }
      ) : a === "script" && ge.d.X(t, {
        crossOrigin: l,
        integrity: n,
        fetchPriority: u,
        nonce: typeof e.nonce == "string" ? e.nonce : void 0
      });
    }
  };
  se.preinitModule = function(t, e) {
    if (typeof t == "string")
      if (typeof e == "object" && e !== null) {
        if (e.as == null || e.as === "script") {
          var a = _o(
            e.as,
            e.crossOrigin
          );
          ge.d.M(t, {
            crossOrigin: a,
            integrity: typeof e.integrity == "string" ? e.integrity : void 0,
            nonce: typeof e.nonce == "string" ? e.nonce : void 0,
            fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
          });
        }
      } else e == null && ge.d.M(t);
  };
  se.preload = function(t, e) {
    if (typeof t == "string" && typeof e == "object" && e !== null && typeof e.as == "string") {
      var a = e.as, l = _o(a, e.crossOrigin);
      ge.d.L(t, a, {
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
  se.preloadModule = function(t, e) {
    if (typeof t == "string")
      if (e) {
        var a = _o(e.as, e.crossOrigin);
        ge.d.m(t, {
          as: typeof e.as == "string" && e.as !== "script" ? e.as : void 0,
          crossOrigin: a,
          integrity: typeof e.integrity == "string" ? e.integrity : void 0,
          nonce: typeof e.nonce == "string" ? e.nonce : void 0,
          fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
        });
      } else ge.d.m(t);
  };
  se.requestFormReset = function(t) {
    ge.d.r(t);
  };
  se.unstable_batchedUpdates = function(t, e) {
    return t(e);
  };
  se.useFormState = function(t, e, a) {
    return ni.H.useFormState(t, e, a);
  };
  se.useFormStatus = function() {
    return ni.H.useHostTransitionStatus();
  };
  se.version = "19.3.1";
});

// node_modules/react-dom/index.js
var Ao = wa((q2, Nh) => {
  "use strict";
  function Sh() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Sh);
      } catch (t) {
        console.error(t);
      }
  }
  Sh(), Nh.exports = bh();
});

// node_modules/scheduler/cjs/scheduler.production.js
var Dh = wa((_t) => {
  "use strict";
  function ef(t, e) {
    var a = t.length;
    t.push(e);
    t: for (; 0 < a; ) {
      var l = a - 1 >>> 1, n = t[l];
      if (0 < Do(n, e))
        t[l] = e, t[a] = n, a = l;
      else break t;
    }
  }
  function Ta(t) {
    return t.length === 0 ? null : t[0];
  }
  function Bo(t) {
    if (t.length === 0) return null;
    var e = t[0], a = t.pop();
    if (a !== e) {
      t[0] = a;
      t: for (var l = 0, n = t.length, u = n >>> 1; l < u; ) {
        var i = 2 * (l + 1) - 1, o = t[i], c = i + 1, s = t[c];
        if (0 > Do(o, a))
          c < n && 0 > Do(s, o) ? (t[l] = s, t[c] = a, l = c) : (t[l] = o, t[i] = a, l = i);
        else if (c < n && 0 > Do(s, a))
          t[l] = s, t[c] = a, l = c;
        else break t;
      }
    }
    return e;
  }
  function Do(t, e) {
    var a = t.sortIndex - e.sortIndex;
    return a !== 0 ? a : t.id - e.id;
  }
  _t.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? (wh = performance, _t.unstable_now = function() {
    return wh.now();
  }) : (tf = Date, Th = tf.now(), _t.unstable_now = function() {
    return tf.now() - Th;
  });
  var wh, tf, Th, Za = [], Tl = [], Hb = 1, We = null, fe = 3, af = !1, ui = !1, ii = !1, lf = !1, Oh = typeof setTimeout == "function" ? setTimeout : null, kh = typeof clearTimeout == "function" ? clearTimeout : null, Eh = typeof setImmediate < "u" ? setImmediate : null;
  function Mo(t) {
    for (var e = Ta(Tl); e !== null; ) {
      if (e.callback === null) Bo(Tl);
      else if (e.startTime <= t)
        Bo(Tl), e.sortIndex = e.expirationTime, ef(Za, e);
      else break;
      e = Ta(Tl);
    }
  }
  function nf(t) {
    if (ii = !1, Mo(t), !ui)
      if (Ta(Za) !== null)
        ui = !0, Jn || (Jn = !0, ci());
      else {
        var e = Ta(Tl);
        e !== null && uf(nf, e.startTime - t);
      }
  }
  var Jn = !1, oi = -1, Ch = 5, _h = -1;
  function Ah() {
    return lf ? !0 : !(_t.unstable_now() - _h < Ch);
  }
  function zh() {
    if (lf = !1, Jn) {
      var t = _t.unstable_now();
      _h = t;
      var e = !0;
      try {
        t: {
          ui = !1, ii && (ii = !1, kh(oi), oi = -1), af = !0;
          var a = fe;
          try {
            e: {
              for (Mo(t), We = Ta(Za); We !== null && !(We.expirationTime > t && Ah()); ) {
                var l = We.callback;
                if (typeof l == "function") {
                  We.callback = null, fe = We.priorityLevel;
                  var n = l(
                    We.expirationTime <= t
                  );
                  if (t = _t.unstable_now(), typeof n == "function") {
                    We.callback = n, Mo(t), e = !0;
                    break e;
                  }
                  We === Ta(Za) && Bo(Za), Mo(t);
                } else Bo(Za);
                We = Ta(Za);
              }
              if (We !== null) e = !0;
              else {
                var u = Ta(Tl);
                u !== null && uf(
                  nf,
                  u.startTime - t
                ), e = !1;
              }
            }
            break t;
          } finally {
            We = null, fe = a, af = !1;
          }
          e = void 0;
        }
      } finally {
        e ? ci() : Jn = !1;
      }
    }
  }
  var ci;
  typeof Eh == "function" ? ci = function() {
    Eh(zh);
  } : ci = function() {
    Oh(zh, 0);
  };
  var L2, j2;
  function uf(t, e) {
    oi = Oh(function() {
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
    ) : Ch = 0 < t ? Math.floor(1e3 / t) : 5;
  };
  _t.unstable_getCurrentPriorityLevel = function() {
    return fe;
  };
  _t.unstable_next = function(t) {
    switch (fe) {
      case 1:
      case 2:
      case 3:
        var e = 3;
        break;
      default:
        e = fe;
    }
    var a = fe;
    fe = e;
    try {
      return t();
    } finally {
      fe = a;
    }
  };
  _t.unstable_requestPaint = function() {
    lf = !0;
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
    var a = fe;
    fe = t;
    try {
      return e();
    } finally {
      fe = a;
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
      id: Hb++,
      callback: e,
      priorityLevel: t,
      startTime: a,
      expirationTime: n,
      sortIndex: -1
    }, a > l ? (t.sortIndex = a, ef(Tl, t), Ta(Za) === null && t === Ta(Tl) && (ii ? (kh(oi), oi = -1) : ii = !0, uf(nf, a - l))) : (t.sortIndex = n, ef(Za, t), ui || af || (ui = !0, Jn || (Jn = !0, ci()))), t;
  };
  _t.unstable_shouldYield = Ah;
  _t.unstable_wrapCallback = function(t) {
    var e = fe;
    return function() {
      var a = fe;
      fe = e;
      try {
        return t.apply(this, arguments);
      } finally {
        fe = a;
      }
    };
  };
});

// node_modules/scheduler/index.js
var Bh = wa((G2, Mh) => {
  "use strict";
  Mh.exports = Dh();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var b0 = wa((hs) => {
  "use strict";
  var Xt = Bh(), yv = qt(), xb = Ao();
  function N(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function bv(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function Ji(t) {
    for (var e = t, a = e; a && !a.alternate; )
      e = a, (e.flags & 4098) !== 0 && (t = e.return), a = e.return;
    for (; e.return; ) e = e.return;
    return e.tag === 3 ? t : null;
  }
  function Sv(t) {
    if (t.tag === 13) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Nv(t) {
    if (t.tag === 31) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Rh(t) {
    if (Ji(t) !== t)
      throw Error(N(188));
  }
  function qb(t) {
    var e = t.alternate;
    if (!e) {
      if (e = Ji(t), e === null) throw Error(N(188));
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
          if (u === a) return Rh(n), t;
          if (u === l) return Rh(n), e;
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
  function wv(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t;
    for (t = t.child; t !== null; ) {
      if (e = wv(t), e !== null) return e;
      t = t.sibling;
    }
    return null;
  }
  function Me(t, e, a, l, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && a(t, l, n, u) || (t.tag !== 22 || t.memoizedState === null) && (e || t.tag !== 5 && t.tag !== 27) && Me(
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
  function Bn(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function Uh(t) {
    var e = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (e = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return e;
  }
  function Tv(t) {
    var e = [null, null], a = Bn(t);
    return a === null || Ev(
      e,
      t,
      a.child,
      { foundSelf: !1 }
    ), e;
  }
  function Ev(t, e, a, l) {
    for (; a !== null; ) {
      if (a === e) l.foundSelf = !0;
      else if (a.tag === 5 || a.tag === 27 || a.tag === 6) {
        if (l.foundSelf) return t[1] = a, !0;
        t[0] = a;
      } else if ((a.tag !== 22 || a.memoizedState === null) && Ev(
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
  function Qt(t) {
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
  var au = null, qf = null;
  function Lb(t, e, a) {
    return t === a ? !0 : t === e ? (au = t, !0) : !1;
  }
  function jb(t, e, a) {
    return t === a ? (qf = t, !1) : t === e ? (qf !== null && (au = t), !0) : !1;
  }
  function Hh(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function Lf(t, e, a) {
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
  var gt = Object.assign, Yb = /* @__PURE__ */ Symbol.for("react.element"), Ro = /* @__PURE__ */ Symbol.for("react.transitional.element"), pi = /* @__PURE__ */ Symbol.for("react.portal"), lu = /* @__PURE__ */ Symbol.for("react.fragment"), zv = /* @__PURE__ */ Symbol.for("react.strict_mode"), jf = /* @__PURE__ */ Symbol.for("react.profiler"), Ov = /* @__PURE__ */ Symbol.for("react.consumer"), _a = /* @__PURE__ */ Symbol.for("react.context"), Jr = /* @__PURE__ */ Symbol.for("react.forward_ref"), Yf = /* @__PURE__ */ Symbol.for("react.suspense"), Gf = /* @__PURE__ */ Symbol.for("react.suspense_list"), Wr = /* @__PURE__ */ Symbol.for("react.memo"), kl = /* @__PURE__ */ Symbol.for("react.lazy"), Qf = /* @__PURE__ */ Symbol.for("react.activity"), Gb = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), Qb = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Xf = /* @__PURE__ */ Symbol.for("react.view_transition"), Xb = /* @__PURE__ */ Symbol.for("react.recoverable"), xh = Symbol.iterator;
  function si(t) {
    return t === null || typeof t != "object" ? null : (t = xh && t[xh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var Vb = /* @__PURE__ */ Symbol.for("react.client.reference");
  function Vf(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === Vb ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case lu:
        return "Fragment";
      case jf:
        return "Profiler";
      case zv:
        return "StrictMode";
      case Yf:
        return "Suspense";
      case Gf:
        return "SuspenseList";
      case Qf:
        return "Activity";
      case Xf:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case pi:
          return "Portal";
        case _a:
          return t.displayName || "Context";
        case Ov:
          return (t._context.displayName || "Context") + ".Consumer";
        case Jr:
          var e = t.render;
          return t = t.displayName, t || (t = e.displayName || e.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case Wr:
          return e = t.displayName || null, e !== null ? e : Vf(t.type) || "Memo";
        case kl:
          e = t._payload, t = t._init;
          try {
            return Vf(t(e));
          } catch {
          }
      }
    return null;
  }
  var vi = Array.isArray, G = yv.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, ct = xb.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, Sn = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, Zf = [], nu = -1;
  function Ha(t) {
    return { current: t };
  }
  function ae(t) {
    0 > nu || (t.current = Zf[nu], Zf[nu] = null, nu--);
  }
  function Et(t, e) {
    nu++, Zf[nu] = t.current, t.current = e;
  }
  var Ba = Ha(null), Bi = Ha(null), Hl = Ha(null), Sc = Ha(null);
  function Nc(t, e) {
    switch (Et(Hl, e), Et(Bi, t), Et(Ba, null), e.nodeType) {
      case 9:
      case 11:
        t = (t = e.documentElement) && (t = t.namespaceURI) ? Fp(t) : 0;
        break;
      default:
        if (t = e.tagName, e = e.namespaceURI)
          e = Fp(e), t = Ky(e, t);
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
    ae(Ba), Et(Ba, t);
  }
  function Eu() {
    ae(Ba), ae(Bi), ae(Hl);
  }
  function $f(t) {
    var e = t.memoizedState;
    e !== null && (Ru._currentValue = e.memoizedState, Et(Sc, t)), e = Ba.current;
    var a = Ky(e, t.type);
    e !== a && (Et(Bi, t), Et(Ba, a));
  }
  function wc(t) {
    Bi.current === t && (ae(Ba), ae(Bi)), Sc.current === t && (ae(Sc), Ru._currentValue = Sn);
  }
  var of, qh;
  function zl(t) {
    if (of === void 0)
      try {
        throw Error();
      } catch (a) {
        var e = a.stack.trim().match(/\n( *(at )?)/);
        of = e && e[1] || "", qh = -1 < a.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < a.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + of + t + qh;
  }
  var cf = !1;
  function sf(t, e) {
    if (!t || cf) return "";
    cf = !0;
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
      cf = !1, Error.prepareStackTrace = a;
    }
    return (a = t ? t.displayName || t.name : "") ? zl(a) : "";
  }
  function Zb(t, e) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return zl(t.type);
      case 16:
        return zl("Lazy");
      case 13:
        return t.child !== e && e !== null ? zl("Suspense Fallback") : zl("Suspense");
      case 19:
        return zl("SuspenseList");
      case 0:
      case 15:
        return sf(t.type, !1);
      case 11:
        return sf(t.type.render, !1);
      case 1:
        return sf(t.type, !0);
      case 31:
        return zl("Activity");
      case 30:
        return zl("ViewTransition");
      default:
        return "";
    }
  }
  function Lh(t) {
    try {
      var e = "", a = null;
      do
        e += Zb(t, a), a = t, t = t.return;
      while (t);
      return e;
    } catch (l) {
      return `
Error generating stack: ` + l.message + `
` + l.stack;
    }
  }
  var Kf = Object.prototype.hasOwnProperty, Fr = Xt.unstable_scheduleCallback, ff = Xt.unstable_cancelCallback, $b = Xt.unstable_shouldYield, Kb = Xt.unstable_requestPaint, Ge = Xt.unstable_now, Jb = Xt.unstable_getCurrentPriorityLevel, kv = Xt.unstable_ImmediatePriority, Cv = Xt.unstable_UserBlockingPriority, Tc = Xt.unstable_NormalPriority, Wb = Xt.unstable_LowPriority, _v = Xt.unstable_IdlePriority, Fb = Xt.log, Ib = Xt.unstable_setDisableYieldValue, Wi = null, Qe = null;
  function Al(t) {
    if (typeof Fb == "function" && Ib(t), Qe && typeof Qe.setStrictMode == "function")
      try {
        Qe.setStrictMode(Wi, t);
      } catch {
      }
  }
  var Xe = Math.clz32 ? Math.clz32 : eS, Pb = Math.log, tS = Math.LN2;
  function eS(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (Pb(t) / tS | 0) | 0;
  }
  var Uo = 256, Ho = 262144, xo = 4194304;
  function pn(t) {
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
  function Jc(t, e, a) {
    var l = t.pendingLanes;
    if (l === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var o = l & 134217727;
    return o !== 0 ? (l = o & ~u, l !== 0 ? n = pn(l) : (i &= o, i !== 0 ? n = pn(i) : a || (a = o & ~t, a !== 0 && (n = pn(a))))) : (o = l & ~u, o !== 0 ? n = pn(o) : i !== 0 ? n = pn(i) : a || (a = l & ~t, a !== 0 && (n = pn(a)))), n === 0 ? 0 : e !== 0 && e !== n && (e & u) === 0 && (u = n & -n, a = e & -e, u >= a || u === 32 && (a & 4194048) !== 0) ? e : n;
  }
  function Fi(t, e) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & e) === 0;
  }
  function Av(t, e) {
    (e & 8) !== 0 && (e |= e & 32);
    var a = t.entangledLanes;
    if (a !== 0)
      for (t = t.entanglements, a &= e; 0 < a; ) {
        var l = 31 - Xe(a), n = 1 << l;
        e |= t[l], a &= ~n;
      }
    return e;
  }
  function aS(t, e) {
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
  function Dv() {
    var t = xo;
    return xo <<= 1, (xo & 62914560) === 0 && (xo = 4194304), t;
  }
  function rf(t) {
    for (var e = [], a = 0; 31 > a; a++) e.push(t);
    return e;
  }
  function Ii(t, e) {
    t.pendingLanes |= e, e !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function lS(t, e, a, l, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = a, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= a, t.entangledLanes &= a, t.errorRecoveryDisabledLanes &= a, t.shellSuspendCounter = 0;
    var o = t.entanglements, c = t.expirationTimes, s = t.hiddenUpdates;
    for (a = i & ~a; 0 < a; ) {
      var f = 31 - Xe(a), p = 1 << f;
      o[f] = 0, c[f] = -1;
      var d = s[f];
      if (d !== null)
        for (s[f] = null, f = 0; f < d.length; f++) {
          var h = d[f];
          h !== null && (h.lane &= -536870913);
        }
      a &= ~p;
    }
    l !== 0 && Mv(t, l, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~e));
  }
  function Mv(t, e, a) {
    t.pendingLanes |= e, t.suspendedLanes &= ~e;
    var l = 31 - Xe(e);
    t.entangledLanes |= e, t.entanglements[l] = t.entanglements[l] | 1073741824 | a & 261930;
  }
  function Bv(t, e) {
    var a = t.entangledLanes |= e;
    for (t = t.entanglements; a; ) {
      var l = 31 - Xe(a), n = 1 << l;
      n & e | t[l] & e && (t[l] |= e), a &= ~n;
    }
  }
  function Rv(t, e) {
    var a = e & -e;
    return a = (a & 42) !== 0 ? 1 : Ir(a), (a & (t.suspendedLanes | e)) !== 0 ? 0 : a;
  }
  function Ir(t) {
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
  function Pr(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function Uv() {
    var t = ct.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : v0(t.type));
  }
  function jh(t, e) {
    var a = ct.p;
    try {
      return ct.p = t, e();
    } finally {
      ct.p = a;
    }
  }
  var ul = Math.random().toString(36).slice(2), te = "__reactFiber$" + ul, Be = "__reactProps$" + ul, xu = "__reactContainer$" + ul, Yh = "__reactEvents$" + ul, nS = "__reactListeners$" + ul, uS = "__reactHandles$" + ul, Gh = "__reactResources$" + ul, Pi = "__reactMarker$" + ul, Ec = "__reactLoad$" + ul;
  function Wc(t) {
    delete t[te], delete t[Be], delete t[nS], delete t[uS];
  }
  function yn(t) {
    var e;
    if (e = t[te]) return e;
    for (var a = t.parentNode; a; ) {
      if (e = a[xu] || a[te]) {
        if (a = e.alternate, e.child !== null || a !== null && a.child !== null)
          for (t = uv(t); t !== null; ) {
            if (a = t[te]) return a;
            t = uv(t);
          }
        return e;
      }
      t = a, a = t.parentNode;
    }
    return null;
  }
  function qu(t) {
    if (t = t[te] || t[xu]) {
      var e = t.tag;
      if (e === 5 || e === 6 || e === 13 || e === 31 || e === 26 || e === 27 || e === 3)
        return t;
    }
    return null;
  }
  function gi(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t.stateNode;
    throw Error(N(33));
  }
  function hu(t) {
    var e = t[Gh];
    return e || (e = t[Gh] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), e;
  }
  function Jt(t) {
    t[Pi] = !0;
  }
  function Hv(t) {
    t[Ec] = void 0;
  }
  var xv = /* @__PURE__ */ new Set(), qv = {};
  function Rn(t, e) {
    zu(t, e), zu(t + "Capture", e);
  }
  function zu(t, e) {
    for (qv[t] = e, t = 0; t < e.length; t++)
      xv.add(e[t]);
  }
  var iS = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), Qh = {}, Xh = {};
  function oS(t) {
    return Kf.call(Xh, t) ? !0 : Kf.call(Qh, t) ? !1 : iS.test(t) ? Xh[t] = !0 : (Qh[t] = !0, !1);
  }
  var it = !1;
  function Vh() {
    var t = it;
    return it = !1, t;
  }
  function ec(t, e, a) {
    if (oS(e))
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
  function qo(t, e, a) {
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
  function $a(t, e, a, l) {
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
  function qe(t) {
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
  function Lv(t) {
    var e = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (e === "checkbox" || e === "radio");
  }
  function cS(t, e, a) {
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
  function Jf(t) {
    if (!t._valueTracker) {
      var e = Lv(t) ? "checked" : "value";
      t._valueTracker = cS(
        t,
        e,
        "" + t[e]
      );
    }
  }
  function jv(t) {
    if (!t) return !1;
    var e = t._valueTracker;
    if (!e) return !0;
    var a = e.getValue(), l = "";
    return t && (l = Lv(t) ? t.checked ? "true" : "false" : t.value), t = l, t !== a ? (e.setValue(t), !0) : !1;
  }
  var sS = /[\n"\\]/g;
  function ea(t) {
    return t.replace(
      sS,
      function(e) {
        return "\\" + e.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function Wf(t, e, a, l, n, u, i, o) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), e != null ? i === "number" ? (e === 0 && t.value === "" || t.value != e) && (t.value = "" + qe(e)) : t.value !== "" + qe(e) && (t.value = "" + qe(e)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), e != null ? i === "number" && t.value == e ? df(t, qe(t.value)) : df(t, qe(e)) : a != null ? df(t, qe(a)) : l != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), o != null && typeof o != "function" && typeof o != "symbol" && typeof o != "boolean" ? t.name = "" + qe(o) : t.removeAttribute("name");
  }
  function Yv(t, e, a, l, n, u, i, o) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), e != null || a != null) {
      if (!(u !== "submit" && u !== "reset" || e != null)) {
        Jf(t);
        return;
      }
      a = a != null ? "" + qe(a) : "", e = e != null ? "" + qe(e) : a, o || e === t.value || (t.value = e), t.defaultValue = e;
    }
    l = l ?? n, l = typeof l != "function" && typeof l != "symbol" && !!l, t.checked = o ? t.checked : !!l, t.defaultChecked = !!l, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), Jf(t);
  }
  function df(t, e) {
    t.defaultValue !== "" + e && (t.defaultValue = "" + e);
  }
  function pu(t, e, a, l) {
    if (t = t.options, e) {
      e = {};
      for (var n = 0; n < a.length; n++)
        e["$" + a[n]] = !0;
      for (a = 0; a < t.length; a++)
        n = e.hasOwnProperty("$" + t[a].value), t[a].selected !== n && (t[a].selected = n), n && l && (t[a].defaultSelected = !0);
    } else {
      for (a = "" + qe(a), e = null, n = 0; n < t.length; n++) {
        if (t[n].value === a) {
          t[n].selected = !0, l && (t[n].defaultSelected = !0);
          return;
        }
        e !== null || t[n].disabled || (e = t[n]);
      }
      e !== null && (e.selected = !0);
    }
  }
  function Gv(t, e, a) {
    if (e != null && (e = "" + qe(e), e !== t.value && (t.value = e), a == null)) {
      t.defaultValue !== e && (t.defaultValue = e);
      return;
    }
    t.defaultValue = a != null ? "" + qe(a) : "";
  }
  function Qv(t, e, a, l) {
    if (e == null) {
      if (l != null) {
        if (a != null) throw Error(N(92));
        if (vi(l)) {
          if (1 < l.length) throw Error(N(93));
          l = l[0];
        }
        a = l;
      }
      a == null && (a = ""), e = a;
    }
    a = qe(e), t.defaultValue = a, l = t.textContent, l === a && l !== "" && l !== null && (t.value = l), Jf(t);
  }
  function Ou(t, e) {
    if (e) {
      var a = t.firstChild;
      if (a && a === t.lastChild && a.nodeType === 3) {
        a.nodeValue = e;
        return;
      }
    }
    t.textContent = e;
  }
  var fS = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function Zh(t, e, a) {
    var l = e.indexOf("--") === 0;
    a == null || typeof a == "boolean" || a === "" ? l ? t.setProperty(e, "") : e === "float" ? t.cssFloat = "" : t[e] = "" : l ? t.setProperty(e, a) : typeof a != "number" || a === 0 || fS.has(e) ? e === "float" ? t.cssFloat = a : t[e] = ("" + a).trim() : t[e] = a + "px";
  }
  function Xv(t, e, a) {
    if (e != null && typeof e != "object")
      throw Error(N(62));
    if (t = t.style, a != null) {
      for (var l in a)
        !a.hasOwnProperty(l) || e != null && e.hasOwnProperty(l) || (l.indexOf("--") === 0 ? t.setProperty(l, "") : l === "float" ? t.cssFloat = "" : t[l] = "", it = !0);
      for (var n in e)
        l = e[n], e.hasOwnProperty(n) && a[n] !== l && (Zh(t, n, l), it = !0);
    } else
      for (var u in e)
        e.hasOwnProperty(u) && Zh(t, u, e[u]);
  }
  function td(t) {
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
  var rS = /* @__PURE__ */ new Map([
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
  ]), dS = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function ac(t) {
    return dS.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function Aa() {
  }
  var Ff = null;
  function ed(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var uu = null, vu = null;
  function $h(t) {
    var e = qu(t);
    if (e && (t = e.stateNode)) {
      var a = t[Be] || null;
      t: switch (t = e.stateNode, e.type) {
        case "input":
          if (Wf(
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
              'input[name="' + ea(
                "" + e
              ) + '"][type="radio"]'
            ), e = 0; e < a.length; e++) {
              var l = a[e];
              if (l !== t && l.form === t.form) {
                var n = l[Be] || null;
                if (!n) throw Error(N(90));
                Wf(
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
              l = a[e], l.form === t.form && jv(l);
          }
          break t;
        case "textarea":
          Gv(t, a.value, a.defaultValue);
          break t;
        case "select":
          e = a.value, e != null && pu(t, !!a.multiple, e, !1);
      }
    }
  }
  var mf = !1;
  function Vv(t, e, a) {
    if (mf) return t(e, a);
    mf = !0;
    try {
      var l = t(e);
      return l;
    } finally {
      if (mf = !1, (uu !== null || vu !== null) && (fs(), uu && (e = uu, t = vu, vu = uu = null, $h(e), t)))
        for (e = 0; e < t.length; e++) $h(t[e]);
    }
  }
  function Ri(t, e) {
    var a = t.stateNode;
    if (a === null) return null;
    var l = a[Be] || null;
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
  var Pa = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), If = !1;
  if (Pa)
    try {
      Wn = {}, Object.defineProperty(Wn, "passive", {
        get: function() {
          If = !0;
        }
      }), window.addEventListener("test", Wn, Wn), window.removeEventListener("test", Wn, Wn);
    } catch {
      If = !1;
    }
  var Wn, Dl = null, ad = null, lc = null;
  function Zv() {
    if (lc) return lc;
    var t, e = ad, a = e.length, l, n = "value" in Dl ? Dl.value : Dl.textContent, u = n.length;
    for (t = 0; t < a && e[t] === n[t]; t++) ;
    var i = a - t;
    for (l = 1; l <= i && e[a - l] === n[u - l]; l++) ;
    return lc = n.slice(t, 1 < l ? 1 - l : void 0);
  }
  function nc(t) {
    var e = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && e === 13 && (t = 13)) : t = e, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function Lo() {
    return !0;
  }
  function Kh() {
    return !1;
  }
  function Ne(t) {
    function e(a, l, n, u, i) {
      this._reactName = a, this._targetInst = n, this.type = l, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var o in t)
        t.hasOwnProperty(o) && (a = t[o], this[o] = a ? a(u) : u[o]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? Lo : Kh, this.isPropagationStopped = Kh, this;
    }
    return gt(e.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var a = this.nativeEvent;
        a && (a.preventDefault ? a.preventDefault() : typeof a.returnValue != "unknown" && (a.returnValue = !1), this.isDefaultPrevented = Lo);
      },
      stopPropagation: function() {
        var a = this.nativeEvent;
        a && (a.stopPropagation ? a.stopPropagation() : typeof a.cancelBubble != "unknown" && (a.cancelBubble = !0), this.isPropagationStopped = Lo);
      },
      persist: function() {
      },
      isPersistent: Lo
    }), e;
  }
  var Fl = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, Fc = Ne(Fl), to = gt({}, Fl, { view: 0, detail: 0 }), mS = Ne(to), hf, pf, fi, Ic = gt({}, to, {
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
    getModifierState: ld,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== fi && (fi && t.type === "mousemove" ? (hf = t.screenX - fi.screenX, pf = t.screenY - fi.screenY) : pf = hf = 0, fi = t), hf);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : pf;
    }
  }), Jh = Ne(Ic), hS = gt({}, Ic, { dataTransfer: 0 }), pS = Ne(hS), vS = gt({}, to, { relatedTarget: 0 }), vf = Ne(vS), gS = gt({}, Fl, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), yS = Ne(gS), bS = gt({}, Fl, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), SS = Ne(bS), NS = gt({}, Fl, { data: 0 }), Wh = Ne(NS), wS = {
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
  }, TS = {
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
  }, ES = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function zS(t) {
    var e = this.nativeEvent;
    return e.getModifierState ? e.getModifierState(t) : (t = ES[t]) ? !!e[t] : !1;
  }
  function ld() {
    return zS;
  }
  var OS = gt({}, to, {
    key: function(t) {
      if (t.key) {
        var e = wS[t.key] || t.key;
        if (e !== "Unidentified") return e;
      }
      return t.type === "keypress" ? (t = nc(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? TS[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: ld,
    charCode: function(t) {
      return t.type === "keypress" ? nc(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? nc(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), kS = Ne(OS), CS = gt({}, Ic, {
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
  }), Fh = Ne(CS), _S = gt({}, Fl, { submitter: 0 }), AS = Ne(_S), DS = gt({}, to, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: ld
  }), MS = Ne(DS), BS = gt({}, Fl, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), RS = Ne(BS), US = gt({}, Ic, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), HS = Ne(US), xS = gt({}, Fl, {
    newState: 0,
    oldState: 0,
    source: 0
  }), qS = Ne(xS), LS = [9, 13, 27, 32], nd = Pa && "CompositionEvent" in window, Si = null;
  Pa && "documentMode" in document && (Si = document.documentMode);
  var jS = Pa && "TextEvent" in window && !Si, $v = Pa && (!nd || Si && 8 < Si && 11 >= Si), Ih = " ", Ph = !1;
  function Kv(t, e) {
    switch (t) {
      case "keyup":
        return LS.indexOf(e.keyCode) !== -1;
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
  function Jv(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var iu = !1;
  function YS(t, e) {
    switch (t) {
      case "compositionend":
        return Jv(e);
      case "keypress":
        return e.which !== 32 ? null : (Ph = !0, Ih);
      case "textInput":
        return t = e.data, t === Ih && Ph ? null : t;
      default:
        return null;
    }
  }
  function GS(t, e) {
    if (iu)
      return t === "compositionend" || !nd && Kv(t, e) ? (t = Zv(), lc = ad = Dl = null, iu = !1, t) : null;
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
        return $v && e.locale !== "ko" ? null : e.data;
      default:
        return null;
    }
  }
  var QS = {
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
  function tp(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e === "input" ? !!QS[t.type] : e === "textarea";
  }
  function Wv(t, e, a, l) {
    uu ? vu ? vu.push(l) : vu = [l] : uu = l, e = Zc(e, "onChange"), 0 < e.length && (a = new Fc(
      "onChange",
      "change",
      null,
      a,
      l
    ), t.push({ event: a, listeners: e }));
  }
  var Ni = null, Ui = null;
  function XS(t) {
    Vy(t, 0);
  }
  function Pc(t) {
    var e = gi(t);
    if (jv(e)) return t;
  }
  function ep(t, e) {
    if (t === "change") return e;
  }
  var Fv = !1;
  Pa && (Pa ? (Yo = "oninput" in document, Yo || (gf = document.createElement("div"), gf.setAttribute("oninput", "return;"), Yo = typeof gf.oninput == "function"), jo = Yo) : jo = !1, Fv = jo && (!document.documentMode || 9 < document.documentMode));
  var jo, Yo, gf;
  function ap() {
    Ni && (Ni.detachEvent("onpropertychange", Iv), Ui = Ni = null);
  }
  function Iv(t) {
    if (t.propertyName === "value" && Pc(Ui)) {
      var e = [];
      Wv(
        e,
        Ui,
        t,
        ed(t)
      ), Vv(XS, e);
    }
  }
  function VS(t, e, a) {
    t === "focusin" ? (ap(), Ni = e, Ui = a, Ni.attachEvent("onpropertychange", Iv)) : t === "focusout" && ap();
  }
  function ZS(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return Pc(Ui);
  }
  function $S(t, e) {
    if (t === "click") return Pc(e);
  }
  function KS(t, e) {
    if (t === "input" || t === "change")
      return Pc(e);
  }
  function JS(t, e) {
    return t === e && (t !== 0 || 1 / t === 1 / e) || t !== t && e !== e;
  }
  var Ze = typeof Object.is == "function" ? Object.is : JS;
  function Hi(t, e) {
    if (Ze(t, e)) return !0;
    if (typeof t != "object" || t === null || typeof e != "object" || e === null)
      return !1;
    var a = Object.keys(t), l = Object.keys(e);
    if (a.length !== l.length) return !1;
    for (l = 0; l < a.length; l++) {
      var n = a[l];
      if (!Kf.call(e, n) || !Ze(t[n], e[n]))
        return !1;
    }
    return !0;
  }
  function Pf(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function lp(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function np(t, e) {
    var a = lp(t);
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
      a = lp(a);
    }
  }
  function Pv(t, e) {
    return t && e ? t === e ? !0 : t && t.nodeType === 3 ? !1 : e && e.nodeType === 3 ? Pv(t, e.parentNode) : "contains" in t ? t.contains(e) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(e) & 16) : !1 : !1;
  }
  function tg(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var e = Pf(t.document); e instanceof t.HTMLIFrameElement; ) {
      try {
        var a = typeof e.contentWindow.location.href == "string";
      } catch {
        a = !1;
      }
      if (a) t = e.contentWindow;
      else break;
      e = Pf(t.document);
    }
    return e;
  }
  function ud(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e && (e === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || e === "textarea" || t.contentEditable === "true");
  }
  var WS = Pa && "documentMode" in document && 11 >= document.documentMode, ou = null, tr = null, wi = null, er = !1;
  function up(t, e, a) {
    var l = a.window === a ? a.document : a.nodeType === 9 ? a : a.ownerDocument;
    er || ou == null || ou !== Pf(l) || (l = ou, "selectionStart" in l && ud(l) ? l = { start: l.selectionStart, end: l.selectionEnd } : (l = (l.ownerDocument && l.ownerDocument.defaultView || window).getSelection(), l = {
      anchorNode: l.anchorNode,
      anchorOffset: l.anchorOffset,
      focusNode: l.focusNode,
      focusOffset: l.focusOffset
    }), wi && Hi(wi, l) || (wi = l, l = Zc(tr, "onSelect"), 0 < l.length && (e = new Fc(
      "onSelect",
      "select",
      null,
      e,
      a
    ), t.push({ event: e, listeners: l }), e.target = ou)));
  }
  function mn(t, e) {
    var a = {};
    return a[t.toLowerCase()] = e.toLowerCase(), a["Webkit" + t] = "webkit" + e, a["Moz" + t] = "moz" + e, a;
  }
  var cu = {
    animationend: mn("Animation", "AnimationEnd"),
    animationiteration: mn("Animation", "AnimationIteration"),
    animationstart: mn("Animation", "AnimationStart"),
    transitionrun: mn("Transition", "TransitionRun"),
    transitionstart: mn("Transition", "TransitionStart"),
    transitioncancel: mn("Transition", "TransitionCancel"),
    transitionend: mn("Transition", "TransitionEnd")
  }, yf = {}, eg = {};
  Pa && (eg = document.createElement("div").style, "AnimationEvent" in window || (delete cu.animationend.animation, delete cu.animationiteration.animation, delete cu.animationstart.animation), "TransitionEvent" in window || delete cu.transitionend.transition);
  function Un(t) {
    if (yf[t]) return yf[t];
    if (!cu[t]) return t;
    var e = cu[t], a;
    for (a in e)
      if (e.hasOwnProperty(a) && a in eg)
        return yf[t] = e[a];
    return t;
  }
  var ag = Un("animationend"), lg = Un("animationiteration"), ng = Un("animationstart"), FS = Un("transitionrun"), IS = Un("transitionstart"), PS = Un("transitioncancel"), ug = Un("transitionend"), ig = /* @__PURE__ */ new Map(), ar = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  ar.push("scrollEnd");
  function va(t, e) {
    ig.set(t, e), Rn(e, [t]);
  }
  var tN = 0;
  function tl(t, e) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (e.autoName !== null) return e.autoName;
    t = pa.identifierPrefix;
    var a = tN++;
    return t = "_" + t + "t_" + a.toString(32) + "_", e.autoName = t;
  }
  function ip(t) {
    if (t == null || typeof t == "string")
      return t;
    var e = null, a = Tu;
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
  function il(t, e) {
    return t = ip(t), e = ip(e), e == null ? t === "auto" ? null : t : e === "auto" ? null : e;
  }
  var zc = typeof reportError == "function" ? reportError : function(t) {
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
  }, Ie = [], su = 0, id = 0;
  function ts() {
    for (var t = su, e = id = su = 0; e < t; ) {
      var a = Ie[e];
      Ie[e++] = null;
      var l = Ie[e];
      Ie[e++] = null;
      var n = Ie[e];
      Ie[e++] = null;
      var u = Ie[e];
      if (Ie[e++] = null, l !== null && n !== null) {
        var i = l.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), l.pending = n;
      }
      u !== 0 && og(a, n, u);
    }
  }
  function es(t, e, a, l) {
    Ie[su++] = t, Ie[su++] = e, Ie[su++] = a, Ie[su++] = l, id |= l, t.lanes |= l, t = t.alternate, t !== null && (t.lanes |= l);
  }
  function od(t, e, a, l) {
    return es(t, e, a, l), Oc(t);
  }
  function Hn(t, e) {
    return es(t, null, null, e), Oc(t);
  }
  function og(t, e, a) {
    t.lanes |= a;
    var l = t.alternate;
    l !== null && (l.lanes |= a);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= a, l = u.alternate, l !== null && (l.childLanes |= a), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && e !== null && (n = 31 - Xe(a), t = u.hiddenUpdates, l = t[n], l === null ? t[n] = [e] : l.push(e), e.lane = a | 536870912), u) : null;
  }
  function Oc(t) {
    if (50 < Mi)
      throw Mi = 0, hc = null, Error(N(185));
    for (var e = t.return; e !== null; )
      t = e, e = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var fu = {};
  function eN(t, e, a, l) {
    this.tag = t, this.key = a, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = e, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = l, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function Ae(t, e, a, l) {
    return new eN(t, e, a, l);
  }
  function cd(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function Fa(t, e) {
    var a = t.alternate;
    return a === null ? (a = Ae(
      t.tag,
      e,
      t.key,
      t.mode
    ), a.elementType = t.elementType, a.type = t.type, a.stateNode = t.stateNode, a.alternate = t, t.alternate = a) : (a.pendingProps = e, a.type = t.type, a.flags = 0, a.subtreeFlags = 0, a.deletions = null), a.flags = t.flags & 1206910976, a.childLanes = t.childLanes, a.lanes = t.lanes, a.child = t.child, a.memoizedProps = t.memoizedProps, a.memoizedState = t.memoizedState, a.updateQueue = t.updateQueue, e = t.dependencies, a.dependencies = e === null ? null : { lanes: e.lanes, firstContext: e.firstContext }, a.sibling = t.sibling, a.index = t.index, a.ref = t.ref, a.refCleanup = t.refCleanup, a;
  }
  function cg(t, e) {
    t.flags &= 1206910978;
    var a = t.alternate;
    return a === null ? (t.childLanes = 0, t.lanes = e, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = a.childLanes, t.lanes = a.lanes, t.child = a.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = a.memoizedProps, t.memoizedState = a.memoizedState, t.updateQueue = a.updateQueue, t.type = a.type, e = a.dependencies, t.dependencies = e === null ? null : {
      lanes: e.lanes,
      firstContext: e.firstContext
    }), t;
  }
  function uc(t, e, a, l, n, u) {
    var i = 0;
    if (l = t, typeof l == "function") cd(l) && (i = 1);
    else if (typeof l == "string")
      i = kw(
        t,
        a,
        Ba.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (l) {
        case Qf:
          return t = Ae(31, a, e, n), t.elementType = Qf, t.lanes = u, t;
        case lu:
          return Nn(a.children, n, u, e);
        case zv:
          i = 8, n |= 24;
          break;
        case jf:
          return t = Ae(12, a, e, n | 2), t.elementType = jf, t.lanes = u, t;
        case Yf:
          return t = Ae(13, a, e, n), t.elementType = Yf, t.lanes = u, t;
        case Gf:
          return t = Ae(19, a, e, n), t.elementType = Gf, t.lanes = u, t;
        case Gb:
        case Xf:
          return t = n | 32, t = Ae(30, a, e, t), t.elementType = Xf, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof l == "object" && l !== null)
            switch (l.$$typeof) {
              case _a:
                i = 10;
                break t;
              case Ov:
                i = 9;
                break t;
              case Jr:
                i = 11;
                break t;
              case Wr:
                i = 14;
                break t;
              case kl:
                i = 16, l = null;
                break t;
            }
          i = 29, a = Error(
            N(130, t === null ? "null" : typeof t, "")
          ), l = null;
      }
    return e = Ae(i, a, e, n), e.elementType = t, e.type = l, e.lanes = u, e;
  }
  function Nn(t, e, a, l) {
    return t = Ae(7, t, l, e), t.lanes = a, t;
  }
  function bf(t, e, a) {
    return t = Ae(6, t, null, e), t.lanes = a, t;
  }
  function sg(t) {
    var e = Ae(18, null, null, 0);
    return e.stateNode = t, e;
  }
  function Sf(t, e, a) {
    return e = Ae(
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
  var op = /* @__PURE__ */ new WeakMap();
  function aa(t, e) {
    if (typeof t == "object" && t !== null) {
      var a = op.get(t);
      return a !== void 0 ? a : (e = {
        value: t,
        source: e,
        stack: Lh(e)
      }, op.set(t, e), e);
    }
    return {
      value: t,
      source: e,
      stack: Lh(e)
    };
  }
  var ru = [], du = 0, kc = null, xi = 0, Pe = [], ta = 0, Zl = null, Da = 1, Ma = "";
  function Ja(t, e) {
    ru[du++] = xi, ru[du++] = kc, kc = t, xi = e;
  }
  function fg(t, e, a) {
    Pe[ta++] = Da, Pe[ta++] = Ma, Pe[ta++] = Zl, Zl = t;
    var l = Da;
    t = Ma;
    var n = 32 - Xe(l) - 1;
    l &= ~(1 << n), a += 1;
    var u = 32 - Xe(e) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (l & (1 << i) - 1).toString(32), l >>= i, n -= i, Da = 1 << 32 - Xe(e) + n | a << n | l, Ma = u + t;
    } else
      Da = 1 << u | a << n | l, Ma = t;
  }
  function as(t) {
    t.return !== null && (Ja(t, 1), fg(t, 1, 0));
  }
  function sd(t) {
    for (; t === kc; )
      kc = ru[--du], ru[du] = null, xi = ru[--du], ru[du] = null;
    for (; t === Zl; )
      Zl = Pe[--ta], Pe[ta] = null, Ma = Pe[--ta], Pe[ta] = null, Da = Pe[--ta], Pe[ta] = null;
  }
  function rg(t, e) {
    Pe[ta++] = Da, Pe[ta++] = Ma, Pe[ta++] = Zl, Da = e.id, Ma = e.overflow, Zl = t;
  }
  var Wt = null, Tt = null, J = !1, xl = null, la = !1, lr = Error(N(519));
  function $l(t) {
    var e = Error(
      N(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw qi(aa(e, t)), lr;
  }
  function cp(t) {
    var e = t.stateNode, a = t.type, l = t.memoizedProps;
    switch (e[te] = t, e[Be] = l, a) {
      case "dialog":
        P("cancel", e), P("close", e);
        break;
      case "iframe":
      case "object":
      case "embed":
        P("load", e);
        break;
      case "video":
      case "audio":
        for (a = 0; a < Gi.length; a++)
          P(Gi[a], e);
        break;
      case "source":
        P("error", e);
        break;
      case "img":
      case "image":
      case "link":
        P("error", e), P("load", e);
        break;
      case "details":
        P("toggle", e);
        break;
      case "input":
        P("invalid", e), Yv(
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
        P("invalid", e);
        break;
      case "textarea":
        P("invalid", e), Qv(e, l.value, l.defaultValue, l.children);
    }
    a = l.children, typeof a != "string" && typeof a != "number" && typeof a != "bigint" || e.textContent === "" + a || l.suppressHydrationWarning === !0 || $y(e.textContent, a) ? (l.popover != null && (P("beforetoggle", e), P("toggle", e)), l.onScroll != null && P("scroll", e), l.onScrollEnd != null && P("scrollend", e), l.onClick != null && (e.onclick = Aa), e = !0) : e = !1, e || $l(t, !0);
  }
  function Cc(t) {
    for (Wt = t.return; Wt; )
      switch (Wt.tag) {
        case 5:
        case 31:
        case 13:
          la = !1;
          return;
        case 27:
        case 3:
          la = !0;
          return;
        default:
          Wt = Wt.return;
      }
  }
  function Fn(t) {
    if (t !== Wt) return !1;
    if (!J) return Cc(t), J = !0, !1;
    var e = t.tag, a;
    if ((a = e !== 3 && e !== 27) && ((a = e === 5) && (a = t.type, a = !(a !== "form" && a !== "button") || Yr(t.type, t.memoizedProps)), a = !a), a && Tt && $l(t), Cc(t), e === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      Tt = nv(t);
    } else if (e === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      Tt = nv(t);
    } else
      e === 27 ? (e = Tt, Il(t.type) ? (t = Vr, Vr = null, Tt = t) : Tt = e) : Tt = Wt ? na(t.stateNode.nextSibling) : null;
    return !0;
  }
  function zn() {
    Tt = Wt = null, J = !1;
  }
  function Nf() {
    var t = xl;
    return t !== null && (Ce === null ? Ce = t : Ce.push.apply(
      Ce,
      t
    ), xl = null), t;
  }
  function qi(t) {
    xl === null ? xl = [t] : xl.push(t);
  }
  var nr = Ha(null), xn = null, Wa = null;
  function Ml(t, e, a) {
    Et(nr, e._currentValue), e._currentValue = a;
  }
  function Ia(t) {
    t._currentValue = nr.current, ae(nr);
  }
  function ic(t, e, a) {
    for (; t !== null; ) {
      var l = t.alternate;
      if ((t.childLanes & e) !== e ? (t.childLanes |= e, l !== null && (l.childLanes |= e)) : l !== null && (l.childLanes & e) !== e && (l.childLanes |= e), t === a) break;
      t = t.return;
    }
  }
  function ur(t, e, a, l) {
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
              u.lanes |= a, o = u.alternate, o !== null && (o.lanes |= a), ic(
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
        i.lanes |= a, u = i.alternate, u !== null && (u.lanes |= a), ic(i, a, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= a, i = n.alternate, i !== null && (i.lanes |= a), ic(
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
  function On(t, e, a, l) {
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
          Ze(n.pendingProps.value, i.value) || (t !== null ? t.push(o) : t = [o]);
        }
      } else if (n === Sc.current) {
        if (i = n.alternate, i === null) throw Error(N(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(Ru) : t = [Ru]);
      }
      n = n.return;
    }
    return t !== null && ur(
      e,
      t,
      a,
      l
    ), e.flags |= 262144, t !== null;
  }
  function _c(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!Ze(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function kn(t) {
    xn = t, Wa = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function ee(t) {
    return dg(xn, t);
  }
  function Go(t, e) {
    return xn === null && kn(t), dg(t, e);
  }
  function dg(t, e) {
    var a = e._currentValue;
    if (e = { context: e, memoizedValue: a, next: null }, Wa === null) {
      if (t === null) throw Error(N(308));
      Wa = e, t.dependencies = { lanes: 0, firstContext: e }, t.flags |= 524288;
    } else Wa = Wa.next = e;
    return a;
  }
  var aN = typeof AbortController < "u" ? AbortController : function() {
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
  }, lN = Xt.unstable_scheduleCallback, nN = Xt.unstable_NormalPriority, jt = {
    $$typeof: _a,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function fd() {
    return {
      controller: new aN(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function eo(t) {
    t.refCount--, t.refCount === 0 && lN(nN, function() {
      t.controller.abort();
    });
  }
  function sp(t, e) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var a = t.transitionTypes;
      for (a === null && (a = t.transitionTypes = []), t = 0; t < e.length; t++) {
        var l = e[t];
        a.indexOf(l) === -1 && a.push(l);
      }
    }
  }
  var yi = null;
  function uN(t) {
    var e = t.transitionTypes;
    return t.transitionTypes = null, e;
  }
  var Ti = null, ir = 0, Cn = 0, gu = null;
  function iN(t, e) {
    if (Ti === null) {
      var a = Ti = [];
      ir = 0, Cn = qd(), gu = {
        status: "pending",
        value: void 0,
        then: function(l) {
          a.push(l);
        }
      };
    }
    return ir++, e.then(fp, fp), e;
  }
  function fp() {
    if (--ir === 0 && (yi = null, Ti !== null)) {
      gu !== null && (gu.status = "fulfilled");
      var t = Ti;
      Ti = null, Cn = 0, gu = null;
      for (var e = 0; e < t.length; e++) (0, t[e])();
    }
  }
  function oN(t, e) {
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
  var rp = G.S;
  G.S = function(t, e) {
    if (Ay = Ge(), typeof e == "object" && e !== null && typeof e.then == "function" && iN(t, e), yi !== null)
      for (var a = Du; a !== null; )
        sp(a, yi), a = a.next;
    if (a = t.types, a !== null) {
      for (var l = Du; l !== null; )
        sp(l, a), l = l.next;
      if (Cn !== 0) {
        l = yi, l === null && (l = yi = []);
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.indexOf(u) === -1 && l.push(u);
        }
      }
    }
    rp !== null && rp(t, e);
  };
  var wn = Ha(null);
  function rd() {
    var t = wn.current;
    return t !== null ? t : vt.pooledCache;
  }
  function oc(t, e) {
    e === null ? Et(wn, wn.current) : Et(wn, e.pool);
  }
  function mg() {
    var t = rd();
    return t === null ? null : { parent: jt._currentValue, pool: t };
  }
  var Lu = Error(N(460)), dd = Error(N(474)), ls = Error(N(542)), Ac = { then: function() {
  } };
  function dp(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function hg(t, e, a) {
    switch (a = t[a], a === void 0 ? t.push(e) : a !== e && (e.then(Aa, Aa), e = a), e.status) {
      case "fulfilled":
        return e.value;
      case "rejected":
        throw t = e.reason, hp(t), t === void 0 && !("reason" in e) ? Error(N(600)) : t;
      default:
        if (typeof e.status == "string") e.then(Aa, Aa);
        else {
          if (t = vt, t !== null && 100 < t.shellSuspendCounter)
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
            throw t = e.reason, hp(t), t;
        }
        throw Tn = e, Lu;
    }
  }
  function vn(t) {
    try {
      var e = t._init;
      return e(t._payload);
    } catch (a) {
      throw a !== null && typeof a == "object" && typeof a.then == "function" ? (Tn = a, Lu) : a;
    }
  }
  var Tn = null;
  function mp() {
    if (Tn === null) throw Error(N(459));
    var t = Tn;
    return Tn = null, t;
  }
  function hp(t) {
    if (t === Lu || t === ls)
      throw Error(N(483));
  }
  var yu = null, Li = 0;
  function Qo(t) {
    var e = Li;
    return Li += 1, yu === null && (yu = []), hg(yu, t, e);
  }
  function El(t, e) {
    e = e.props.ref, t.ref = e !== void 0 ? e : null;
  }
  function Xo(t, e) {
    throw e.$$typeof === Yb ? Error(N(525)) : (t = Object.prototype.toString.call(e), Error(
      N(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(e).join(", ") + "}" : t
      )
    ));
  }
  function pg(t) {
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
      return m = Fa(m, r), m.index = 0, m.sibling = null, m;
    }
    function u(m, r, v) {
      return m.index = v, t ? (v = m.alternate, v !== null ? (v = v.index, v < r ? (m.flags |= 2, r) : v) : (m.flags |= 134217730, r)) : (m.flags |= 1048576, r);
    }
    function i(m) {
      return t && m.alternate === null && (m.flags |= 134217730), m;
    }
    function o(m, r, v, y) {
      return r === null || r.tag !== 6 ? (r = bf(v, m.mode, y), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function c(m, r, v, y) {
      var C = v.type;
      return C === lu ? (m = f(
        m,
        r,
        v.props.children,
        y,
        v.key
      ), El(m, v), m) : r !== null && (r.elementType === C || typeof C == "object" && C !== null && C.$$typeof === kl && vn(C) === r.type) ? (r = n(r, v.props), El(r, v), r.return = m, r) : (r = uc(
        v.type,
        v.key,
        v.props,
        null,
        m.mode,
        y
      ), El(r, v), r.return = m, r);
    }
    function s(m, r, v, y) {
      return r === null || r.tag !== 4 || r.stateNode.containerInfo !== v.containerInfo || r.stateNode.implementation !== v.implementation ? (r = Sf(v, m.mode, y), r.return = m, r) : (r = n(r, v.children || []), r.return = m, r);
    }
    function f(m, r, v, y, C) {
      return r === null || r.tag !== 7 ? (r = Nn(
        v,
        m.mode,
        y,
        C
      ), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function p(m, r, v) {
      if (typeof r == "string" && r !== "" || typeof r == "number" || typeof r == "bigint")
        return r = bf(
          "" + r,
          m.mode,
          v
        ), r.return = m, r;
      if (typeof r == "object" && r !== null) {
        switch (r.$$typeof) {
          case Ro:
            return v = uc(
              r.type,
              r.key,
              r.props,
              null,
              m.mode,
              v
            ), El(v, r), v.return = m, v;
          case pi:
            return r = Sf(
              r,
              m.mode,
              v
            ), r.return = m, r;
          case kl:
            return r = vn(r), p(m, r, v);
        }
        if (vi(r) || si(r))
          return r = Nn(
            r,
            m.mode,
            v,
            null
          ), r.return = m, r;
        if (typeof r.then == "function")
          return p(m, Qo(r), v);
        if (r.$$typeof === _a)
          return p(
            m,
            Go(m, r),
            v
          );
        Xo(m, r);
      }
      return null;
    }
    function d(m, r, v, y) {
      var C = r !== null ? r.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return C !== null ? null : o(m, r, "" + v, y);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Ro:
            return v.key === C ? c(m, r, v, y) : null;
          case pi:
            return v.key === C ? s(m, r, v, y) : null;
          case kl:
            return v = vn(v), d(m, r, v, y);
        }
        if (vi(v) || si(v))
          return C !== null ? null : f(m, r, v, y, null);
        if (typeof v.then == "function")
          return d(
            m,
            r,
            Qo(v),
            y
          );
        if (v.$$typeof === _a)
          return d(
            m,
            r,
            Go(m, v),
            y
          );
        Xo(m, v);
      }
      return null;
    }
    function h(m, r, v, y, C) {
      if (typeof y == "string" && y !== "" || typeof y == "number" || typeof y == "bigint")
        return m = m.get(v) || null, o(r, m, "" + y, C);
      if (typeof y == "object" && y !== null) {
        switch (y.$$typeof) {
          case Ro:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, c(r, m, y, C);
          case pi:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, s(r, m, y, C);
          case kl:
            return y = vn(y), h(
              m,
              r,
              v,
              y,
              C
            );
        }
        if (vi(y) || si(y))
          return m = m.get(v) || null, f(r, m, y, C, null);
        if (typeof y.then == "function")
          return h(
            m,
            r,
            v,
            Qo(y),
            C
          );
        if (y.$$typeof === _a)
          return h(
            m,
            r,
            v,
            Go(r, y),
            C
          );
        Xo(r, y);
      }
      return null;
    }
    function b(m, r, v, y) {
      for (var C = null, x = null, O = r, M = r = 0, at = null; O !== null && M < v.length; M++) {
        O.index > M ? (at = O, O = null) : at = O.sibling;
        var D = d(
          m,
          O,
          v[M],
          y
        );
        if (D === null) {
          O === null && (O = at);
          break;
        }
        t && O && D.alternate === null && e(m, O), r = u(D, r, M), x === null ? C = D : x.sibling = D, x = D, O = at;
      }
      if (M === v.length)
        return a(m, O), J && Ja(m, M), C;
      if (O === null) {
        for (; M < v.length; M++)
          O = p(m, v[M], y), O !== null && (r = u(
            O,
            r,
            M
          ), x === null ? C = O : x.sibling = O, x = O);
        return J && Ja(m, M), C;
      }
      for (O = l(O); M < v.length; M++)
        at = h(
          O,
          m,
          M,
          v[M],
          y
        ), at !== null && (t && (D = at.alternate, D !== null && O.delete(D.key === null ? M : D.key)), r = u(
          at,
          r,
          M
        ), x === null ? C = at : x.sibling = at, x = at);
      return t && O.forEach(function(I) {
        return e(m, I);
      }), J && Ja(m, M), C;
    }
    function T(m, r, v, y) {
      if (v == null) throw Error(N(151));
      for (var C = null, x = null, O = r, M = r = 0, at = null, D = v.next(); O !== null && !D.done; M++, D = v.next()) {
        O.index > M ? (at = O, O = null) : at = O.sibling;
        var I = d(m, O, D.value, y);
        if (I === null) {
          O === null && (O = at);
          break;
        }
        t && O && I.alternate === null && e(m, O), r = u(I, r, M), x === null ? C = I : x.sibling = I, x = I, O = at;
      }
      if (D.done)
        return a(m, O), J && Ja(m, M), C;
      if (O === null) {
        for (; !D.done; M++, D = v.next())
          D = p(m, D.value, y), D !== null && (r = u(D, r, M), x === null ? C = D : x.sibling = D, x = D);
        return J && Ja(m, M), C;
      }
      for (O = l(O); !D.done; M++, D = v.next())
        D = h(O, m, M, D.value, y), D !== null && (t && (at = D.alternate, at !== null && O.delete(
          at.key === null ? M : at.key
        )), r = u(D, r, M), x === null ? C = D : x.sibling = D, x = D);
      return t && O.forEach(function(Ft) {
        return e(m, Ft);
      }), J && Ja(m, M), C;
    }
    function R(m, r, v, y) {
      if (typeof v == "object" && v !== null && v.type === lu && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Ro:
            t: {
              for (var C = v.key; r !== null; ) {
                if (r.key === C) {
                  if (C = v.type, C === lu) {
                    if (r.tag === 7) {
                      a(
                        m,
                        r.sibling
                      ), y = n(
                        r,
                        v.props.children
                      ), El(y, v), y.return = m, m = y;
                      break t;
                    }
                  } else if (r.elementType === C || typeof C == "object" && C !== null && C.$$typeof === kl && vn(C) === r.type) {
                    a(
                      m,
                      r.sibling
                    ), y = n(r, v.props), El(y, v), y.return = m, m = y;
                    break t;
                  }
                  a(m, r);
                  break;
                } else e(m, r);
                r = r.sibling;
              }
              v.type === lu ? (y = Nn(
                v.props.children,
                m.mode,
                y,
                v.key
              ), El(y, v), y.return = m, m = y) : (y = uc(
                v.type,
                v.key,
                v.props,
                null,
                m.mode,
                y
              ), El(y, v), y.return = m, m = y);
            }
            return i(m);
          case pi:
            t: {
              for (C = v.key; r !== null; ) {
                if (r.key === C)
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
              y = Sf(v, m.mode, y), y.return = m, m = y;
            }
            return i(m);
          case kl:
            return v = vn(v), R(
              m,
              r,
              v,
              y
            );
        }
        if (vi(v))
          return b(
            m,
            r,
            v,
            y
          );
        if (si(v)) {
          if (C = si(v), typeof C != "function") throw Error(N(150));
          return v = C.call(v), T(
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
            Qo(v),
            y
          );
        if (v.$$typeof === _a)
          return R(
            m,
            r,
            Go(m, v),
            y
          );
        Xo(m, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, r !== null && r.tag === 6 ? (a(m, r.sibling), y = n(r, v), y.return = m, m = y) : (a(m, r), y = bf(v, m.mode, y), y.return = m, m = y), i(m)) : a(m, r);
    }
    return function(m, r, v, y) {
      try {
        Li = 0;
        var C = R(
          m,
          r,
          v,
          y
        );
        return yu = null, C;
      } catch (O) {
        if (O === Lu || O === ls) throw O;
        var x = Ae(29, O, null, m.mode);
        return x.lanes = y, x.return = m, x;
      }
    };
  }
  var _n = pg(!0), vg = pg(!1), Cl = !1;
  function md(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function or(t, e) {
    t = t.updateQueue, e.updateQueue === t && (e.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function ql(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function Ll(t, e, a) {
    var l = t.updateQueue;
    if (l === null) return null;
    if (l = l.shared, (ot & 2) !== 0) {
      var n = l.pending;
      return n === null ? e.next = e : (e.next = n.next, n.next = e), l.pending = e, e = Oc(t), og(t, null, a), e;
    }
    return es(t, l, e, a), Oc(t);
  }
  function Ei(t, e, a) {
    if (e = e.updateQueue, e !== null && (e = e.shared, (a & 4194048) !== 0)) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Bv(t, a);
    }
  }
  function wf(t, e) {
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
  var cr = !1;
  function zi() {
    if (cr) {
      var t = gu;
      if (t !== null) throw t;
    }
  }
  function Oi(t, e, a, l) {
    cr = !1;
    var n = t.updateQueue;
    Cl = !1;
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
        if (h ? (et & d) === d : (l & d) === d) {
          d !== 0 && d === Cn && (cr = !0), f !== null && (f = f.next = {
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
                p = gt({}, p, d);
                break t;
              case 2:
                Cl = !0;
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
      f === null && (c = p), n.baseState = c, n.firstBaseUpdate = s, n.lastBaseUpdate = f, u === null && (n.shared.lanes = 0), Wl |= i, t.lanes = i, t.memoizedState = p;
    }
  }
  function gg(t, e) {
    if (typeof t != "function")
      throw Error(N(191, t));
    t.call(e);
  }
  function yg(t, e) {
    var a = t.callbacks;
    if (a !== null)
      for (t.callbacks = null, t = 0; t < a.length; t++)
        gg(a[t], e);
  }
  var Kl = Ha(null), Dc = Ha(0);
  function pp(t, e) {
    t = nl, Et(Dc, t), Et(Kl, e), nl = t | e.baseLanes;
  }
  function sr() {
    Et(Dc, nl), Et(Kl, Kl.current);
  }
  function hd() {
    nl = Dc.current, ae(Kl), ae(Dc);
  }
  var ue = Ha(null), re = null;
  function jl(t) {
    var e = t.alternate;
    Et(le, le.current & 1), Et(ue, t), re === null && (e === null || Kl.current !== null || e.memoizedState !== null) && (re = t);
  }
  function fr(t) {
    Et(le, le.current), Et(ue, t), re === null && (re = t);
  }
  function bg(t) {
    t.tag === 22 ? (Et(le, le.current), Et(ue, t), re === null && (re = t)) : Yl();
  }
  function Yl() {
    Et(le, le.current), Et(ue, ue.current);
  }
  function Le(t) {
    ae(ue), re === t && (re = null), ae(le);
  }
  var le = Ha(0);
  function ji(t, e) {
    Et(ue, ue.current), Et(le, e);
  }
  function pd(t) {
    ae(le), ae(ue), re === t && (re = null);
  }
  function Mc(t) {
    for (var e = t; e !== null; ) {
      if (e.tag === 13) {
        var a = e.memoizedState;
        if (a !== null && (a = a.dehydrated, a === null || Xr(a) || Gd(a)))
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
  var el = 0, $ = null, pt = null, Lt = null, Bc = !1, bu = !1, An = !1, Rc = 0, Yi = 0, Su = null, cN = 0;
  function Rt() {
    throw Error(N(321));
  }
  function vd(t, e) {
    if (e === null) return !1;
    for (var a = 0; a < e.length && a < t.length; a++)
      if (!Ze(t[a], e[a])) return !1;
    return !0;
  }
  function gd(t, e, a, l, n, u) {
    return el = u, $ = e, e.memoizedState = null, e.updateQueue = null, e.lanes = 0, G.H = t === null || t.memoizedState === null ? Wg : Fg, An = !1, u = a(l, n), An = !1, bu && (u = Ng(
      e,
      a,
      l,
      n
    )), Sg(t), u;
  }
  function Sg(t) {
    G.H = Uc;
    var e = pt !== null && pt.next !== null;
    if (el = 0, Lt = pt = $ = null, Bc = !1, Yi = 0, Su = null, e) throw Error(N(300));
    t === null || Yt || (t = t.dependencies, t !== null && _c(t) && (Yt = !0));
  }
  function Ng(t, e, a, l) {
    $ = t;
    var n = 0;
    do {
      if (bu && (Su = null), Yi = 0, bu = !1, 25 <= n) throw Error(N(301));
      if (n += 1, Lt = pt = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      G.H = vN, u = e(a, l);
    } while (bu);
    return u;
  }
  function sN() {
    var t = G.H, e = t.useState()[0];
    return e = typeof e.then == "function" ? ao(e) : e, t = t.useState()[0], (pt !== null ? pt.memoizedState : null) !== t && ($.flags |= 1024), e;
  }
  function yd() {
    var t = Rc !== 0;
    return Rc = 0, t;
  }
  function bd(t, e, a) {
    e.updateQueue = t.updateQueue, e.flags &= -2053, t.lanes &= ~a;
  }
  function Sd(t) {
    if (Bc) {
      for (t = t.memoizedState; t !== null; ) {
        var e = t.queue;
        e !== null && (e.pending = null), t = t.next;
      }
      Bc = !1;
    }
    el = 0, Lt = pt = $ = null, bu = !1, Yi = Rc = 0, Su = null;
  }
  function Se() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return Lt === null ? $.memoizedState = Lt = t : Lt = Lt.next = t, Lt;
  }
  function Ht() {
    if (pt === null) {
      var t = $.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = pt.next;
    var e = Lt === null ? $.memoizedState : Lt.next;
    if (e !== null)
      Lt = e, pt = t;
    else {
      if (t === null)
        throw $.alternate === null ? Error(N(467)) : Error(N(310));
      pt = t, t = {
        memoizedState: pt.memoizedState,
        baseState: pt.baseState,
        baseQueue: pt.baseQueue,
        queue: pt.queue,
        next: null
      }, Lt === null ? $.memoizedState = Lt = t : Lt = Lt.next = t;
    }
    return Lt;
  }
  function ns() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function ao(t) {
    var e = Yi;
    return Yi += 1, Su === null && (Su = []), t = hg(Su, t, e), e = $, (Lt === null ? e.memoizedState : Lt.next) === null && (e = e.alternate, G.H = e === null || e.memoizedState === null ? Wg : Fg), t;
  }
  function us(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return ao(t);
      if (t.$$typeof === Xb) return;
      if (t.$$typeof === _a) return ee(t);
    }
    throw Error(N(438, String(t)));
  }
  function Nd(t) {
    var e = null, a = $.updateQueue;
    if (a !== null && (e = a.memoCache), e == null) {
      var l = $.alternate;
      l !== null && (l = l.updateQueue, l !== null && (l = l.memoCache, l != null && (e = {
        data: l.data.map(function(n) {
          return n.slice();
        }),
        index: 0
      })));
    }
    if (e == null && (e = { data: [], index: 0 }), a === null && (a = ns(), $.updateQueue = a), a.memoCache = e, a = e.data[e.index], a === void 0)
      for (a = e.data[e.index] = Array(t), l = 0; l < t; l++)
        a[l] = Qb;
    return e.index++, a;
  }
  function al(t, e) {
    return typeof e == "function" ? e(t) : e;
  }
  function cc(t) {
    var e = Ht();
    return wd(e, pt, t);
  }
  function wd(t, e, a) {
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
        if (p !== s.lane ? (et & p) === p : (el & p) === p) {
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
            }), p === Cn && (f = !0);
          else if ((el & d) === d) {
            s = s.next, d === Cn && (f = !0);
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
            }, c === null ? (o = c = p, i = u) : c = c.next = p, $.lanes |= d, Wl |= d;
          p = s.action, An && a(u, p), u = s.hasEagerState ? s.eagerState : a(u, p);
        } else
          d = {
            lane: p,
            revertLane: s.revertLane,
            gesture: s.gesture,
            action: s.action,
            hasEagerState: s.hasEagerState,
            eagerState: s.eagerState,
            next: null
          }, c === null ? (o = c = d, i = u) : c = c.next = d, $.lanes |= p, Wl |= p;
        s = s.next;
      } while (s !== null && s !== e);
      if (c === null ? i = u : c.next = o, !Ze(u, t.memoizedState) && (Yt = !0, f && (a = gu, a !== null)))
        throw a;
      t.memoizedState = u, t.baseState = i, t.baseQueue = c, l.lastRenderedState = u;
    }
    return n === null && (l.lanes = 0), [t.memoizedState, l.dispatch];
  }
  function Tf(t) {
    var e = Ht(), a = e.queue;
    if (a === null) throw Error(N(311));
    a.lastRenderedReducer = t;
    var l = a.dispatch, n = a.pending, u = e.memoizedState;
    if (n !== null) {
      a.pending = null;
      var i = n = n.next;
      do
        u = t(u, i.action), i = i.next;
      while (i !== n);
      Ze(u, e.memoizedState) || (Yt = !0), e.memoizedState = u, e.baseQueue === null && (e.baseState = u), a.lastRenderedState = u;
    }
    return [u, l];
  }
  function wg(t, e, a) {
    var l = $, n = Ht(), u = J;
    if (u) {
      if (a === void 0) throw Error(N(407));
      a = a();
    } else a = e();
    var i = !Ze(
      (pt || n).memoizedState,
      a
    );
    if (i && (n.memoizedState = a, Yt = !0), n = n.queue, Td(zg.bind(null, l, n, t), [
      t
    ]), t = n.getSnapshot !== e || i || Lt !== null && (Lt.memoizedState.tag & 1) !== 0, ku(
      t ? 9 : 8,
      { destroy: void 0 },
      Eg.bind(null, l, n, a, e),
      null
    ), t) {
      if (l.flags |= 2048, vt === null) throw Error(N(349));
      u || (el & 127) !== 0 || Tg(l, e, a);
    }
    return a;
  }
  function Tg(t, e, a) {
    t.flags |= 16384, t = { getSnapshot: e, value: a }, e = $.updateQueue, e === null ? (e = ns(), $.updateQueue = e, e.stores = [t]) : (a = e.stores, a === null ? e.stores = [t] : a.push(t));
  }
  function Eg(t, e, a, l) {
    e.value = a, e.getSnapshot = l, Og(e) && kg(t);
  }
  function zg(t, e, a) {
    return a(function() {
      Og(e) && kg(t);
    });
  }
  function Og(t) {
    var e = t.getSnapshot;
    t = t.value;
    try {
      var a = e();
      return !Ze(t, a);
    } catch {
      return !0;
    }
  }
  function kg(t) {
    var e = Hn(t, 2);
    e !== null && De(e, t, 2);
  }
  function rr(t) {
    var e = Se();
    if (typeof t == "function") {
      var a = t;
      if (t = a(), An) {
        Al(!0);
        try {
          a();
        } finally {
          Al(!1);
        }
      }
    }
    return e.memoizedState = e.baseState = t, e.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: al,
      lastRenderedState: t
    }, e;
  }
  function Cg(t, e, a, l) {
    return t.baseState = a, wd(
      t,
      pt,
      typeof l == "function" ? l : al
    );
  }
  function fN(t, e, a, l, n) {
    if (os(t)) throw Error(N(485));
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
      G.T !== null ? a(!0) : u.isTransition = !1, l(u), a = e.pending, a === null ? (u.next = e.pending = u, _g(e, u)) : (u.next = a.next, e.pending = a.next = u);
    }
  }
  function _g(t, e) {
    var a = e.action, l = e.payload, n = t.state;
    if (e.isTransition) {
      var u = G.T, i = {};
      i.types = u !== null ? u.types : null, G.T = i;
      try {
        var o = a(n, l), c = G.S;
        c !== null && c(i, o), vp(t, e, o);
      } catch (s) {
        dr(t, e, s);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), G.T = u;
      }
    } else
      try {
        u = a(n, l), vp(t, e, u);
      } catch (s) {
        dr(t, e, s);
      }
  }
  function vp(t, e, a) {
    a !== null && typeof a == "object" && typeof a.then == "function" ? a.then(
      function(l) {
        gp(t, e, l);
      },
      function(l) {
        return dr(t, e, l);
      }
    ) : gp(t, e, a);
  }
  function gp(t, e, a) {
    e.status = "fulfilled", e.value = a, Ag(e), t.state = a, e = t.pending, e !== null && (a = e.next, a === e ? t.pending = null : (a = a.next, e.next = a, _g(t, a)));
  }
  function dr(t, e, a) {
    var l = t.pending;
    if (t.pending = null, l !== null) {
      l = l.next;
      do
        e.status = "rejected", e.reason = a, Ag(e), e = e.next;
      while (e !== l);
    }
    t.action = null;
  }
  function Ag(t) {
    t = t.listeners;
    for (var e = 0; e < t.length; e++) (0, t[e])();
  }
  function Dg(t, e) {
    return e;
  }
  function yp(t, e) {
    if (J) {
      var a = vt.formState;
      if (a !== null) {
        t: {
          var l = $;
          if (J) {
            if (Tt) {
              e: {
                for (var n = Tt, u = la; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break e;
                  }
                  if (n = na(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break e;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                Tt = na(
                  n.nextSibling
                ), l = n.data === "F!";
                break t;
              }
            }
            $l(l);
          }
          l = !1;
        }
        l && (e = a[0]);
      }
    }
    return a = Se(), a.memoizedState = a.baseState = e, l = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: Dg,
      lastRenderedState: e
    }, a.queue = l, a = $g.bind(
      null,
      $,
      l
    ), l.dispatch = a, l = rr(!1), u = kd.bind(
      null,
      $,
      !1,
      l.queue
    ), l = Se(), n = {
      state: e,
      dispatch: null,
      action: t,
      pending: null
    }, l.queue = n, a = fN.bind(
      null,
      $,
      n,
      u,
      a
    ), n.dispatch = a, l.memoizedState = t, [e, a, !1];
  }
  function bp(t) {
    var e = Ht();
    return Mg(e, pt, t);
  }
  function Mg(t, e, a) {
    if (e = wd(
      t,
      e,
      Dg
    )[0], t = cc(al)[0], typeof e == "object" && e !== null && typeof e.then == "function")
      try {
        var l = ao(e);
      } catch (i) {
        throw i === Lu ? ls : i;
      }
    else l = e;
    e = Ht();
    var n = e.queue, u = n.dispatch;
    return a !== e.memoizedState && ($.flags |= 2048, ku(
      9,
      { destroy: void 0 },
      rN.bind(null, n, a),
      null
    )), [l, u, t];
  }
  function rN(t, e) {
    t.action = e;
  }
  function Sp(t) {
    var e = Ht(), a = pt;
    if (a !== null)
      return Mg(e, a, t);
    Ht(), e = e.memoizedState, a = Ht();
    var l = a.queue.dispatch;
    return a.memoizedState = t, [e, l, !1];
  }
  function ku(t, e, a, l) {
    return t = { tag: t, create: a, deps: l, inst: e, next: null }, e = $.updateQueue, e === null && (e = ns(), $.updateQueue = e), a = e.lastEffect, a === null ? e.lastEffect = t.next = t : (l = a.next, a.next = t, t.next = l, e.lastEffect = t), t;
  }
  function Bg() {
    return Ht().memoizedState;
  }
  function sc(t, e, a, l) {
    var n = Se();
    $.flags |= t, n.memoizedState = ku(
      1 | e,
      { destroy: void 0 },
      a,
      l === void 0 ? null : l
    );
  }
  function is(t, e, a, l) {
    var n = Ht();
    l = l === void 0 ? null : l;
    var u = n.memoizedState.inst;
    pt !== null && l !== null && vd(l, pt.memoizedState.deps) ? n.memoizedState = ku(e, u, a, l) : ($.flags |= t, n.memoizedState = ku(
      1 | e,
      u,
      a,
      l
    ));
  }
  function Np(t, e) {
    sc(8390656, 8, t, e);
  }
  function Td(t, e) {
    is(2048, 8, t, e);
  }
  function dN(t) {
    $.flags |= 4;
    var e = $.updateQueue;
    if (e === null)
      e = ns(), $.updateQueue = e, e.events = [t];
    else {
      var a = e.events;
      a === null ? e.events = [t] : a.push(t);
    }
  }
  function Rg(t) {
    var e = Ht().memoizedState;
    return dN({ ref: e, nextImpl: t }), function() {
      if ((ot & 2) !== 0) throw Error(N(440));
      return e.impl.apply(void 0, arguments);
    };
  }
  function Ug(t, e) {
    return is(4, 2, t, e);
  }
  function Hg(t, e) {
    return is(4, 4, t, e);
  }
  function xg(t, e) {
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
  function qg(t, e, a) {
    a = a != null ? a.concat([t]) : null, is(4, 4, xg.bind(null, e, t), a);
  }
  function Ed() {
  }
  function Lg(t, e) {
    var a = Ht();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    return e !== null && vd(e, l[1]) ? l[0] : (a.memoizedState = [t, e], t);
  }
  function jg(t, e) {
    var a = Ht();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    if (e !== null && vd(e, l[1]))
      return l[0];
    if (l = t(), An) {
      Al(!0);
      try {
        t();
      } finally {
        Al(!1);
      }
    }
    return a.memoizedState = [l, e], l;
  }
  function zd(t, e, a) {
    return a === void 0 || (el & 1073741824) !== 0 && (et & 261930) === 0 ? t.memoizedState = e : (t.memoizedState = a, t = My(), $.lanes |= t, Wl |= t, a);
  }
  function Yg(t, e, a, l) {
    return Ze(a, e) ? a : Kl.current !== null ? (t = zd(t, a, l), Ze(t, e) || (Yt = !0), t) : (el & 106) === 0 || (el & 1073741824) !== 0 && (et & 261930) === 0 ? (Yt = !0, t.memoizedState = a) : (t = My(), $.lanes |= t, Wl |= t, e);
  }
  function Gg(t, e, a, l, n) {
    var u = ct.p;
    ct.p = u !== 0 && 8 > u ? u : 8;
    var i = G.T, o = {};
    o.types = i !== null ? i.types : null, G.T = o, kd(t, !1, e, a);
    try {
      var c = n(), s = G.S;
      if (s !== null && s(o, c), c !== null && typeof c == "object" && typeof c.then == "function") {
        var f = oN(
          c,
          l
        );
        ki(
          t,
          e,
          f,
          Ve(t)
        );
      } else
        ki(
          t,
          e,
          l,
          Ve(t)
        );
    } catch (p) {
      ki(
        t,
        e,
        { then: function() {
        }, status: "rejected", reason: p },
        Ve()
      );
    } finally {
      ct.p = u, i !== null && o.types !== null && (i.types = o.types), G.T = i;
    }
  }
  function mN() {
  }
  function mr(t, e, a, l) {
    if (t.tag !== 5) throw Error(N(476));
    var n = Qg(t).queue;
    Gg(
      t,
      n,
      e,
      Sn,
      a === null ? mN : function() {
        return Xg(t), a(l);
      }
    );
  }
  function Qg(t) {
    var e = t.memoizedState;
    if (e !== null) return e;
    e = {
      memoizedState: Sn,
      baseState: Sn,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: al,
        lastRenderedState: Sn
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
        lastRenderedReducer: al,
        lastRenderedState: a
      },
      next: null
    }, t.memoizedState = e, t = t.alternate, t !== null && (t.memoizedState = e), e;
  }
  function Xg(t) {
    var e = Qg(t);
    e.next === null && (e = t.alternate.memoizedState), ki(
      t,
      e.next.queue,
      {},
      Ve()
    );
  }
  function Od() {
    return ee(Ru);
  }
  function Vg() {
    return Ht().memoizedState;
  }
  function Zg() {
    return Ht().memoizedState;
  }
  function hN(t) {
    for (var e = t.return; e !== null; ) {
      switch (e.tag) {
        case 24:
        case 3:
          var a = Ve();
          t = ql(a);
          var l = Ll(e, t, a);
          l !== null && (De(l, e, a), Ei(l, e, a)), e = { cache: fd() }, t.payload = e;
          return;
      }
      e = e.return;
    }
  }
  function pN(t, e, a) {
    var l = Ve();
    a = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, os(t) ? Kg(e, a) : (a = od(t, e, a, l), a !== null && (De(a, t, l), Jg(a, e, l)));
  }
  function $g(t, e, a) {
    var l = Ve();
    ki(t, e, a, l);
  }
  function ki(t, e, a, l) {
    var n = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (os(t)) Kg(e, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = e.lastRenderedReducer, u !== null))
        try {
          var i = e.lastRenderedState, o = u(i, a);
          if (n.hasEagerState = !0, n.eagerState = o, Ze(o, i))
            return es(t, e, n, 0), vt === null && ts(), !1;
        } catch {
        }
      if (a = od(t, e, n, l), a !== null)
        return De(a, t, l), Jg(a, e, l), !0;
    }
    return !1;
  }
  function kd(t, e, a, l) {
    if (l = {
      lane: 2,
      revertLane: qd(),
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, os(t)) {
      if (e) throw Error(N(479));
    } else
      e = od(
        t,
        a,
        l,
        2
      ), e !== null && De(e, t, 2);
  }
  function os(t) {
    var e = t.alternate;
    return t === $ || e !== null && e === $;
  }
  function Kg(t, e) {
    bu = Bc = !0;
    var a = t.pending;
    a === null ? e.next = e : (e.next = a.next, a.next = e), t.pending = e;
  }
  function Jg(t, e, a) {
    if ((a & 4194048) !== 0) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Bv(t, a);
    }
  }
  var Uc = {
    readContext: ee,
    use: us,
    useCallback: Rt,
    useContext: Rt,
    useEffect: Rt,
    useImperativeHandle: Rt,
    useLayoutEffect: Rt,
    useInsertionEffect: Rt,
    useMemo: Rt,
    useReducer: Rt,
    useRef: Rt,
    useState: Rt,
    useDebugValue: Rt,
    useDeferredValue: Rt,
    useTransition: Rt,
    useSyncExternalStore: Rt,
    useId: Rt,
    useHostTransitionStatus: Rt,
    useFormState: Rt,
    useActionState: Rt,
    useOptimistic: Rt,
    useMemoCache: Rt,
    useCacheRefresh: Rt,
    useEffectEvent: Rt
  }, Wg = {
    readContext: ee,
    use: us,
    useCallback: function(t, e) {
      return Se().memoizedState = [
        t,
        e === void 0 ? null : e
      ], t;
    },
    useContext: ee,
    useEffect: Np,
    useImperativeHandle: function(t, e, a) {
      a = a != null ? a.concat([t]) : null, sc(
        4194308,
        4,
        xg.bind(null, e, t),
        a
      );
    },
    useLayoutEffect: function(t, e) {
      return sc(4194308, 4, t, e);
    },
    useInsertionEffect: function(t, e) {
      sc(4, 2, t, e);
    },
    useMemo: function(t, e) {
      var a = Se();
      e = e === void 0 ? null : e;
      var l = t();
      if (An) {
        Al(!0);
        try {
          t();
        } finally {
          Al(!1);
        }
      }
      return a.memoizedState = [l, e], l;
    },
    useReducer: function(t, e, a) {
      var l = Se();
      if (a !== void 0) {
        var n = a(e);
        if (An) {
          Al(!0);
          try {
            a(e);
          } finally {
            Al(!1);
          }
        }
      } else n = e;
      return l.memoizedState = l.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, l.queue = t, t = t.dispatch = pN.bind(
        null,
        $,
        t
      ), [l.memoizedState, t];
    },
    useRef: function(t) {
      var e = Se();
      return t = { current: t }, e.memoizedState = t;
    },
    useState: function(t) {
      t = rr(t);
      var e = t.queue, a = $g.bind(null, $, e);
      return e.dispatch = a, [t.memoizedState, a];
    },
    useDebugValue: Ed,
    useDeferredValue: function(t, e) {
      var a = Se();
      return zd(a, t, e);
    },
    useTransition: function() {
      var t = rr(!1);
      return t = Gg.bind(
        null,
        $,
        t.queue,
        !0,
        !1
      ), Se().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, e, a) {
      var l = $, n = Se();
      if (J) {
        if (a === void 0)
          throw Error(N(407));
        a = a();
      } else {
        if (a = e(), vt === null)
          throw Error(N(349));
        (et & 127) !== 0 || Tg(l, e, a);
      }
      n.memoizedState = a;
      var u = { value: a, getSnapshot: e };
      return n.queue = u, Np(zg.bind(null, l, u, t), [
        t
      ]), l.flags |= 2048, ku(
        9,
        { destroy: void 0 },
        Eg.bind(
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
      var t = Se(), e = vt.identifierPrefix;
      if (J) {
        var a = Ma, l = Da;
        a = (l & ~(1 << 32 - Xe(l) - 1)).toString(32) + a, e = "_" + e + "R_" + a, a = Rc++, 0 < a && (e += "H" + a.toString(32)), e += "_";
      } else
        a = cN++, e = "_" + e + "r_" + a.toString(32) + "_";
      return t.memoizedState = e;
    },
    useHostTransitionStatus: Od,
    useFormState: yp,
    useActionState: yp,
    useOptimistic: function(t) {
      var e = Se();
      e.memoizedState = e.baseState = t;
      var a = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: null,
        lastRenderedState: null
      };
      return e.queue = a, e = kd.bind(
        null,
        $,
        !0,
        a
      ), a.dispatch = e, [t, e];
    },
    useMemoCache: Nd,
    useCacheRefresh: function() {
      return Se().memoizedState = hN.bind(
        null,
        $
      );
    },
    useEffectEvent: function(t) {
      var e = Se(), a = { impl: t };
      return e.memoizedState = a, function() {
        if ((ot & 2) !== 0)
          throw Error(N(440));
        return a.impl.apply(void 0, arguments);
      };
    }
  }, Fg = {
    readContext: ee,
    use: us,
    useCallback: Lg,
    useContext: ee,
    useEffect: Td,
    useImperativeHandle: qg,
    useInsertionEffect: Ug,
    useLayoutEffect: Hg,
    useMemo: jg,
    useReducer: cc,
    useRef: Bg,
    useState: function() {
      return cc(al);
    },
    useDebugValue: Ed,
    useDeferredValue: function(t, e) {
      var a = Ht();
      return Yg(
        a,
        pt.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = cc(al)[0], e = Ht().memoizedState;
      return [
        typeof t == "boolean" ? t : ao(t),
        e
      ];
    },
    useSyncExternalStore: wg,
    useId: Vg,
    useHostTransitionStatus: Od,
    useFormState: bp,
    useActionState: bp,
    useOptimistic: function(t, e) {
      var a = Ht();
      return Cg(a, pt, t, e);
    },
    useMemoCache: Nd,
    useCacheRefresh: Zg,
    useEffectEvent: Rg
  }, vN = {
    readContext: ee,
    use: us,
    useCallback: Lg,
    useContext: ee,
    useEffect: Td,
    useImperativeHandle: qg,
    useInsertionEffect: Ug,
    useLayoutEffect: Hg,
    useMemo: jg,
    useReducer: Tf,
    useRef: Bg,
    useState: function() {
      return Tf(al);
    },
    useDebugValue: Ed,
    useDeferredValue: function(t, e) {
      var a = Ht();
      return pt === null ? zd(a, t, e) : Yg(
        a,
        pt.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = Tf(al)[0], e = Ht().memoizedState;
      return [
        typeof t == "boolean" ? t : ao(t),
        e
      ];
    },
    useSyncExternalStore: wg,
    useId: Vg,
    useHostTransitionStatus: Od,
    useFormState: Sp,
    useActionState: Sp,
    useOptimistic: function(t, e) {
      var a = Ht();
      return pt !== null ? Cg(a, pt, t, e) : (a.baseState = t, [t, a.queue.dispatch]);
    },
    useMemoCache: Nd,
    useCacheRefresh: Zg,
    useEffectEvent: Rg
  };
  function Ef(t, e, a, l) {
    e = t.memoizedState, a = a(l, e), a = a == null ? e : gt({}, e, a), t.memoizedState = a, t.lanes === 0 && (t.updateQueue.baseState = a);
  }
  var hr = {
    enqueueSetState: function(t, e, a) {
      t = t._reactInternals;
      var l = Ve(), n = ql(l);
      n.payload = e, a != null && (n.callback = a), e = Ll(t, n, l), e !== null && (De(e, t, l), Ei(e, t, l));
    },
    enqueueReplaceState: function(t, e, a) {
      t = t._reactInternals;
      var l = Ve(), n = ql(l);
      n.tag = 1, n.payload = e, a != null && (n.callback = a), e = Ll(t, n, l), e !== null && (De(e, t, l), Ei(e, t, l));
    },
    enqueueForceUpdate: function(t, e) {
      t = t._reactInternals;
      var a = Ve(), l = ql(a);
      l.tag = 2, e != null && (l.callback = e), e = Ll(t, l, a), e !== null && (De(e, t, a), Ei(e, t, a));
    }
  };
  function wp(t, e, a, l, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(l, u, i) : e.prototype && e.prototype.isPureReactComponent ? !Hi(a, l) || !Hi(n, u) : !0;
  }
  function Tp(t, e, a, l) {
    t = e.state, typeof e.componentWillReceiveProps == "function" && e.componentWillReceiveProps(a, l), typeof e.UNSAFE_componentWillReceiveProps == "function" && e.UNSAFE_componentWillReceiveProps(a, l), e.state !== t && hr.enqueueReplaceState(e, e.state, null);
  }
  function Dn(t, e) {
    var a = e;
    if ("ref" in e) {
      a = {};
      for (var l in e)
        l !== "ref" && (a[l] = e[l]);
    }
    if (t = t.defaultProps) {
      a === e && (a = gt({}, a));
      for (var n in t)
        a[n] === void 0 && (a[n] = t[n]);
    }
    return a;
  }
  function Ig(t) {
    zc(t);
  }
  function Pg(t) {
    console.error(t);
  }
  function ty(t) {
    zc(t);
  }
  function Hc(t, e) {
    try {
      var a = t.onUncaughtError;
      a(e.value, { componentStack: e.stack });
    } catch (l) {
      setTimeout(function() {
        throw l;
      });
    }
  }
  function Ep(t, e, a) {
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
  function pr(t, e, a) {
    return a = ql(a), a.tag = 3, a.payload = { element: null }, a.callback = function() {
      Hc(t, e);
    }, a;
  }
  function ey(t) {
    return t = ql(t), t.tag = 3, t;
  }
  function ay(t, e, a, l) {
    var n = a.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = l.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        Ep(e, a, l);
      };
    }
    var i = a.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      Ep(e, a, l), typeof n != "function" && (Gl === null ? Gl = /* @__PURE__ */ new Set([this]) : Gl.add(this));
      var o = l.stack;
      this.componentDidCatch(l.value, {
        componentStack: o !== null ? o : ""
      });
    });
  }
  function gN(t, e, a, l, n) {
    if (a.flags |= 32768, l !== null && typeof l == "object" && typeof l.then == "function") {
      if (e = a.alternate, e !== null && On(
        e,
        a,
        n,
        !0
      ), a = ue.current, a !== null) {
        switch (a.tag) {
          case 31:
          case 13:
          case 19:
            return re === null ? Xc() : a.alternate === null && Ut === 0 && (Ut = 3), a.flags &= -257, a.flags |= 65536, a.lanes = n, l === Ac ? a.flags |= 16384 : (e = a.updateQueue, e === null ? a.updateQueue = /* @__PURE__ */ new Set([l]) : e.add(l), Df(t, l, n)), !1;
          case 22:
            return a.flags |= 65536, l === Ac ? a.flags |= 16384 : (e = a.updateQueue, e === null ? (e = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([l])
            }, a.updateQueue = e) : (a = e.retryQueue, a === null ? e.retryQueue = /* @__PURE__ */ new Set([l]) : a.add(l)), Df(t, l, n)), !1;
        }
        throw Error(N(435, a.tag));
      }
      return Df(t, l, n), Xc(), !1;
    }
    if (J)
      return e = ue.current, e !== null ? ((e.flags & 65536) === 0 && (e.flags |= 256), e.flags |= 65536, e.lanes = n, l !== lr && (t = Error(N(422), { cause: l }), qi(aa(t, a)))) : (l !== lr && (e = Error(N(423), {
        cause: l
      }), qi(
        aa(e, a)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, l = aa(l, a), n = pr(
        t.stateNode,
        l,
        n
      ), wf(t, n), Ut !== 4 && (Ut = 2)), !1;
    var u = Error(N(520), { cause: l });
    if (u = aa(u, a), Di === null ? Di = [u] : Di.push(u), Ut !== 4 && (Ut = 2), e === null) return !0;
    l = aa(l, a), a = e;
    do {
      switch (a.tag) {
        case 3:
          return a.flags |= 65536, t = n & -n, a.lanes |= t, t = pr(a.stateNode, l, t), wf(a, t), !1;
        case 1:
          if (e = a.type, u = a.stateNode, (a.flags & 128) === 0 && (typeof e.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (Gl === null || !Gl.has(u))))
            return a.flags |= 65536, n &= -n, a.lanes |= n, n = ey(n), ay(
              n,
              t,
              a,
              l
            ), wf(a, n), !1;
          break;
        case 22:
          if (a.memoizedState !== null)
            return a.flags |= 65536, !1;
      }
      a = a.return;
    } while (a !== null);
    return !1;
  }
  var Cd = Error(N(461)), Yt = !1;
  function Gt(t, e, a, l) {
    e.child = t === null ? vg(e, null, a, l) : _n(
      e,
      t.child,
      a,
      l
    );
  }
  function zp(t, e, a, l, n) {
    a = a.render;
    var u = e.ref;
    if ("ref" in l) {
      var i = {};
      for (var o in l)
        o !== "ref" && (i[o] = l[o]);
    } else i = l;
    return kn(e), l = gd(
      t,
      e,
      a,
      i,
      u,
      n
    ), o = yd(), t !== null && !Yt ? (bd(t, e, n), ll(t, e, n)) : (J && o && as(e), e.flags |= 1, Gt(t, e, l, n), e.child);
  }
  function Op(t, e, a, l, n) {
    if (t === null) {
      var u = a.type;
      return typeof u == "function" && !cd(u) && u.defaultProps === void 0 && a.compare === null ? (e.tag = 15, e.type = u, ly(
        t,
        e,
        u,
        l,
        n
      )) : (t = uc(
        a.type,
        null,
        l,
        e,
        e.mode,
        n
      ), t.ref = e.ref, t.return = e, e.child = t);
    }
    if (u = t.child, !Ad(t, n)) {
      var i = u.memoizedProps;
      if (a = a.compare, a = a !== null ? a : Hi, a(i, l) && t.ref === e.ref)
        return ll(t, e, n);
    }
    return e.flags |= 1, t = Fa(u, l), t.ref = e.ref, t.return = e, e.child = t;
  }
  function ly(t, e, a, l, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (Hi(u, l) && t.ref === e.ref)
        if (Yt = !1, e.pendingProps = l = u, Ad(t, n))
          (t.flags & 131072) !== 0 && (Yt = !0);
        else
          return e.lanes = t.lanes, ll(t, e, n);
    }
    return vr(
      t,
      e,
      a,
      l,
      n
    );
  }
  function ny(t, e, a, l) {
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
        return kp(
          t,
          e,
          u,
          a,
          l
        );
      }
      if ((a & 536870912) !== 0)
        e.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && oc(
          e,
          u !== null ? u.cachePool : null
        ), u !== null ? pp(e, u) : sr(), bg(e);
      else
        return l = e.lanes = 536870912, kp(
          t,
          e,
          u !== null ? u.baseLanes | a : a,
          a,
          l
        );
    } else
      u !== null ? (oc(e, u.cachePool), pp(e, u), Yl(), e.memoizedState = null) : (t !== null && oc(e, null), sr(), Yl());
    return Gt(t, e, n, a), e.child;
  }
  function Ci(t, e) {
    return t !== null && t.tag === 22 || e.stateNode !== null || (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), e.sibling;
  }
  function kp(t, e, a, l, n) {
    var u = rd();
    return u = u === null ? null : { parent: jt._currentValue, pool: u }, e.memoizedState = {
      baseLanes: a,
      cachePool: u
    }, t !== null && oc(e, null), sr(), bg(e), t !== null && On(t, e, l, !0), e.childLanes = n, null;
  }
  function fc(t, e) {
    return e = cs(
      { mode: e.mode, children: e.children },
      t.mode
    ), e.ref = t.ref, t.child = e, e.return = t, e;
  }
  function Cp(t, e, a) {
    return _n(e, t.child, null, a), t = fc(e, e.pendingProps), t.flags |= 2, Le(e), e.memoizedState = null, t;
  }
  function yN(t, e, a) {
    var l = e.pendingProps, n = (e.flags & 128) !== 0;
    if (e.flags &= -129, t === null) {
      if (J) {
        if (l.mode === "hidden")
          return t = fc(e, l), e.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, Ci(null, t);
        if (fr(e), (t = Tt) ? (t = n0(
          t,
          la
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Zl !== null ? { id: Da, overflow: Ma } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = sg(t), a.return = e, e.child = a, Wt = e, Tt = null)) : t = null, t === null) throw $l(e);
        return e.lanes = 536870912, null;
      }
      return fc(e, l);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (fr(e), n)
        if (e.flags & 256)
          e.flags &= -257, e = Cp(
            t,
            e,
            a
          );
        else if (e.memoizedState !== null)
          e.child = t.child, e.flags |= 128, e = null;
        else throw Error(N(558));
      else if (Yt || On(t, e, a, !1), n = (a & t.childLanes) !== 0, Yt || n) {
        if (Kl.current === null) {
          if (l = vt, l !== null && (i = Rv(l, a), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, Hn(t, i), De(l, t, i), Cd;
          Xc();
        }
        e = Cp(
          t,
          e,
          a
        );
      } else
        t = u.treeContext, Tt = na(i.nextSibling), Wt = e, J = !0, xl = null, la = !1, t !== null && rg(e, t), e = fc(e, l), e.flags |= 134221824;
      return e;
    }
    return t = Fa(t.child, {
      mode: l.mode,
      children: l.children
    }), t.ref = e.ref, e.child = t, t.return = e, t;
  }
  function Pn(t, e) {
    var a = e.ref;
    if (a === null)
      t !== null && t.ref !== null && (e.flags |= 4194816);
    else {
      if (typeof a != "function" && typeof a != "object")
        throw Error(N(284));
      (t === null || t.ref !== a) && (e.flags |= 4194816);
    }
  }
  function vr(t, e, a, l, n) {
    return kn(e), a = gd(
      t,
      e,
      a,
      l,
      void 0,
      n
    ), l = yd(), t !== null && !Yt ? (bd(t, e, n), ll(t, e, n)) : (J && l && as(e), e.flags |= 1, Gt(t, e, a, n), e.child);
  }
  function _p(t, e, a, l, n, u) {
    return kn(e), e.updateQueue = null, a = Ng(
      e,
      l,
      a,
      n
    ), Sg(t), l = yd(), t !== null && !Yt ? (bd(t, e, u), ll(t, e, u)) : (J && l && as(e), e.flags |= 1, Gt(t, e, a, u), e.child);
  }
  function Ap(t, e, a, l, n) {
    if (kn(e), e.stateNode === null) {
      var u = fu, i = a.contextType;
      typeof i == "object" && i !== null && (u = ee(i)), u = new a(l, u), e.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = hr, e.stateNode = u, u._reactInternals = e, u = e.stateNode, u.props = l, u.state = e.memoizedState, u.refs = {}, md(e), i = a.contextType, u.context = typeof i == "object" && i !== null ? ee(i) : fu, u.state = e.memoizedState, i = a.getDerivedStateFromProps, typeof i == "function" && (Ef(
        e,
        a,
        i,
        l
      ), u.state = e.memoizedState), typeof a.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && hr.enqueueReplaceState(u, u.state, null), Oi(e, l, u, n), zi(), u.state = e.memoizedState), typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !0;
    } else if (t === null) {
      u = e.stateNode;
      var o = e.memoizedProps, c = Dn(a, o);
      u.props = c;
      var s = u.context, f = a.contextType;
      i = fu, typeof f == "object" && f !== null && (i = ee(f));
      var p = a.getDerivedStateFromProps;
      f = typeof p == "function" || typeof u.getSnapshotBeforeUpdate == "function", o = e.pendingProps !== o, f || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (o || s !== i) && Tp(
        e,
        u,
        l,
        i
      ), Cl = !1;
      var d = e.memoizedState;
      u.state = d, Oi(e, l, u, n), zi(), s = e.memoizedState, o || d !== s || Cl ? (typeof p == "function" && (Ef(
        e,
        a,
        p,
        l
      ), s = e.memoizedState), (c = Cl || wp(
        e,
        a,
        c,
        l,
        d,
        s,
        i
      )) ? (f || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (e.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), e.memoizedProps = l, e.memoizedState = s), u.props = l, u.state = s, u.context = i, l = c) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !1);
    } else {
      u = e.stateNode, or(t, e), i = e.memoizedProps, f = Dn(a, i), u.props = f, p = e.pendingProps, d = u.context, s = a.contextType, c = fu, typeof s == "object" && s !== null && (c = ee(s)), o = a.getDerivedStateFromProps, (s = typeof o == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== p || d !== c) && Tp(
        e,
        u,
        l,
        c
      ), Cl = !1, d = e.memoizedState, u.state = d, Oi(e, l, u, n), zi();
      var h = e.memoizedState;
      i !== p || d !== h || Cl || t !== null && t.dependencies !== null && _c(t.dependencies) ? (typeof o == "function" && (Ef(
        e,
        a,
        o,
        l
      ), h = e.memoizedState), (f = Cl || wp(
        e,
        a,
        f,
        l,
        d,
        h,
        c
      ) || t !== null && t.dependencies !== null && _c(t.dependencies)) ? (s || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(l, h, c), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        l,
        h,
        c
      )), typeof u.componentDidUpdate == "function" && (e.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (e.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), e.memoizedProps = l, e.memoizedState = h), u.props = l, u.state = h, u.context = c, l = f) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), l = !1);
    }
    return u = l, Pn(t, e), l = (e.flags & 128) !== 0, u || l ? (u = e.stateNode, a = l && typeof a.getDerivedStateFromError != "function" ? null : u.render(), e.flags |= 1, t !== null && l ? (e.child = _n(
      e,
      t.child,
      null,
      n
    ), e.child = _n(
      e,
      null,
      a,
      n
    )) : Gt(t, e, a, n), e.memoizedState = u.state, t = e.child) : t = ll(
      t,
      e,
      n
    ), t;
  }
  function Dp(t, e, a, l) {
    return zn(), e.flags |= 256, Gt(t, e, a, l), e.child;
  }
  var gr = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function yr(t) {
    return { baseLanes: t, cachePool: mg() };
  }
  function br(t, e, a) {
    return t = t !== null ? t.childLanes & ~a : 0, e && (t |= Ye), t;
  }
  function uy(t, e, a) {
    var l = e.pendingProps, n = !1, u = (e.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (le.current & 2) !== 0), i && (n = !0, e.flags &= -129), i = (e.flags & 32) !== 0, e.flags &= -33, t === null) {
      if (J) {
        if (n ? jl(e) : Yl(), (t = Tt) ? (t = n0(
          t,
          la
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Zl !== null ? { id: Da, overflow: Ma } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = sg(t), a.return = e, e.child = a, Wt = e, Tt = null)) : t = null, t === null) throw $l(e);
        return Gd(t) ? e.lanes = 32 : e.lanes = 536870912, null;
      }
      return u = l.children, l = l.fallback, n ? (Yl(), n = e.mode, u = cs(
        { mode: "hidden", children: u },
        n
      ), l = Nn(
        l,
        n,
        a,
        null
      ), u.return = e, l.return = e, u.sibling = l, e.child = u, l = e.child, l.memoizedState = yr(a), l.childLanes = br(
        t,
        i,
        a
      ), e.memoizedState = gr, Ci(null, l)) : (jl(e), _d(e, u));
    }
    var o = t.memoizedState;
    if (o !== null) {
      var c = o.dehydrated;
      if (c !== null)
        return bN(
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
    return n ? (Yl(), n = l.fallback, u = e.mode, o = t.child, c = o.sibling, l = Fa(o, {
      mode: "hidden",
      children: l.children
    }), l.subtreeFlags = o.subtreeFlags & 1206910976, c !== null ? n = Fa(c, n) : (n = Nn(
      n,
      u,
      a,
      null
    ), n.flags |= 2), n.return = e, l.return = e, l.sibling = n, e.child = l, Ci(null, l), l = e.child, n = t.child.memoizedState, n === null ? n = yr(a) : (u = n.cachePool, u !== null ? (o = jt._currentValue, u = u.parent !== o ? { parent: o, pool: o } : u) : u = mg(), n = {
      baseLanes: n.baseLanes | a,
      cachePool: u
    }), l.memoizedState = n, l.childLanes = br(
      t,
      i,
      a
    ), e.memoizedState = gr, Ci(t.child, l)) : (jl(e), a = t.child, t = a.sibling, a = Fa(a, {
      mode: "visible",
      children: l.children
    }), a.return = e, a.sibling = null, t !== null && (i = e.deletions, i === null ? (e.deletions = [t], e.flags |= 16) : i.push(t)), e.child = a, e.memoizedState = null, a);
  }
  function _d(t, e) {
    return e = cs(
      { mode: "visible", children: e },
      t.mode
    ), e.return = t, t.child = e;
  }
  function cs(t, e) {
    return t = Ae(22, t, null, e), t.lanes = 0, t;
  }
  function Vo(t, e, a) {
    return _n(e, t.child, null, a), t = _d(
      e,
      e.pendingProps.children
    ), t.flags |= 2, e.memoizedState = null, t;
  }
  function bN(t, e, a, l, n, u, i, o) {
    if (a)
      return e.flags & 256 ? (jl(e), e.flags &= -257, Vo(
        t,
        e,
        o
      )) : e.memoizedState !== null ? (Yl(), e.child = t.child, e.flags |= 128, null) : (Yl(), u = n.fallback, i = e.mode, n = cs(
        { mode: "visible", children: n.children },
        i
      ), u = Nn(
        u,
        i,
        o,
        null
      ), u.flags |= 2, n.return = e, u.return = e, n.sibling = u, e.child = n, _n(e, t.child, null, o), n = e.child, n.memoizedState = yr(o), n.childLanes = br(
        t,
        l,
        o
      ), e.memoizedState = gr, Ci(null, n));
    if (jl(e), Gd(u)) {
      if (l = u.nextSibling && u.nextSibling.dataset, l) var c = l.dgst;
      return l = c, l !== "" && (n = Error(N(419)), n.stack = "", n.digest = l, qi({ value: n, source: null, stack: null })), Vo(
        t,
        e,
        o
      );
    }
    if (Yt || On(t, e, o, !1), l = (o & t.childLanes) !== 0, Yt || l) {
      if (Kl.current !== null)
        return Vo(
          t,
          e,
          o
        );
      if (l = vt, l !== null && (n = Rv(
        l,
        o
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, Hn(t, n), De(l, t, n), Cd;
      return Xr(u) || Xc(), Vo(
        t,
        e,
        o
      );
    }
    return Xr(u) ? (e.flags |= 192, e.child = t.child, null) : (t = i.treeContext, Tt = na(u.nextSibling), Wt = e, J = !0, xl = null, la = !1, t !== null && rg(e, t), e = _d(
      e,
      n.children
    ), e.flags |= 134221824, e);
  }
  function Mp(t, e, a) {
    t.lanes |= e;
    var l = t.alternate;
    l !== null && (l.lanes |= e), ic(t.return, e, a);
  }
  function Bp(t) {
    for (var e = null; t !== null; ) {
      var a = t.alternate;
      a !== null && Mc(a) === null && (e = t), t = t.sibling;
    }
    return e;
  }
  function Zo(t, e, a, l, n, u) {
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
  function zf(t) {
    var e = t.child;
    for (t.child = null; e !== null; ) {
      var a = e.sibling;
      e.sibling = t.child, t.child = e, e = a;
    }
  }
  function Sr(t, e, a) {
    var l = e.pendingProps, n = l.revealOrder, u = l.tail;
    l = l.children;
    var i = le.current;
    if (e.flags & 128)
      return ji(e, i), null;
    var o = (i & 2) !== 0;
    if (o ? (i = i & 1 | 2, e.flags |= 128) : i &= 1, ji(e, i), n === "backwards" && t !== null ? (zf(t), Gt(t, e, l, a), zf(t)) : Gt(t, e, l, a), l = J ? xi : 0, !o && t !== null && (t.flags & 128) !== 0)
      t: for (t = e.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && Mp(t, a, e);
        else if (t.tag === 19)
          Mp(t, a, e);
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
        a = Bp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null, zf(e)), Zo(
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
          if (t = n.alternate, t !== null && Mc(t) === null) {
            e.child = n;
            break;
          }
          t = n.sibling, n.sibling = a, a = n, n = t;
        }
        Zo(
          e,
          !0,
          a,
          null,
          u,
          l
        );
        break;
      case "together":
        Zo(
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
        a = Bp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null), Zo(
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
  function Rp(t, e, a) {
    var l = e.pendingProps;
    return Ml(e, e.type, l.value), Gt(t, e, l.children, a), e.child;
  }
  function ll(t, e, a) {
    if (t !== null && (e.dependencies = t.dependencies), Wl |= e.lanes, (a & e.childLanes) === 0)
      if (t !== null) {
        if (On(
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
      for (t = e.child, a = Fa(t, t.pendingProps), e.child = a, a.return = e; t.sibling !== null; )
        t = t.sibling, a = a.sibling = Fa(t, t.pendingProps), a.return = e;
      a.sibling = null;
    }
    return e.child;
  }
  function Ad(t, e) {
    return (t.lanes & e) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && _c(t)));
  }
  function SN(t, e, a) {
    switch (e.tag) {
      case 3:
        Nc(e, e.stateNode.containerInfo), Ml(e, jt, t.memoizedState.cache), zn();
        break;
      case 27:
      case 5:
        $f(e);
        break;
      case 4:
        Nc(e, e.stateNode.containerInfo);
        break;
      case 10:
        Ml(
          e,
          e.type,
          e.memoizedProps.value
        );
        break;
      case 31:
        if (e.memoizedState !== null)
          return e.flags |= 128, fr(e), null;
        break;
      case 13:
        var l = e.memoizedState;
        if (l !== null) {
          if (l.dehydrated !== null)
            return jl(e), e.flags |= 128, null;
          l = On(
            t,
            e,
            a,
            !1
          );
          var n = e.child.childLanes;
          return l || (a & n) !== 0 ? uy(t, e, a) : (jl(e), t = ll(
            t,
            e,
            a
          ), t !== null ? t.sibling : null);
        }
        jl(e);
        break;
      case 19:
        if (e.flags & 128)
          return Sr(
            t,
            e,
            a
          );
        if (n = (t.flags & 128) !== 0, l = (a & e.childLanes) !== 0, l || (On(
          t,
          e,
          a,
          !1
        ), l = (a & e.childLanes) !== 0), n) {
          if (l)
            return Sr(
              t,
              e,
              a
            );
          e.flags |= 128;
        }
        if (n = e.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), ji(e, le.current), l) break;
        return null;
      case 22:
        return e.lanes = 0, ny(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        Ml(e, jt, t.memoizedState.cache);
    }
    return ll(t, e, a);
  }
  function iy(t, e, a) {
    if (t !== null)
      if (t.memoizedProps !== e.pendingProps)
        Yt = !0;
      else {
        if (!Ad(t, a) && (e.flags & 128) === 0)
          return Yt = !1, SN(
            t,
            e,
            a
          );
        Yt = (t.flags & 131072) !== 0;
      }
    else
      Yt = !1, J && (e.flags & 1048576) !== 0 && fg(e, xi, e.index);
    switch (e.lanes = 0, e.tag) {
      case 16:
        t: {
          var l = e.pendingProps;
          if (t = vn(e.elementType), e.type = t, typeof t == "function")
            cd(t) ? (l = Dn(t, l), e.tag = 1, e = Ap(
              null,
              e,
              t,
              l,
              a
            )) : (e.tag = 0, e = vr(
              null,
              e,
              t,
              l,
              a
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === Jr) {
                e.tag = 11, e = zp(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === Wr) {
                e.tag = 14, e = Op(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === _a) {
                e.tag = 10, e.type = t, e = Rp(
                  null,
                  e,
                  a
                );
                break t;
              }
            }
            throw e = Vf(t) || t, Error(N(306, e, ""));
          }
        }
        return e;
      case 0:
        return vr(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 1:
        return l = e.type, n = Dn(
          l,
          e.pendingProps
        ), Ap(
          t,
          e,
          l,
          n,
          a
        );
      case 3:
        t: {
          if (Nc(
            e,
            e.stateNode.containerInfo
          ), t === null) throw Error(N(387));
          l = e.pendingProps;
          var u = e.memoizedState;
          n = u.element, or(t, e), Oi(e, l, null, a);
          var i = e.memoizedState;
          if (l = i.cache, Ml(e, jt, l), l !== u.cache && ur(
            e,
            [jt],
            a,
            !0
          ), zi(), l = i.element, u.isDehydrated)
            if (u = {
              element: l,
              isDehydrated: !1,
              cache: i.cache
            }, e.updateQueue.baseState = u, e.memoizedState = u, e.flags & 256) {
              e = Dp(
                t,
                e,
                l,
                a
              );
              break t;
            } else if (l !== n) {
              n = aa(
                Error(N(424)),
                e
              ), qi(n), e = Dp(
                t,
                e,
                l,
                a
              );
              break t;
            } else
              for (t = e.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, Tt = na(t.firstChild), Wt = e, J = !0, xl = null, la = !0, a = vg(
                e,
                null,
                l,
                a
              ), e.child = a; a; )
                a.flags = a.flags & -3 | 134221824, a = a.sibling;
          else {
            if (zn(), l === n) {
              e = ll(
                t,
                e,
                a
              );
              break t;
            }
            Gt(t, e, l, a);
          }
          e = e.child;
        }
        return e;
      case 26:
        return Pn(t, e), t === null ? (a = ov(
          e.type,
          null,
          e.pendingProps,
          null
        )) ? e.memoizedState = a : J || (e.stateNode = Jy(
          e.type,
          e.pendingProps,
          Hl.current,
          e
        )) : e.memoizedState = ov(
          e.type,
          t.memoizedProps,
          e.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return $f(e), t === null && J && (l = e.stateNode = u0(
          e.type,
          e.pendingProps,
          Hl.current
        ), Wt = e, la = !0, n = Tt, Il(e.type) ? (Vr = n, Tt = na(l.firstChild)) : Tt = n), Gt(
          t,
          e,
          e.pendingProps.children,
          a
        ), Pn(t, e), t === null && (e.flags |= 4194304), e.child;
      case 5:
        return t === null && J && ((n = l = Tt) && (l = dw(
          l,
          e.type,
          e.pendingProps,
          la
        ), l !== null ? (e.stateNode = l, Wt = e, Tt = na(l.firstChild), la = !1, n = !0) : n = !1), n || $l(e)), $f(e), n = e.type, u = e.pendingProps, i = t !== null ? t.memoizedProps : null, l = u.children, Yr(n, u) ? l = null : i !== null && Yr(n, i) && (e.flags |= 32), e.memoizedState !== null && (n = gd(
          t,
          e,
          sN,
          null,
          null,
          a
        ), Ru._currentValue = n), Pn(t, e), Gt(t, e, l, a), e.child;
      case 6:
        return t === null && J && ((t = a = Tt) && (a = mw(
          a,
          e.pendingProps,
          la
        ), a !== null ? (e.stateNode = a, Wt = e, Tt = null, t = !0) : t = !1), t || $l(e)), null;
      case 13:
        return uy(t, e, a);
      case 4:
        return Nc(
          e,
          e.stateNode.containerInfo
        ), l = e.pendingProps, t === null ? e.child = _n(
          e,
          null,
          l,
          a
        ) : Gt(t, e, l, a), e.child;
      case 11:
        return zp(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 7:
        return l = e.pendingProps, Pn(t, e), Gt(t, e, l, a), e.child;
      case 8:
        return Gt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 12:
        return Gt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 10:
        return Rp(t, e, a);
      case 9:
        return n = e.type._context, l = e.pendingProps.children, kn(e), n = ee(n), l = l(n), e.flags |= 1, Gt(t, e, l, a), e.child;
      case 14:
        return Op(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 15:
        return ly(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 19:
        return Sr(t, e, a);
      case 31:
        return yN(t, e, a);
      case 22:
        return ny(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        return kn(e), l = ee(jt), t === null ? (n = rd(), n === null && (n = vt, u = fd(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= a), n = u), e.memoizedState = { parent: l, cache: n }, md(e), Ml(e, jt, n)) : ((t.lanes & a) !== 0 && (or(t, e), Oi(e, null, null, a), zi()), n = t.memoizedState, u = e.memoizedState, n.parent !== l ? (n = { parent: l, cache: l }, e.memoizedState = n, e.lanes === 0 && (e.memoizedState = e.updateQueue.baseState = n), Ml(e, jt, l)) : (l = u.cache, Ml(e, jt, l), l !== n.cache && ur(
          e,
          [jt],
          a,
          !0
        ))), Gt(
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
        }), l = e.pendingProps, l.name != null && l.name !== "auto" ? e.flags |= t === null ? 18882560 : 18874368 : J && as(e), t !== null && t.memoizedProps.name !== l.name ? e.flags |= 4194816 : Pn(t, e), Gt(t, e, l.children, a), e.child;
      case 29:
        throw e.pendingProps;
    }
    throw Error(N(156, e.tag));
  }
  function Ka(t) {
    t.flags |= 4;
  }
  function Of(t, e, a, l, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = a === null ? fv(e, l) : fv(e, l) && (l.src !== a.src || l.srcSet !== a.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (Uy()) t.flags |= 8192;
        else
          throw Tn = Ac, dd;
    } else t.flags &= -16777217;
  }
  function Up(t, e) {
    if (e.type !== "stylesheet" || (e.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !s0(e))
      if (Uy()) t.flags |= 8192;
      else
        throw Tn = Ac, dd;
  }
  function $o(t, e) {
    e !== null && (t.flags |= 4), t.flags & 16384 && (e = t.tag !== 22 ? Dv() : 536870912, t.lanes |= e, Cu |= e);
  }
  function ri(t, e) {
    if (!J)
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
  function wt(t) {
    var e = t.alternate !== null && t.alternate.child === t.child, a = 0, l = 0;
    if (e)
      for (var n = t.child; n !== null; )
        a |= n.lanes | n.childLanes, l |= n.subtreeFlags & 1206910976, l |= n.flags & 1206910976, n.return = t, n = n.sibling;
    else
      for (n = t.child; n !== null; )
        a |= n.lanes | n.childLanes, l |= n.subtreeFlags, l |= n.flags, n.return = t, n = n.sibling;
    return t.subtreeFlags |= l, t.childLanes = a, e;
  }
  function NN(t, e, a) {
    var l = e.pendingProps;
    switch (sd(e), e.tag) {
      case 16:
      case 15:
      case 0:
      case 11:
      case 7:
      case 8:
      case 12:
      case 9:
      case 14:
        return wt(e), null;
      case 1:
        return wt(e), null;
      case 3:
        return a = e.stateNode, l = null, t !== null && (l = t.memoizedState.cache), e.memoizedState.cache !== l && (e.flags |= 2048), Ia(jt), Eu(), a.pendingContext && (a.context = a.pendingContext, a.pendingContext = null), (t === null || t.child === null) && (Fn(e) ? Ka(e) : t === null || t.memoizedState.isDehydrated && (e.flags & 256) === 0 || (e.flags |= 1024, Nf())), wt(e), null;
      case 26:
        var n = e.type, u = e.memoizedState;
        return t === null ? (Ka(e), u !== null ? (wt(e), Up(e, u)) : (wt(e), Of(
          e,
          n,
          null,
          l,
          a
        ))) : u ? u !== t.memoizedState ? (Ka(e), wt(e), Up(e, u)) : (wt(e), e.flags &= -16777217) : (t = t.memoizedProps, t !== l && Ka(e), wt(e), Of(
          e,
          n,
          t,
          l,
          a
        )), null;
      case 27:
        if (wc(e), a = Hl.current, n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && Ka(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(N(166));
            return wt(e), e.subtreeFlags &= -33554433, null;
          }
          t = Ba.current, Fn(e) ? cp(e, t) : (t = u0(n, l, a), e.stateNode = t, Ka(e));
        }
        return wt(e), e.subtreeFlags &= -33554433, null;
      case 5:
        if (wc(e), n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && Ka(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(N(166));
            return wt(e), e.subtreeFlags &= -33554433, null;
          }
          if (u = Ba.current, Fn(e))
            cp(e, u);
          else {
            var i = Xi(
              Hl.current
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
            u[te] = e, u[Be] = l;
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
            t: switch (ne(u, n, l), n) {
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
            l && Ka(e);
          }
        }
        return wt(e), e.subtreeFlags &= -33554433, Of(
          e,
          e.type,
          t === null ? null : t.memoizedProps,
          e.pendingProps,
          a
        ), null;
      case 6:
        if (t && e.stateNode != null)
          t.memoizedProps !== l && Ka(e);
        else {
          if (typeof l != "string" && e.stateNode === null)
            throw Error(N(166));
          if (t = Hl.current, Fn(e)) {
            if (t = e.stateNode, a = e.memoizedProps, l = null, n = Wt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  l = n.memoizedProps;
              }
            t[te] = e, t = !!(t.nodeValue === a || l !== null && l.suppressHydrationWarning === !0 || $y(t.nodeValue, a)), t || $l(e, !0);
          } else
            t = Xi(t).createTextNode(
              l
            ), t[te] = e, e.stateNode = t;
        }
        return wt(e), null;
      case 31:
        if (a = e.memoizedState, t === null || t.memoizedState !== null) {
          if (l = Fn(e), a !== null) {
            if (t === null) {
              if (!l) throw Error(N(318));
              if (t = e.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(557));
              t[te] = e;
            } else
              zn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            wt(e), t = !1;
          } else
            a = Nf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = a), t = !0;
          if (!t)
            return e.flags & 256 ? (Le(e), e) : (Le(e), null);
          if ((e.flags & 128) !== 0)
            throw Error(N(558));
        }
        return wt(e), null;
      case 13:
        if (l = e.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = Fn(e), l !== null && l.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(N(318));
              if (n = e.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(N(317));
              n[te] = e;
            } else
              zn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            wt(e), n = !1;
          } else
            n = Nf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return e.flags & 256 ? (Le(e), e) : (Le(e), null);
        }
        return Le(e), (e.flags & 128) !== 0 ? (e.lanes = a, e) : (a = l !== null, t = t !== null && t.memoizedState !== null, a && (l = e.child, n = null, l.alternate !== null && l.alternate.memoizedState !== null && l.alternate.memoizedState.cachePool !== null && (n = l.alternate.memoizedState.cachePool.pool), u = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (u = l.memoizedState.cachePool.pool), u !== n && (l.flags |= 2048)), a !== t && a && (e.child.flags |= 8192), $o(e, e.updateQueue), wt(e), null);
      case 4:
        return Eu(), t === null && Ld(e.stateNode.containerInfo), e.flags |= 67108864, wt(e), null;
      case 10:
        return Ia(e.type), wt(e), null;
      case 19:
        if (pd(e), l = e.memoizedState, l === null) return wt(e), null;
        if (n = (e.flags & 128) !== 0, u = l.rendering, u === null)
          if (n) ri(l, !1);
          else {
            if (Ut !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = e.child; t !== null; ) {
                if (u = Mc(t), u !== null) {
                  for (e.flags |= 128, ri(l, !1), t = u.updateQueue, e.updateQueue = t, $o(e, t), e.subtreeFlags = 0, t = a, a = e.child; a !== null; )
                    cg(a, t), a = a.sibling;
                  return ji(
                    e,
                    le.current & 1 | 2
                  ), J && Ja(e, l.treeForkCount), e.child;
                }
                t = t.sibling;
              }
            l.tail !== null && Ge() > Gc && (e.flags |= 128, n = !0, ri(l, !1), e.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = Mc(u), t !== null) {
              if (e.flags |= 128, n = !0, t = t.updateQueue, e.updateQueue = t, $o(e, t), ri(l, !0), l.tail === null && l.tailMode !== "collapsed" && l.tailMode !== "visible" && !u.alternate && !J)
                return wt(e), null;
            } else
              2 * Ge() - l.renderingStartTime > Gc && a !== 536870912 && (e.flags |= 128, n = !0, ri(l, !1), e.lanes = 4194304);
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
          return l.rendering = t, l.tail = t.sibling, l.renderingStartTime = Ge(), t.sibling = null, u = le.current, u = n ? u & 1 | 2 : u & 1, l.tailMode === "visible" || l.tailMode === "collapsed" || !a || J ? ji(e, u) : (a = u, Et(ue, e), Et(le, a), re === null && (re = e)), J && Ja(e, l.treeForkCount), t;
        }
        return wt(e), null;
      case 22:
      case 23:
        return Le(e), hd(), l = e.memoizedState !== null, t !== null ? t.memoizedState !== null !== l && (e.flags |= 8192) : l && (e.flags |= 8192), l ? (a & 536870912) !== 0 && (e.flags & 128) === 0 && (wt(e), e.subtreeFlags & 6 && (e.flags |= 8192)) : wt(e), a = e.updateQueue, a !== null && $o(e, a.retryQueue), a = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), l = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (l = e.memoizedState.cachePool.pool), l !== a && (e.flags |= 2048), t !== null && ae(wn), null;
      case 24:
        return a = null, t !== null && (a = t.memoizedState.cache), e.memoizedState.cache !== a && (e.flags |= 2048), Ia(jt), wt(e), null;
      case 25:
        return null;
      case 30:
        return e.flags |= 33554432, wt(e), null;
    }
    throw Error(N(156, e.tag));
  }
  function wN(t, e) {
    switch (sd(e), e.tag) {
      case 1:
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 3:
        return Ia(jt), Eu(), t = e.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (e.flags = t & -65537 | 128, e) : null;
      case 26:
      case 27:
      case 5:
        return wc(e), null;
      case 31:
        if (e.memoizedState !== null) {
          if (Le(e), e.alternate === null)
            throw Error(N(340));
          zn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 13:
        if (Le(e), t = e.memoizedState, t !== null && t.dehydrated !== null) {
          if (e.alternate === null)
            throw Error(N(340));
          zn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 19:
        return pd(e), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, t = e.memoizedState, t !== null && (t.rendering = null, t.tail = null), e.flags |= 4, e) : null;
      case 4:
        return Eu(), null;
      case 10:
        return Ia(e.type), null;
      case 22:
      case 23:
        return Le(e), hd(), t !== null && ae(wn), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 24:
        return Ia(jt), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function oy(t, e) {
    switch (sd(e), e.tag) {
      case 3:
        Ia(jt), Eu();
        break;
      case 26:
      case 27:
      case 5:
        wc(e);
        break;
      case 4:
        Eu();
        break;
      case 31:
        e.memoizedState !== null && Le(e);
        break;
      case 13:
        Le(e);
        break;
      case 19:
        pd(e);
        break;
      case 10:
        Ia(e.type);
        break;
      case 22:
      case 23:
        Le(e), hd(), t !== null && ae(wn);
        break;
      case 24:
        Ia(jt);
    }
  }
  function lo(t, e) {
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
      ht(e, e.return, o);
    }
  }
  function Jl(t, e, a) {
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
                ht(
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
      ht(e, e.return, f);
    }
  }
  function cy(t) {
    var e = t.updateQueue;
    if (e !== null) {
      var a = t.stateNode;
      try {
        yg(e, a);
      } catch (l) {
        ht(t, t.return, l);
      }
    }
  }
  function sy(t, e, a) {
    a.props = Dn(
      t.type,
      t.memoizedProps
    ), a.state = t.memoizedState;
    try {
      a.componentWillUnmount();
    } catch (l) {
      ht(t, e, l);
    }
  }
  function ka(t, e) {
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
            var n = t.stateNode, u = tl(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = Py(u)), l = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new $e(t);
              Me(
                t.child,
                !1,
                fw,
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
      ht(t, e, o);
    }
  }
  function Pt(t, e) {
    var a = t.ref, l = t.refCleanup;
    if (a !== null)
      if (typeof l == "function")
        try {
          l();
        } catch (n) {
          ht(t, e, n);
        } finally {
          t.refCleanup = null, t = t.alternate, t != null && (t.refCleanup = null);
        }
      else if (typeof a == "function")
        try {
          a(null);
        } catch (n) {
          ht(t, e, n);
        }
      else a.current = null;
  }
  function xc(t, e) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && e !== null)
      for (var a = 0; a < e.length; a++)
        l0(
          t.stateNode,
          e[a]
        );
  }
  function Hp(t) {
    for (var e = t.return; e !== null && (Md(e) && l0(t.stateNode, e.stateNode), !Dd(e)); )
      e = e.return;
  }
  function _i(t) {
    for (var e = t.return; e !== null && (Md(e) && rw(t.stateNode, e.stateNode), !Dd(e)); )
      e = e.return;
  }
  function Dd(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function Md(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function Nr(t) {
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
      ht(t, t.return, n);
    }
  }
  function kf(t, e, a) {
    try {
      var l = t.stateNode;
      ZN(l, t.type, a, e), l[Be] = e;
    } catch (n) {
      ht(t, t.return, n);
    }
  }
  function fy(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && Il(t.type) || t.tag === 4;
  }
  function Cf(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || fy(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && Il(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function wr(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? (a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a).insertBefore(n, e) : (e = a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a, e.appendChild(n), a = a._reactRootContainer, a != null || e.onclick !== null || (e.onclick = Aa)), xc(t, l), it = !0;
    else if (n !== 4 && (n === 27 && (xc(t, l), l = null, Il(t.type) && (a = t.stateNode, e = null)), t = t.child, t !== null))
      for (wr(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        wr(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function qc(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? a.insertBefore(n, e) : a.appendChild(n), xc(t, l), it = !0;
    else if (n !== 4 && (n === 27 && (xc(t, l), l = null, Il(t.type) && (a = t.stateNode)), t = t.child, t !== null))
      for (qc(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        qc(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function ry(t) {
    var e = t.stateNode, a = t.memoizedProps;
    try {
      for (var l = t.type, n = e.attributes; n.length; )
        e.removeAttributeNode(n[0]);
      ne(e, l, a), e[te] = t, e[Be] = a;
    } catch (u) {
      ht(t, t.return, u);
    }
  }
  var Lc = !1, je = null;
  function xp(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (Lc = !0);
  }
  var Ca = null;
  function qp() {
    var t = Ca;
    return Ca = null, t;
  }
  var _e = 0;
  function ju(t, e, a, l, n) {
    return _e = 0, dy(
      t.child,
      e,
      a,
      l,
      n
    );
  }
  function dy(t, e, a, l, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (l !== null) {
          var o = Gr(i);
          l.push(o), o.view && (u = !0);
        } else
          u || Gr(i).view && (u = !0);
        Lc = !0, Wy(
          i,
          _e === 0 ? e : e + "_" + _e,
          a
        ), _e++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || dy(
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
  function Ua(t, e) {
    for (; t !== null; )
      t.tag === 5 ? Fy(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && e || Ua(
        t.child,
        e
      )), t = t.sibling;
  }
  function rc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (rc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var e = t.memoizedProps;
          if (e.name == null || e.name === "auto")
            throw Error(N(544));
          var a = e.name;
          e = il(e.default, e.share), e !== "none" && (ju(
            t,
            a,
            e,
            null,
            !1
          ) || Ua(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function Tr(t, e) {
    if (t.tag === 30) {
      var a = t.stateNode, l = t.memoizedProps, n = tl(l, a), u = il(
        l.default,
        a.paired ? l.share : l.enter
      );
      u !== "none" ? ju(t, n, u, null, !1) ? (rc(t), a.paired || e || _u(t, l.onEnter)) : Ua(t.child, !1) : rc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Tr(t, e), t = t.sibling;
    else rc(t);
  }
  function Er(t) {
    if (je !== null && je.size !== 0) {
      var e = je;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var a = t.memoizedProps, l = a.name;
              if (l != null && l !== "auto") {
                var n = e.get(l);
                if (n !== void 0) {
                  var u = il(
                    a.default,
                    a.share
                  );
                  if (u !== "none" && (ju(
                    t,
                    l,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, _u(t, a.onShare)) : Ua(t.child, !1)), e.delete(l), e.size === 0) break;
                }
              }
            }
            Er(t);
          }
          t = t.sibling;
        }
    }
  }
  function zr(t) {
    if (t.tag === 30) {
      var e = t.memoizedProps, a = tl(e, t.stateNode), l = je !== null ? je.get(a) : void 0, n = il(
        e.default,
        l !== void 0 ? e.share : e.exit
      );
      n !== "none" && (ju(t, a, n, null, !1) ? l !== void 0 ? (n = t.stateNode, l.paired = n, n.paired = l, je.delete(a), _u(t, e.onShare)) : _u(t, e.onExit) : Ua(t.child, !1)), je !== null && Er(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        zr(t), t = t.sibling;
    else
      je !== null && Er(t);
  }
  function my(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, a = tl(e, t.stateNode);
        e = il(e.default, e.update), t.flags &= -5, e !== "none" && ju(
          t,
          a,
          e,
          t.memoizedState = [],
          !1
        );
      } else
        (t.subtreeFlags & 33554432) !== 0 && my(t);
      t = t.sibling;
    }
  }
  function Or(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var e = t.stateNode;
            e.paired !== null && (e.paired = null, Ua(t.child, !1));
          }
          Or(t);
        }
        t = t.sibling;
      }
  }
  function dc(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, Ua(t.child, !1), Or(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        dc(t), t = t.sibling;
    else Or(t);
  }
  function hy(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? Ua(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && hy(t), t = t.sibling;
  }
  function Bd(t, e, a, l, n, u, i) {
    for (var o = !1; e !== null; ) {
      if (e.tag === 5) {
        var c = e.stateNode;
        if (u !== null && _e < u.length) {
          var s = u[_e], f = Gr(c);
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
        (t.flags & 4) !== 0 && Wy(
          c,
          _e === 0 ? a : a + "_" + _e,
          n
        ), o && (t.flags & 4) !== 0 || (Ca === null && (Ca = []), Ca.push(
          c,
          _e === 0 ? l : l + "_" + _e,
          e.memoizedProps
        )), _e++;
      } else (e.tag !== 22 || e.memoizedState === null) && (e.tag === 30 && i ? t.flags |= e.flags & 32 : Bd(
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
  function py(t, e) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var a = t.memoizedProps, l = t.stateNode, n = tl(a, l), u = il(a.default, a.update);
        if (e) {
          l = l.clones;
          var i = l === null ? null : l.map(IN);
        } else
          i = t.memoizedState, t.memoizedState = null;
        l = t;
        var o = t.child;
        _e = 0, n = Bd(
          l,
          o,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (e || _u(t, a.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && py(t, e);
      t = t.sibling;
    }
  }
  var $t = !1, ft = !1, Ea = !1, _f = !1, Lp = typeof WeakSet == "function" ? WeakSet : Set, Kt = null, za = !1, bi = !1, jc = !1, kr = !1;
  function TN(t, e, a) {
    if (t = t.containerInfo, Lr = Uu, t = tg(t), ud(t)) {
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
    for (jr = { focusedElem: t, selectionRange: l }, Uu = !1, a = (a & 335544064) === a, Kt = e, e = a ? 9270 : 1024; Kt !== null; ) {
      if (t = Kt, a && (l = t.deletions, l !== null))
        for (u = 0; u < l.length; u++)
          a && zr(l[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        a && xp(t), Ko(a);
      else {
        if (t.tag === 22) {
          if (l = t.alternate, t.memoizedState !== null) {
            l !== null && l.memoizedState === null && a && zr(l), Ko(a);
            continue;
          } else if (l !== null && l.memoizedState !== null) {
            a && xp(t), Ko(a);
            continue;
          }
        }
        l = t.child, (t.subtreeFlags & e) !== 0 && l !== null ? (l.return = t, Kt = l) : (a && my(t), Ko(a));
      }
    }
    je = null;
  }
  function Ko(t) {
    for (; Kt !== null; ) {
      var e = Kt, a = t, l = e.alternate, n = e.flags;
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
              var i = Dn(
                e.type,
                n
              );
              a = u.getSnapshotBeforeUpdate(
                i,
                l
              ), u.__reactInternalSnapshotBeforeUpdate = a;
            } catch (o) {
              ht(e, e.return, o);
            }
          }
          break;
        case 3:
          if ((n & 1024) !== 0) {
            if (l = e.stateNode.containerInfo, a = l.nodeType, a === 9)
              Qr(l);
            else if (a === 1)
              switch (l.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  Qr(l);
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
          a && l !== null && (a = tl(
            l.memoizedProps,
            l.stateNode
          ), n = e.memoizedProps, n = il(n.default, n.update), n !== "none" && ju(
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
        l.return = e.return, Kt = l;
        break;
      }
      Kt = e.return;
    }
  }
  function vy(t, e, a) {
    var l = a.flags;
    switch (a.tag) {
      case 0:
      case 11:
      case 15:
        Oa(t, a), l & 4 && lo(5, a);
        break;
      case 1:
        if (Oa(t, a), l & 4)
          if (t = a.stateNode, e === null)
            try {
              t.componentDidMount();
            } catch (i) {
              ht(a, a.return, i);
            }
          else {
            var n = Dn(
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
              ht(
                a,
                a.return,
                i
              );
            }
          }
        l & 64 && cy(a), l & 512 && ka(a, a.return);
        break;
      case 3:
        if (Oa(t, a), l & 64 && (t = a.updateQueue, t !== null)) {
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
            yg(t, e);
          } catch (i) {
            ht(a, a.return, i);
          }
        }
        break;
      case 27:
        e === null && l & 4 && ry(a);
      case 26:
      case 5:
        Oa(t, a), e === null && l & 4 && Nr(a), l & 512 && ka(a, a.return);
        break;
      case 12:
        Oa(t, a);
        break;
      case 31:
        Oa(t, a), l & 4 && Sy(t, a);
        break;
      case 13:
        Oa(t, a), l & 4 && Ny(t, a), l & 64 && (t = a.memoizedState, t !== null && (t = t.dehydrated, t !== null && (a = UN.bind(
          null,
          a
        ), hw(t, a))));
        break;
      case 22:
        if (l = a.memoizedState !== null || $t, !l) {
          var u = e !== null && e.memoizedState !== null || ft;
          e = $t, n = ft, $t = l, (ft = u) && !n ? (l = 2, (a.subtreeFlags & 8772) !== 0 && (l |= 1), da(
            t,
            a,
            l
          )) : Oa(t, a), $t = e, ft = n;
        }
        break;
      case 30:
        Oa(t, a), l & 512 && ka(a, a.return);
        break;
      case 7:
        l & 512 && ka(a, a.return);
      default:
        Oa(t, a);
    }
  }
  function Cr(t, e) {
    for (t = t.child; t !== null; )
      gy(t, e), t = t.sibling;
  }
  function gy(t, e) {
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
          ht(t, t.return, c);
        }
        _r(t, e);
        break;
      case 6:
        try {
          t.stateNode.nodeValue = e ? "" : t.memoizedProps, it = !0;
        } catch (c) {
          ht(t, t.return, c);
        }
        break;
      case 18:
        try {
          var o = t.stateNode;
          e ? ev(o, !0) : ev(t.stateNode, !1);
        } catch (c) {
          ht(t, t.return, c);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && Cr(t, e);
        break;
      default:
        Cr(t, e);
    }
  }
  function _r(t, e) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var a = t, l = e;
          switch (a.tag) {
            case 4:
              gy(a, l);
              break t;
            case 22:
              a.memoizedState === null && _r(a, l);
              break t;
            default:
              _r(a, l);
          }
        }
        t = t.sibling;
      }
  }
  function yy(t) {
    var e = t.alternate;
    e !== null && (t.alternate = null, yy(e)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (e = t.stateNode, e !== null && Wc(e)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var At = null, ke = !1;
  function ra(t, e, a) {
    for (a = a.child; a !== null; )
      by(t, e, a), a = a.sibling;
  }
  function by(t, e, a) {
    if (Qe && typeof Qe.onCommitFiberUnmount == "function")
      try {
        Qe.onCommitFiberUnmount(Wi, a);
      } catch {
      }
    switch (a.tag) {
      case 26:
        ft || Pt(a, e), ra(
          t,
          e,
          a
        ), a.memoizedState ? a.memoizedState.count-- : a.stateNode && !ft && (a = a.stateNode, a.parentNode.removeChild(a));
        break;
      case 27:
        ft || Pt(a, e), _i(a);
        var l = At, n = ke;
        Il(a.type) && (At = a.stateNode, ke = !1), ra(
          t,
          e,
          a
        ), i0(
          a.stateNode,
          a.type,
          a.memoizedProps
        ), At = l, ke = n;
        break;
      case 5:
        ft || Pt(a, e), _i(a);
      case 6:
        if (a.tag === 6 && _i(a), l = At, n = ke, At = null, ra(
          t,
          e,
          a
        ), At = l, ke = n, At !== null)
          if (ke)
            try {
              (At.nodeType === 9 ? At.body : At.nodeName === "HTML" ? At.ownerDocument.body : At).removeChild(a.stateNode), it = !0;
            } catch (u) {
              ht(
                a,
                e,
                u
              );
            }
          else
            try {
              At.removeChild(a.stateNode), it = !0;
            } catch (u) {
              ht(
                a,
                e,
                u
              );
            }
        break;
      case 18:
        At !== null && (ke ? (t = At, tv(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          a.stateNode
        ), Hu(t)) : tv(At, a.stateNode));
        break;
      case 4:
        l = At, n = ke, At = a.stateNode.containerInfo, ke = !0, ra(
          t,
          e,
          a
        ), At = l, ke = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        Jl(2, a, e), ft || Jl(4, a, e), ra(
          t,
          e,
          a
        );
        break;
      case 1:
        ft || (Pt(a, e), l = a.stateNode, typeof l.componentWillUnmount == "function" && sy(
          a,
          e,
          l
        )), ra(
          t,
          e,
          a
        );
        break;
      case 21:
        ra(
          t,
          e,
          a
        );
        break;
      case 22:
        ft = (l = ft) || a.memoizedState !== null, ra(
          t,
          e,
          a
        ), ft = l;
        break;
      case 30:
        Pt(a, e), ra(
          t,
          e,
          a
        );
        break;
      case 7:
        ft || Pt(a, e), ra(
          t,
          e,
          a
        );
        break;
      default:
        ra(
          t,
          e,
          a
        );
    }
  }
  function Sy(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        Hu(t);
      } catch (a) {
        ht(e, e.return, a);
      }
    }
  }
  function Ny(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        Hu(t);
      } catch (a) {
        ht(e, e.return, a);
      }
  }
  function EN(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var e = t.stateNode;
        return e === null && (e = t.stateNode = new Lp()), e;
      case 22:
        return t = t.stateNode, e = t._retryCache, e === null && (e = t._retryCache = new Lp()), e;
      default:
        throw Error(N(435, t.tag));
    }
  }
  function Jo(t, e) {
    var a = EN(t);
    e.forEach(function(l) {
      if (!a.has(l)) {
        a.add(l);
        var n = HN.bind(null, t, l);
        l.then(n, n);
      }
    });
  }
  function ye(t, e, a) {
    var l = e.deletions;
    if (l !== null)
      for (var n = 0; n < l.length; n++) {
        var u = l[n], i = t, o = e, c = o;
        t: for (; c !== null; ) {
          switch (c.tag) {
            case 27:
              if (Il(c.type)) {
                At = c.stateNode, ke = !1;
                break t;
              }
              break;
            case 5:
              At = c.stateNode, ke = !1;
              break t;
            case 3:
            case 4:
              At = c.stateNode.containerInfo, ke = !0;
              break t;
          }
          c = c.return;
        }
        if (At === null) throw Error(N(160));
        by(i, o, u), At = null, ke = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (e.subtreeFlags & 13886)
      for (e = e.child; e !== null; )
        wy(e, t, a), e = e.sibling;
  }
  var ma = null;
  function wy(t, e, a) {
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
        ye(e, t, a), be(t), n & 4 && (Jl(3, t, t.return), lo(3, t), Jl(5, t, t.return));
        break;
      case 1:
        ye(e, t, a), be(t), n & 512 && (ft || l === null || Pt(l, l.return)), n & 64 && $t && (t = t.updateQueue, t !== null && (e = t.callbacks, e !== null && (a = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = a === null ? e : a.concat(e))));
        break;
      case 26:
        if (u = ma, ye(e, t, a), be(t), n & 512 && (ft || l === null || Pt(l, l.return)), n & 4)
          if (n = l !== null ? l.memoizedState : null, a = t.memoizedState, l === null)
            if (a === null)
              if (t.stateNode === null)
                if ($t)
                  t.stateNode = Jy(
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
                        l = n.getElementsByTagName("title")[0], (!l || l[Pi] || l[te] || l.namespaceURI === "http://www.w3.org/2000/svg" || l.hasAttribute("itemprop")) && (l = n.createElement(e), n.head.insertBefore(
                          l,
                          n.querySelector("head > title")
                        )), ne(l, e, a), l[te] = t, Jt(l), e = l;
                        break t;
                      case "link":
                        if (u = sv(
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
                        l = n.createElement(e), ne(l, e, a), n.head.appendChild(l);
                        break;
                      case "meta":
                        if (u = sv(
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
                        l = n.createElement(e), ne(l, e, a), n.head.appendChild(l);
                        break;
                      default:
                        throw Error(N(468, e));
                    }
                    l[te] = t, Jt(l), e = l;
                  }
                  t.stateNode = e;
                }
              else
                $t || Zr(u, t.type, t.stateNode);
            else
              t.stateNode = cv(
                u,
                a,
                t.memoizedProps
              );
          else
            n !== a ? (n === null ? (e = l.stateNode, e === null || ft || e.parentNode.removeChild(e)) : n.count--, a === null ? $t || Zr(u, t.type, t.stateNode) : cv(u, a, t.memoizedProps)) : a === null && t.stateNode !== null && kf(
              t,
              t.memoizedProps,
              l.memoizedProps
            );
        break;
      case 27:
        ye(e, t, a), be(t), n & 512 && (ft || l === null || Pt(l, l.return)), l !== null && n & 4 && kf(
          t,
          t.memoizedProps,
          l.memoizedProps
        );
        break;
      case 5:
        if (u = Ea, Ea = !1, ye(e, t, a), Ea = u, be(t), n & 512 && (ft || l === null || Pt(l, l.return)), t.flags & 32) {
          e = t.stateNode;
          try {
            Ou(e, ""), it = !0;
          } catch (f) {
            ht(t, t.return, f);
          }
        }
        n & 4 && t.stateNode != null && (e = t.memoizedProps, kf(
          t,
          e,
          l !== null ? l.memoizedProps : e
        )), n & 1024 && (_f = !0);
        break;
      case 6:
        if (ye(e, t, a), be(t), n & 4) {
          if (t.stateNode === null)
            throw Error(N(162));
          e = t.memoizedProps, a = t.stateNode;
          try {
            a.nodeValue = e, it = !0;
          } catch (f) {
            ht(t, t.return, f);
          }
        }
        break;
      case 3:
        if (it = !1, vc = null, u = ma, ma = Vi(e.containerInfo), ye(e, t, a), ma = u, be(t), n & 4 && l !== null && l.memoizedState.isDehydrated)
          try {
            Hu(e.containerInfo);
          } catch (f) {
            ht(t, t.return, f);
          }
        _f && (_f = !1, Ty(t)), it = !1;
        break;
      case 4:
        n = Ea, Ea = $t, l = Vh(), u = ma, ma = Vi(
          t.stateNode.containerInfo
        ), ye(e, t, a), be(t), ma = u, it && bi && (jc = !0), it = l, Ea = n;
        break;
      case 12:
        ye(e, t, a), be(t);
        break;
      case 31:
        ye(e, t, a), be(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Jo(t, e)));
        break;
      case 13:
        ye(e, t, a), be(t), t.child.flags & 8192 && t.memoizedState !== null != (l !== null && l.memoizedState !== null) && (ss = Ge()), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Jo(t, e)));
        break;
      case 22:
        u = t.memoizedState !== null, i = l !== null && l.memoizedState !== null;
        var o = $t, c = ft, s = Ea;
        $t = o || u, Ea = s || u, ft = c || i, ye(e, t, a), ft = c, Ea = s, $t = o, be(t), n & 8192 && (e = t.stateNode, e._visibility = u ? e._visibility & -2 : e._visibility | 1, !u || l === null || i || $t || ft || (e = i || ft, a = $t, l = ft, $t = u || $t, ft = e, Ol(t, 2), $t = a, ft = l), !u && Ea || Cr(t, u)), n & 4 && (e = t.updateQueue, e !== null && (a = e.retryQueue, a !== null && (e.retryQueue = null, Jo(t, a))));
        break;
      case 19:
        ye(e, t, a), be(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, Jo(t, e)));
        break;
      case 30:
        n & 512 && (ft || l === null || Pt(l, l.return)), n = Vh(), u = bi, i = (a & 335544064) === a, o = t.memoizedProps, bi = i && il(
          o.default,
          o.update
        ) !== "none", ye(e, t, a), be(t), i && l !== null && it && (t.flags |= 4), bi = u, it = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (ft || l === null || Pt(l, l.return)), l && l.stateNode !== null && (l.stateNode._fragmentFiber = t);
      default:
        ye(e, t, a), be(t);
    }
  }
  function be(t) {
    var e = t.flags;
    if (e & 2) {
      try {
        for (var a, l = t.return; l !== null; ) {
          if (fy(l)) {
            a = l;
            break;
          }
          l = l.return;
        }
        l = null;
        for (var n = t.return; n !== null; ) {
          if (Md(n)) {
            var u = n.stateNode;
            l === null ? l = [u] : l.push(u);
          }
          if (Dd(n)) break;
          n = n.return;
        }
        var i = l;
        if (a == null) throw Error(N(160));
        switch (a.tag) {
          case 27:
            var o = a.stateNode, c = Cf(t);
            qc(
              t,
              c,
              o,
              i
            );
            break;
          case 5:
            var s = a.stateNode;
            a.flags & 32 && (Ou(s, ""), a.flags &= -33);
            var f = Cf(t);
            qc(
              t,
              f,
              s,
              i
            );
            break;
          case 3:
          case 4:
            var p = a.stateNode.containerInfo, d = Cf(t);
            wr(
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
        ht(t, t.return, h);
      }
      t.flags &= -3;
    }
    e & 4096 && (t.flags &= -4097);
  }
  function Ty(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var e = t;
        Ty(e), e.tag === 5 && e.flags & 1024 && (e = e.stateNode, Uu = !0, e.reset(), Uu = !1), t = t.sibling;
      }
  }
  function In(t, e) {
    if (e.subtreeFlags & 9270)
      for (e = e.child; e !== null; )
        Ey(e, t), e = e.sibling;
    else py(e, !1);
  }
  function Ey(t, e) {
    var a = t.alternate;
    if (a === null) Tr(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (kr = za = !1, qp(), In(e, t), !za && !jc) {
            if (t = Ca, t !== null)
              for (var l = 0; l < t.length; l += 3) {
                a = t[l];
                var n = t[l + 1];
                Fy(a, t[l + 2]), a = a.ownerDocument.documentElement, a !== null && a.animate(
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
            )), kr = !0;
          }
          Ca = null;
          break;
        case 5:
          In(e, t);
          break;
        case 4:
          l = za, za = !1, In(e, t), za && (jc = !0), za = l;
          break;
        case 22:
          t.memoizedState === null && (a.memoizedState !== null ? Tr(t, !1) : In(e, t));
          break;
        case 30:
          l = za, n = qp(), za = !1, In(e, t), za && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          e = tl(u, i), i = tl(a.memoizedProps, i);
          var o = il(u.default, u.update);
          o === "none" ? e = !1 : (u = a.memoizedState, a.memoizedState = null, a = t.child, _e = 0, e = Bd(
            t,
            a,
            e,
            i,
            o,
            u,
            !0
          ), _e !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && e ? (_u(
            t,
            t.memoizedProps.onUpdate
          ), Ca = n) : n !== null && (n.push.apply(n, Ca), Ca = n), za = (t.flags & 32) !== 0 ? !0 : l;
          break;
        default:
          In(e, t);
      }
  }
  function Oa(t, e) {
    if (e.subtreeFlags & 8772)
      for (e = e.child; e !== null; )
        vy(t, e.alternate, e), e = e.sibling;
  }
  function Ol(t, e) {
    for (t = t.child; t !== null; ) {
      var a = t, l = e;
      switch (a.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          Jl(4, a, a.return), Ol(
            a,
            l
          );
          break;
        case 1:
          Pt(a, a.return);
          var n = a.stateNode;
          typeof n.componentWillUnmount == "function" && sy(
            a,
            a.return,
            n
          ), Ol(
            a,
            l
          );
          break;
        case 27:
          (l & 2) !== 0 && i0(
            a.stateNode,
            a.type,
            a.memoizedProps
          );
        case 5:
          Pt(a, a.return), a.tag !== 5 && a.tag !== 27 || _i(a), Ol(
            a,
            l
          );
          break;
        case 6:
          _i(a);
          break;
        case 26:
          Pt(a, a.return), n = a.stateNode, a.memoizedState !== null || n === null || ft || n.parentNode.removeChild(n), Ol(
            a,
            l
          );
          break;
        case 22:
          a.memoizedState === null && Ol(
            a,
            l
          );
          break;
        case 30:
          Pt(a, a.return), Ol(
            a,
            l
          );
          break;
        case 7:
          Pt(a, a.return);
        default:
          Ol(
            a,
            l
          );
      }
      t = t.sibling;
    }
  }
  function da(t, e, a) {
    for (a = (e.subtreeFlags & 8772) !== 0 ? a : a & -2, e = e.child; e !== null; ) {
      var l = e.alternate, n = t, u = e, i = u.flags, o = (a & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          da(
            n,
            u,
            a
          ), lo(4, u);
          break;
        case 1:
          if (da(
            n,
            u,
            a
          ), l = u, n = l.stateNode, typeof n.componentDidMount == "function")
            try {
              n.componentDidMount();
            } catch (f) {
              ht(l, l.return, f);
            }
          if (l = u, n = l.updateQueue, n !== null) {
            var c = l.stateNode;
            try {
              var s = n.shared.hiddenCallbacks;
              if (s !== null)
                for (n.shared.hiddenCallbacks = null, n = 0; n < s.length; n++)
                  gg(s[n], c);
            } catch (f) {
              ht(l, l.return, f);
            }
          }
          o && i & 64 && cy(u), ka(u, u.return);
          break;
        case 27:
          (a & 2) !== 0 && ry(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || Hp(u), da(
            n,
            u,
            a
          ), o && l === null && i & 4 && Nr(u), ka(u, u.return);
          break;
        case 6:
          Hp(u);
          break;
        case 26:
          c = u.stateNode, u.memoizedState !== null || c === null || $t || Zr(
            Vi(c.ownerDocument),
            u.type,
            c
          ), da(
            n,
            u,
            a
          ), o && l === null && i & 4 && Nr(u), ka(u, u.return);
          break;
        case 12:
          da(
            n,
            u,
            a
          );
          break;
        case 31:
          da(
            n,
            u,
            a
          ), o && i & 4 && Sy(n, u);
          break;
        case 13:
          da(
            n,
            u,
            a
          ), o && i & 4 && Ny(n, u);
          break;
        case 22:
          u.memoizedState === null && da(
            n,
            u,
            a
          ), ka(u, u.return);
          break;
        case 30:
          da(
            n,
            u,
            a
          ), ka(u, u.return);
          break;
        case 7:
          ka(u, u.return);
        default:
          da(
            n,
            u,
            a
          );
      }
      e = e.sibling;
    }
  }
  function Rd(t, e) {
    var a = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), t = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (t = e.memoizedState.cachePool.pool), t !== a && (t != null && t.refCount++, a != null && eo(a));
  }
  function Ud(t, e) {
    t = null, e.alternate !== null && (t = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== t && (e.refCount++, t != null && eo(t));
  }
  function Fe(t, e, a, l) {
    var n = (a & 335544064) === a;
    if (e.subtreeFlags & (n ? 10262 : 10256))
      for (e = e.child; e !== null; )
        zy(
          t,
          e,
          a,
          l
        ), e = e.sibling;
    else n && hy(e);
  }
  function zy(t, e, a, l) {
    var n = (a & 335544064) === a;
    n && e.alternate === null && e.return !== null && e.return.alternate !== null && dc(e);
    var u = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        Fe(
          t,
          e,
          a,
          l
        ), u & 2048 && lo(9, e);
        break;
      case 1:
        Fe(
          t,
          e,
          a,
          l
        );
        break;
      case 3:
        Fe(
          t,
          e,
          a,
          l
        ), n && kr && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, e.alternate !== null && (u = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== u && (e.refCount++, u != null && eo(u)));
        break;
      case 12:
        if (u & 2048) {
          Fe(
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
            ht(e, e.return, s);
          }
        } else
          Fe(
            t,
            e,
            a,
            l
          );
        break;
      case 31:
        Fe(
          t,
          e,
          a,
          l
        );
        break;
      case 13:
        Fe(
          t,
          e,
          a,
          l
        );
        break;
      case 23:
        break;
      case 22:
        i = e.stateNode, o = e.alternate, e.memoizedState !== null ? (n && o !== null && o.memoizedState === null && dc(o), i._visibility & 2 ? Fe(
          t,
          e,
          a,
          l
        ) : Ai(
          t,
          e
        )) : (n && o !== null && o.memoizedState !== null && dc(e), i._visibility & 2 ? Fe(
          t,
          e,
          a,
          l
        ) : (i._visibility |= 2, tu(
          t,
          e,
          a,
          l,
          (e.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && Rd(o, e);
        break;
      case 24:
        Fe(
          t,
          e,
          a,
          l
        ), u & 2048 && Ud(e.alternate, e);
        break;
      case 30:
        n && (u = e.alternate, u !== null && (Ua(u.child, !0), Ua(e.child, !0))), Fe(
          t,
          e,
          a,
          l
        );
        break;
      default:
        Fe(
          t,
          e,
          a,
          l
        );
    }
  }
  function tu(t, e, a, l, n) {
    for (n = n && ((e.subtreeFlags & 10256) !== 0 || !1), e = e.child; e !== null; ) {
      var u = t, i = e, o = a, c = l, s = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          tu(
            u,
            i,
            o,
            c,
            n
          ), lo(8, i);
          break;
        case 23:
          break;
        case 22:
          var f = i.stateNode;
          i.memoizedState !== null ? f._visibility & 2 ? tu(
            u,
            i,
            o,
            c,
            n
          ) : Ai(
            u,
            i
          ) : (f._visibility |= 2, tu(
            u,
            i,
            o,
            c,
            n
          )), n && s & 2048 && Rd(
            i.alternate,
            i
          );
          break;
        case 24:
          tu(
            u,
            i,
            o,
            c,
            n
          ), n && s & 2048 && Ud(i.alternate, i);
          break;
        default:
          tu(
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
  function Ai(t, e) {
    if (e.subtreeFlags & 10256)
      for (e = e.child; e !== null; ) {
        var a = t, l = e, n = l.flags;
        switch (l.tag) {
          case 22:
            Ai(a, l), n & 2048 && Rd(
              l.alternate,
              l
            );
            break;
          case 24:
            Ai(a, l), n & 2048 && Ud(l.alternate, l);
            break;
          default:
            Ai(a, l);
        }
        e = e.sibling;
      }
  }
  var gn = 8192;
  function hn(t, e, a) {
    if (t.subtreeFlags & gn)
      for (t = t.child; t !== null; )
        Oy(
          t,
          e,
          a
        ), t = t.sibling;
  }
  function Oy(t, e, a) {
    switch (t.tag) {
      case 26:
        hn(
          t,
          e,
          a
        ), t.flags & gn && (t.memoizedState !== null ? Cw(
          a,
          ma,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (e & 335544128) === e && rv(a, t)));
        break;
      case 5:
        hn(
          t,
          e,
          a
        ), t.flags & gn && (t = t.stateNode, (e & 335544128) === e && rv(a, t));
        break;
      case 3:
      case 4:
        var l = ma;
        ma = Vi(t.stateNode.containerInfo), hn(
          t,
          e,
          a
        ), ma = l;
        break;
      case 22:
        t.memoizedState === null && (l = t.alternate, l !== null && l.memoizedState !== null ? (l = gn, gn = 16777216, hn(
          t,
          e,
          a
        ), gn = l) : hn(
          t,
          e,
          a
        ));
        break;
      case 30:
        if ((t.flags & gn) !== 0 && (l = t.memoizedProps.name, l != null && l !== "auto")) {
          var n = t.stateNode;
          n.paired = null, je === null && (je = /* @__PURE__ */ new Map()), je.set(l, n);
        }
        hn(
          t,
          e,
          a
        );
        break;
      default:
        hn(
          t,
          e,
          a
        );
    }
  }
  function ky(t) {
    var e = t.alternate;
    if (e !== null && (t = e.child, t !== null)) {
      e.child = null;
      do
        e = t.sibling, t.sibling = null, t = e;
      while (t !== null);
    }
  }
  function di(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          Kt = l, _y(
            l,
            t
          );
        }
      ky(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        Cy(t), t = t.sibling;
  }
  function Cy(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        di(t), t.flags & 2048 && Jl(9, t, t.return);
        break;
      case 3:
        di(t);
        break;
      case 12:
        di(t);
        break;
      case 22:
        var e = t.stateNode;
        t.memoizedState !== null && e._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (e._visibility &= -3, mc(t)) : di(t);
        break;
      default:
        di(t);
    }
  }
  function mc(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          Kt = l, _y(
            l,
            t
          );
        }
      ky(t);
    }
    for (t = t.child; t !== null; ) {
      switch (e = t, e.tag) {
        case 0:
        case 11:
        case 15:
          Jl(8, e, e.return), mc(e);
          break;
        case 22:
          a = e.stateNode, a._visibility & 2 && (a._visibility &= -3, mc(e));
          break;
        default:
          mc(e);
      }
      t = t.sibling;
    }
  }
  function _y(t, e) {
    for (; Kt !== null; ) {
      var a = Kt;
      switch (a.tag) {
        case 0:
        case 11:
        case 15:
          Jl(8, a, e);
          break;
        case 23:
        case 22:
          if (a.memoizedState !== null && a.memoizedState.cachePool !== null) {
            var l = a.memoizedState.cachePool.pool;
            l != null && l.refCount++;
          }
          break;
        case 24:
          eo(a.memoizedState.cache);
      }
      if (l = a.child, l !== null) l.return = a, Kt = l;
      else
        t: for (a = t; Kt !== null; ) {
          l = Kt;
          var n = l.sibling, u = l.return;
          if (yy(l), l === a) {
            Kt = null;
            break t;
          }
          if (n !== null) {
            n.return = u, Kt = n;
            break t;
          }
          Kt = u;
        }
    }
  }
  var zN = {
    getCacheForType: function(t) {
      var e = ee(jt), a = e.data.get(t);
      return a === void 0 && (a = t(), e.data.set(t, a)), a;
    },
    cacheSignal: function() {
      return ee(jt).controller.signal;
    }
  }, ON = typeof WeakMap == "function" ? WeakMap : Map, ot = 0, vt = null, tt = null, et = 0, dt = 0, xe = null, Bl = !1, Yu = !1, Hd = !1, nl = 0, Ut = 0, Wl = 0, En = 0, Yc = 0, Ye = 0, Cu = 0, Di = null, Ce = null, Ar = !1, ss = 0, Ay = 0, Gc = 1 / 0, Qc = null, Gl = null, Mt = 0, pa = null, Mn = null, Ra = 0, Dr = 0, Mr = null, Dy = null, Nu = null, wu = null, Tu = null, Mi = 0, hc = null;
  function Ve() {
    return (ot & 2) !== 0 && et !== 0 ? et & -et : G.T !== null ? qd() : Uv();
  }
  function My() {
    if (Ye === 0)
      if ((et & 536870912) === 0 || J) {
        var t = Ho;
        Ho <<= 1, (Ho & 3932160) === 0 && (Ho = 262144), Ye = t;
      } else Ye = 536870912;
    return t = ue.current, t !== null && (t.flags |= 32), Ye;
  }
  function _u(t, e) {
    if (e != null) {
      var a = t.stateNode, l = a.ref;
      l === null && (l = a.ref = Py(
        tl(t.memoizedProps, a)
      )), wu === null && (wu = []), wu.push(e.bind(null, l));
    }
  }
  function De(t, e, a) {
    (t === vt && (dt === 2 || dt === 9) || t.cancelPendingCommit !== null) && (Au(t, 0), Rl(
      t,
      et,
      Ye,
      !1
    )), Ii(t, a), ((ot & 2) === 0 || t !== vt) && (t === vt && ((ot & 2) === 0 && (En |= a), Ut === 4 && Rl(
      t,
      et,
      Ye,
      !1
    )), xa(t));
  }
  function By(t, e, a) {
    if ((ot & 6) !== 0) throw Error(N(327));
    var l = !a && (e & 127) === 0 && (e & t.expiredLanes) === 0 || Fi(t, e), n = l ? _N(t, e) : Af(t, e, !0), u = l;
    do {
      if (n === 0) {
        Yu && !l && Rl(t, e, 0, !1);
        break;
      } else {
        if (a = t.current.alternate, u && !kN(a)) {
          n = Af(t, e, !1), u = !1;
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
              n = Di;
              var c = o.current.memoizedState.isDehydrated;
              if (c && (Au(o, i).flags |= 256), i = Af(
                o,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (Hd && !c) {
                  o.errorRecoveryDisabledLanes |= u, En |= u, n = 4;
                  break t;
                }
                u = Ce, Ce = n, u !== null && (Ce === null ? Ce = u : Ce.push.apply(
                  Ce,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          Au(t, 0), Rl(t, e, 0, !0);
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
              Rl(
                l,
                e,
                Ye,
                !Bl
              );
              break t;
            case 2:
              Ce = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(N(329));
          }
          if ((e & 62914560) === e && (n = ss + 300 - Ge(), 10 < n)) {
            if (Rl(
              l,
              e,
              Ye,
              !Bl
            ), Jc(l, 0, !0) !== 0) break t;
            Ra = e, l.timeoutHandle = jd(
              jp.bind(
                null,
                l,
                a,
                Ce,
                Qc,
                Ar,
                e,
                Ye,
                En,
                Cu,
                Bl,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          jp(
            l,
            a,
            Ce,
            Qc,
            Ar,
            e,
            Ye,
            En,
            Cu,
            Bl,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    xa(t);
  }
  function jp(t, e, a, l, n, u, i, o, c, s, f, p, d, h) {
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
      unsuspend: Aa
    }, je = null, Oy(
      e,
      u,
      p
    ), T && (b = p, T = t.containerInfo, T = (T.nodeType === 9 ? T : T.ownerDocument).__reactViewTransition, T != null && (b.count++, b.waitingForViewTransition = !0, b = Zi.bind(b), T.finished.then(b, b))), b = (u & 62914560) === u ? ss - Ge() : (u & 4194048) === u ? Ay - Ge() : 0, b = _w(
      p,
      b
    ), b !== null)) {
      Ra = u, t.cancelPendingCommit = b(
        Gp.bind(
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
      ), Rl(t, u, i, !s);
      return;
    }
    Gp(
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
  function kN(t) {
    for (var e = t; ; ) {
      var a = e.tag;
      if ((a === 0 || a === 11 || a === 15) && e.flags & 16384 && (a = e.updateQueue, a !== null && (a = a.stores, a !== null)))
        for (var l = 0; l < a.length; l++) {
          var n = a[l], u = n.getSnapshot;
          n = n.value;
          try {
            if (!Ze(u(), n)) return !1;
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
  function Rl(t, e, a, l) {
    e = Av(t, e), e &= ~Yc, e &= ~En, t.suspendedLanes |= e, t.pingedLanes &= ~e, l && (t.warmLanes |= e), l = t.expirationTimes;
    for (var n = e; 0 < n; ) {
      var u = 31 - Xe(n), i = 1 << u;
      l[u] = -1, n &= ~i;
    }
    a !== 0 && Mv(t, a, e);
  }
  function fs() {
    return (ot & 6) === 0 ? (no(0, !1), !1) : !0;
  }
  function xd() {
    if (tt !== null) {
      if (dt === 0)
        var t = tt.return;
      else
        t = tt, Wa = xn = null, Sd(t), yu = null, Li = 0, t = tt;
      for (; t !== null; )
        oy(t.alternate, t), t = t.return;
      tt = null;
    }
  }
  function Au(t, e) {
    var a = t.timeoutHandle;
    return a !== -1 && (t.timeoutHandle = -1, JN(a)), a = t.cancelPendingCommit, a !== null && (t.cancelPendingCommit = null, a()), Ra = 0, xd(), vt = t, tt = a = Fa(t.current, null), et = e, dt = 0, xe = null, Bl = !1, Yu = Fi(t, e), Hd = !1, Cu = Ye = Yc = En = Wl = Ut = 0, Ce = Di = null, Ar = !1, nl = Av(t, e), ts(), a;
  }
  function Ry(t, e) {
    $ = null, G.H = Uc, e === Lu || e === ls ? (e = mp(), dt = 3) : e === dd ? (e = mp(), dt = 4) : dt = e === Cd ? 8 : e !== null && typeof e == "object" && typeof e.then == "function" ? 6 : 1, xe = e, tt === null && (Ut = 1, Hc(
      t,
      aa(e, t.current)
    ));
  }
  function Uy() {
    var t = ue.current;
    return t === null ? !0 : (et & 4194048) === et ? re === null : (et & 62914560) === et || (et & 536870912) !== 0 ? t === re : !1;
  }
  function Hy() {
    var t = G.H;
    return G.H = Uc, t === null ? Uc : t;
  }
  function xy() {
    var t = G.A;
    return G.A = zN, t;
  }
  function Xc() {
    Ut = 4, Bl || (et & 4194048) !== et && ue.current !== null || (Yu = !0), (Wl & 134217727) === 0 && (En & 134217727) === 0 || vt === null || Rl(
      vt,
      et,
      Ye,
      !1
    );
  }
  function Af(t, e, a) {
    var l = ot;
    ot |= 2;
    var n = Hy(), u = xy();
    (vt !== t || et !== e) && (Qc = null, Au(t, e)), e = !1;
    var i = Ut;
    t: do
      try {
        if (dt !== 0 && tt !== null) {
          var o = tt, c = xe;
          switch (dt) {
            case 8:
              xd(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              ue.current === null && (e = !0);
              var s = dt;
              if (dt = 0, xe = null, mu(t, o, c, s), a && Yu) {
                i = 0;
                break t;
              }
              break;
            default:
              s = dt, dt = 0, xe = null, mu(t, o, c, s);
          }
        }
        CN(), i = Ut;
        break;
      } catch (f) {
        Ry(t, f);
      }
    while (!0);
    return e && t.shellSuspendCounter++, Wa = xn = null, ot = l, G.H = n, G.A = u, tt === null && (vt = null, et = 0, ts()), i;
  }
  function CN() {
    for (; tt !== null; ) qy(tt);
  }
  function _N(t, e) {
    var a = ot;
    ot |= 2;
    var l = Hy(), n = xy();
    vt !== t || et !== e ? (Qc = null, Gc = Ge() + 500, Au(t, e)) : Yu = Fi(
      t,
      e
    );
    t: do
      try {
        if (dt !== 0 && tt !== null) {
          e = tt;
          var u = xe;
          e: switch (dt) {
            case 1:
              dt = 0, xe = null, mu(t, e, u, 1);
              break;
            case 2:
            case 9:
              if (dp(u)) {
                dt = 0, xe = null, Yp(e);
                break;
              }
              e = function() {
                dt !== 2 && dt !== 9 || vt !== t || (dt = 7), xa(t);
              }, u.then(e, e);
              break t;
            case 3:
              dt = 7;
              break t;
            case 4:
              dt = 5;
              break t;
            case 7:
              dp(u) ? (dt = 0, xe = null, Yp(e)) : (dt = 0, xe = null, mu(t, e, u, 7));
              break;
            case 5:
              var i = null;
              switch (tt.tag) {
                case 26:
                  i = tt.memoizedState;
                case 5:
                case 27:
                  var o = tt;
                  if (i ? s0(i) : o.stateNode.complete) {
                    dt = 0, xe = null;
                    var c = o.sibling;
                    if (c !== null) tt = c;
                    else {
                      var s = o.return;
                      s !== null ? (tt = s, rs(s)) : tt = null;
                    }
                    break e;
                  }
              }
              dt = 0, xe = null, mu(t, e, u, 5);
              break;
            case 6:
              dt = 0, xe = null, mu(t, e, u, 6);
              break;
            case 8:
              xd(), Ut = 6;
              break t;
            default:
              throw Error(N(462));
          }
        }
        AN();
        break;
      } catch (f) {
        Ry(t, f);
      }
    while (!0);
    return Wa = xn = null, G.H = l, G.A = n, ot = a, tt !== null ? 0 : (vt = null, et = 0, ts(), Ut);
  }
  function AN() {
    for (; tt !== null && !$b(); )
      qy(tt);
  }
  function qy(t) {
    var e = iy(t.alternate, t, nl);
    t.memoizedProps = t.pendingProps, e === null ? rs(t) : tt = e;
  }
  function Yp(t) {
    var e = t, a = e.alternate;
    switch (e.tag) {
      case 15:
      case 0:
        e = _p(
          a,
          e,
          e.pendingProps,
          e.type,
          void 0,
          et
        );
        break;
      case 11:
        e = _p(
          a,
          e,
          e.pendingProps,
          e.type.render,
          e.ref,
          et
        );
        break;
      case 5:
        Sd(e);
        var l = e;
        l === Wt && (J ? (Cc(l), l.tag === 5 && l.stateNode != null && (Tt = l.stateNode)) : (Cc(l), J = !0));
      default:
        oy(a, e), e = tt = cg(e, nl), e = iy(a, e, nl);
    }
    t.memoizedProps = t.pendingProps, e === null ? rs(t) : tt = e;
  }
  function mu(t, e, a, l) {
    Wa = xn = null, Sd(e), yu = null, Li = 0;
    var n = e.return;
    try {
      if (gN(
        t,
        n,
        e,
        a,
        et
      )) {
        Ut = 1, Hc(
          t,
          aa(a, t.current)
        ), tt = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw tt = n, u;
      Ut = 1, Hc(
        t,
        aa(a, t.current)
      ), tt = null;
      return;
    }
    e.flags & 32768 ? (J || l === 1 ? t = !0 : Yu || (et & 536870912) !== 0 ? t = !1 : (Bl = t = !0, (l === 2 || l === 9 || l === 3 || l === 6) && (l = ue.current, l !== null && l.tag === 13 && (l.flags |= 16384))), Ly(e, t)) : rs(e);
  }
  function rs(t) {
    var e = t;
    do {
      if ((e.flags & 32768) !== 0) {
        Ly(
          e,
          Bl
        );
        return;
      }
      t = e.return;
      var a = NN(
        e.alternate,
        e,
        nl
      );
      if (a !== null) {
        tt = a;
        return;
      }
      if (e = e.sibling, e !== null) {
        tt = e;
        return;
      }
      tt = e = t;
    } while (e !== null);
    Ut === 0 && (Ut = 5);
  }
  function Ly(t, e) {
    do {
      var a = wN(t.alternate, t);
      if (a !== null) {
        a.flags &= 32767, tt = a;
        return;
      }
      if (a = t.return, a !== null && (a.flags |= 32768, a.subtreeFlags = 0, a.deletions = null), !e && (t = t.sibling, t !== null)) {
        tt = t;
        return;
      }
      tt = t = a;
    } while (t !== null);
    Ut = 6, tt = null;
  }
  function Gp(t, e, a, l, n, u, i, o, c, s, f, p) {
    t.cancelPendingCommit = null;
    do
      ds();
    while (Mt !== 0);
    if ((ot & 6) !== 0) throw Error(N(327));
    if (e !== null) {
      if (e === t.current) throw Error(N(177));
      t === vt && (tt = vt = null, et = 0), Mn = e, pa = t, Ra = a, Mr = n, Dy = l, DN(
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
  function DN(t, e, a, l, n, u, i) {
    var o = e.lanes | e.childLanes;
    if (Dr = o, o |= id, lS(
      t,
      a,
      o,
      l,
      n,
      u
    ), wu = null, (a & 335544064) === a ? (Tu = uN(t), l = 10262) : (Tu = null, l = 10256), (e.subtreeFlags & l) !== 0 || (e.flags & l) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, xN(Tc, function() {
      return Hr(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), Lc = !1, l = (e.flags & 13878) !== 0, (e.subtreeFlags & 13878) !== 0 || l) {
      l = G.T, G.T = null, n = ct.p, ct.p = 2, u = ot, ot |= 4;
      try {
        TN(t, e, a);
      } finally {
        ot = u, ct.p = n, G.T = l;
      }
    }
    Mt = 1, Lc ? Nu = ew(
      i,
      t.containerInfo,
      Tu,
      Br,
      Rr,
      BN,
      Ur,
      Hr,
      MN,
      null,
      null
    ) : (Br(), Rr(), Ur());
  }
  function MN(t) {
    if (Mt !== 0) {
      var e = pa.onRecoverableError;
      e(t, { componentStack: null });
    }
  }
  function BN() {
    Mt === 3 && (Mt = 0, Ey(Mn, pa), Mt = 4);
  }
  function Br() {
    if (Mt === 1) {
      Mt = 0;
      var t = pa, e = Mn, a = Ra, l = (e.flags & 13878) !== 0;
      if ((e.subtreeFlags & 13878) !== 0 || l) {
        l = G.T, G.T = null;
        var n = ct.p;
        ct.p = 2;
        var u = ot;
        ot |= 4;
        try {
          bi = jc = !1, wy(e, t, a), a = jr;
          var i = tg(t.containerInfo), o = a.focusedElem, c = a.selectionRange;
          if (i !== o && o && o.ownerDocument && Pv(
            o.ownerDocument.documentElement,
            o
          )) {
            if (c !== null && ud(o)) {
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
                  var m = np(
                    o,
                    T
                  ), r = np(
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
          Uu = !!Lr, jr = Lr = null;
        } finally {
          ot = u, ct.p = n, G.T = l;
        }
      }
      t.current = e, Mt = 2;
    }
  }
  function Rr() {
    if (Mt === 2) {
      Mt = 0;
      var t = pa, e = Mn, a = (e.flags & 8772) !== 0;
      if ((e.subtreeFlags & 8772) !== 0 || a) {
        a = G.T, G.T = null;
        var l = ct.p;
        ct.p = 2;
        var n = ot;
        ot |= 4;
        try {
          vy(t, e.alternate, e);
        } finally {
          ot = n, ct.p = l, G.T = a;
        }
      }
      Mt = 3;
    }
  }
  function Ur() {
    if (Mt === 4 || Mt === 3) {
      Mt = 0;
      var t = Nu;
      Nu = null, Kb();
      var e = pa, a = Mn, l = Ra, n = Dy, u = (l & 335544064) === l ? 10262 : 10256;
      if ((a.subtreeFlags & u) !== 0 || (a.flags & u) !== 0 ? Mt = 5 : (Mt = 0, Mn = pa = null, jy(e, e.pendingLanes)), u = e.pendingLanes, u === 0 && (Gl = null), Pr(l), a = a.stateNode, Qe && typeof Qe.onCommitFiberRoot == "function")
        try {
          Qe.onCommitFiberRoot(
            Wi,
            a,
            void 0,
            (a.current.flags & 128) === 128
          );
        } catch {
        }
      if (n !== null) {
        a = G.T, u = ct.p, ct.p = 2, G.T = null;
        try {
          for (var i = e.onRecoverableError, o = 0; o < n.length; o++) {
            var c = n[o];
            i(c.value, {
              componentStack: c.stack
            });
          }
        } finally {
          G.T = a, ct.p = u;
        }
      }
      if (n = wu, i = Tu, Tu = null, n !== null && (wu = null, i === null && (i = []), t !== null))
        for (c = 0; c < n.length; c++)
          a = (0, n[c])(
            i
          ), a !== void 0 && t.finished.finally(a);
      (Ra & 3) !== 0 && ds(), xa(e), u = e.pendingLanes, (l & 261930) !== 0 && (u & 42) !== 0 ? e === hc ? Mi++ : (Mi = 0, hc = e) : (Mi = 0, hc = null), no(0, !1);
    }
  }
  function jy(t, e) {
    (t.pooledCacheLanes &= e) === 0 && (e = t.pooledCache, e != null && (t.pooledCache = null, eo(e)));
  }
  function ds() {
    return Nu !== null && (Nu.skipTransition(), Nu = null), Br(), Rr(), Ur(), Hr();
  }
  function Hr() {
    if (Mt !== 5) return !1;
    var t = pa, e = Dr;
    Dr = 0;
    var a = Pr(Ra), l = G.T, n = ct.p;
    try {
      ct.p = 32 > a ? 32 : a, G.T = null, a = Mr, Mr = null;
      var u = pa, i = Ra;
      if (Mt = 0, Mn = pa = null, Ra = 0, (ot & 6) !== 0) throw Error(N(331));
      var o = ot;
      if (ot |= 4, Cy(u.current), zy(
        u,
        u.current,
        i,
        a
      ), ot = o, no(0, !1), Qe && typeof Qe.onPostCommitFiberRoot == "function")
        try {
          Qe.onPostCommitFiberRoot(Wi, u);
        } catch {
        }
      return !0;
    } finally {
      ct.p = n, G.T = l, jy(t, e);
    }
  }
  function Qp(t, e, a) {
    e = aa(a, e), e = pr(t.stateNode, e, 2), t = Ll(t, e, 2), t !== null && (Ii(t, 2), xa(t));
  }
  function ht(t, e, a) {
    if (t.tag === 3)
      Qp(t, t, a);
    else
      for (; e !== null; ) {
        if (e.tag === 3) {
          Qp(
            e,
            t,
            a
          );
          break;
        } else if (e.tag === 1) {
          var l = e.stateNode;
          if (typeof e.type.getDerivedStateFromError == "function" || typeof l.componentDidCatch == "function" && (Gl === null || !Gl.has(l))) {
            t = aa(a, t), a = ey(2), l = Ll(e, a, 2), l !== null && (ay(
              a,
              l,
              e,
              t
            ), Ii(l, 2), xa(l));
            break;
          }
        }
        e = e.return;
      }
  }
  function Df(t, e, a) {
    var l = t.pingCache;
    if (l === null) {
      l = t.pingCache = new ON();
      var n = /* @__PURE__ */ new Set();
      l.set(e, n);
    } else
      n = l.get(e), n === void 0 && (n = /* @__PURE__ */ new Set(), l.set(e, n));
    n.has(a) || (Hd = !0, n.add(a), t = RN.bind(null, t, e, a), e.then(t, t));
  }
  function RN(t, e, a) {
    var l = t.pingCache;
    l !== null && l.delete(e), t.pingedLanes |= t.suspendedLanes & a, t.warmLanes &= ~a, vt === t && (et & a) === a && ((Ut === 4 || Ut === 3 && (et & 62914560) === et && 300 > Ge() - ss) && (ot & 2) === 0 ? Au(t, 0) : Yc |= a, Cu === et && (Cu = 0)), xa(t);
  }
  function Yy(t, e) {
    e === 0 && (e = Dv()), t = Hn(t, e), t !== null && (Ii(t, e), xa(t));
  }
  function UN(t) {
    var e = t.memoizedState, a = 0;
    e !== null && (a = e.retryLane), Yy(t, a);
  }
  function HN(t, e) {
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
    l !== null && l.delete(e), Yy(t, a);
  }
  function xN(t, e) {
    return Fr(t, e);
  }
  var Du = null, eu = null, xr = !1, Vc = !1, Mf = !1, Ul = 0;
  function xa(t) {
    t !== eu && t.next === null && (eu === null ? Du = eu = t : eu = eu.next = t), Vc = !0, xr || (xr = !0, LN());
  }
  function no(t, e) {
    if (!Mf && Vc) {
      Mf = !0;
      do
        for (var a = !1, l = Du; l !== null; ) {
          if (!e)
            if (t !== 0) {
              var n = l.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = l.suspendedLanes, o = l.pingedLanes;
                u = (1 << 31 - Xe(42 | t) + 1) - 1, u &= n & ~(i & ~o), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (a = !0, Xp(l, u));
            } else
              u = et, u = Jc(
                l,
                l === vt ? u : 0,
                l.cancelPendingCommit !== null || l.timeoutHandle !== -1
              ), (u & 3) === 0 || Fi(l, u) || (a = !0, Xp(l, u));
          l = l.next;
        }
      while (a);
      Mf = !1;
    }
  }
  function qN() {
    Gy();
  }
  function Gy() {
    Vc = xr = !1;
    var t = 0;
    Ul !== 0 && KN() && (t = Ul);
    for (var e = Ge(), a = null, l = Du; l !== null; ) {
      var n = l.next, u = Qy(l, e);
      u === 0 ? (l.next = null, a === null ? Du = n : a.next = n, n === null && (eu = a)) : (a = l, (t !== 0 || (u & 3) !== 0) && (Vc = !0)), l = n;
    }
    Mt !== 0 && Mt !== 5 || no(t, !1), Ul !== 0 && (Ul = 0);
  }
  function Qy(t, e) {
    for (var a = t.suspendedLanes, l = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - Xe(u), o = 1 << i, c = n[i];
      c === -1 ? ((o & a) === 0 || (o & l) !== 0) && (n[i] = aS(o, e)) : c <= e && (t.expiredLanes |= o), u &= ~o;
    }
    if (e = vt, a = et, a = Jc(
      t,
      t === e ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l = t.callbackNode, a === 0 || t === e && (dt === 2 || dt === 9) || t.cancelPendingCommit !== null)
      return l !== null && l !== null && ff(l), t.callbackNode = null, t.callbackPriority = 0;
    if ((a & 3) === 0 || Fi(t, a)) {
      if (e = a & -a, e === t.callbackPriority) return e;
      switch (l !== null && ff(l), Pr(a)) {
        case 2:
        case 8:
          a = Cv;
          break;
        case 32:
          a = Tc;
          break;
        case 268435456:
          a = _v;
          break;
        default:
          a = Tc;
      }
      return l = Xy.bind(null, t), a = Fr(a, l), t.callbackPriority = e, t.callbackNode = a, e;
    }
    return l !== null && l !== null && ff(l), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function Xy(t, e) {
    if (Mt !== 0 && Mt !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var a = t.callbackNode;
    if (ds() && t.callbackNode !== a)
      return null;
    var l = et;
    return l = Jc(
      t,
      t === vt ? l : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l === 0 ? null : (By(t, l, e), Qy(t, Ge()), t.callbackNode != null && t.callbackNode === a ? Xy.bind(null, t) : null);
  }
  function Xp(t, e) {
    if (ds()) return null;
    By(t, e, !0);
  }
  function LN() {
    WN(function() {
      (ot & 6) !== 0 ? Fr(
        kv,
        qN
      ) : Gy();
    });
  }
  function qd() {
    if (Ul === 0) {
      var t = Cn;
      t === 0 && (t = Uo, Uo <<= 1, (Uo & 261888) === 0 && (Uo = 256)), Ul = t;
    }
    return Ul;
  }
  function Vp(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : ac(t);
  }
  function jN(t, e, a, l, n) {
    if (e === "submit" && a && a.stateNode === n) {
      var u = Vp(
        (n[Be] || null).action
      ), i = l.submitter;
      i && (e = (e = i[Be] || null) ? Vp(e.formAction) : i.getAttribute("formAction"), e !== null && (u = e, i = null));
      var o = new Fc(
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
                if (Ul !== 0) {
                  var c = new FormData(n, i);
                  mr(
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
                typeof u == "function" && (o.preventDefault(), c = new FormData(n, i), mr(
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
  for (Wo = 0; Wo < ar.length; Wo++)
    Fo = ar[Wo], Zp = Fo.toLowerCase(), $p = Fo[0].toUpperCase() + Fo.slice(1), va(
      Zp,
      "on" + $p
    );
  var Fo, Zp, $p, Wo;
  va(ag, "onAnimationEnd");
  va(lg, "onAnimationIteration");
  va(ng, "onAnimationStart");
  va("dblclick", "onDoubleClick");
  va("focusin", "onFocus");
  va("focusout", "onBlur");
  va(FS, "onTransitionRun");
  va(IS, "onTransitionStart");
  va(PS, "onTransitionCancel");
  va(ug, "onTransitionEnd");
  zu("onMouseEnter", ["mouseout", "mouseover"]);
  zu("onMouseLeave", ["mouseout", "mouseover"]);
  zu("onPointerEnter", ["pointerout", "pointerover"]);
  zu("onPointerLeave", ["pointerout", "pointerover"]);
  Rn(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  Rn(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  Rn("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  Rn(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  Rn(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  Rn(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var Gi = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), YN = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(Gi)
  );
  function Vy(t, e) {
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
              zc(f);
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
              zc(f);
            }
            n.currentTarget = null, u = c;
          }
      }
    }
  }
  function P(t, e) {
    var a = e[Yh];
    a === void 0 && (a = e[Yh] = /* @__PURE__ */ new Set());
    var l = t + "__bubble";
    a.has(l) || (Zy(e, t, 2, !1), a.add(l));
  }
  function Bf(t, e, a) {
    var l = 0;
    e && (l |= 4), Zy(
      a,
      t,
      l,
      e
    );
  }
  var Io = "_reactListening" + Math.random().toString(36).slice(2);
  function Ld(t) {
    if (!t[Io]) {
      t[Io] = !0, xv.forEach(function(a) {
        a !== "selectionchange" && (YN.has(a) || Bf(a, !1, t), Bf(a, !0, t));
      });
      var e = t.nodeType === 9 ? t : t.ownerDocument;
      e === null || e[Io] || (e[Io] = !0, Bf("selectionchange", !1, e));
    }
  }
  function Zy(t, e, a, l) {
    switch (v0(e)) {
      case 2:
        var n = Bw;
        break;
      case 8:
        n = Rw;
        break;
      default:
        n = Zd;
    }
    a = n.bind(
      null,
      e,
      a,
      t
    ), n = void 0, !If || e !== "touchstart" && e !== "touchmove" && e !== "wheel" || (n = !0), l ? n !== void 0 ? t.addEventListener(e, a, {
      capture: !0,
      passive: n
    }) : t.addEventListener(e, a, !0) : n !== void 0 ? t.addEventListener(e, a, {
      passive: n
    }) : t.addEventListener(e, a, !1);
  }
  function Rf(t, e, a, l, n) {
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
            if (i = yn(o), i === null) return;
            if (c = i.tag, c === 5 || c === 6 || c === 26 || c === 27) {
              l = u = i;
              continue t;
            }
            o = o.parentNode;
          }
        }
        l = l.return;
      }
    Vv(function() {
      var s = u, f = ed(a), p = [];
      t: {
        var d = ig.get(t);
        if (d !== void 0) {
          var h = Fc, b = t;
          switch (t) {
            case "keypress":
              if (nc(a) === 0) break t;
            case "keydown":
            case "keyup":
              h = kS;
              break;
            case "focusin":
              b = "focus", h = vf;
              break;
            case "focusout":
              b = "blur", h = vf;
              break;
            case "beforeblur":
            case "afterblur":
              h = vf;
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
              h = Jh;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              h = pS;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              h = MS;
              break;
            case ag:
            case lg:
            case ng:
              h = yS;
              break;
            case ug:
              h = RS;
              break;
            case "scroll":
            case "scrollend":
              h = mS;
              break;
            case "wheel":
              h = HS;
              break;
            case "copy":
            case "cut":
            case "paste":
              h = SS;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              h = Fh;
              break;
            case "submit":
              h = AS;
              break;
            case "toggle":
            case "beforetoggle":
              h = qS;
          }
          var T = (e & 4) !== 0, R = !T && (t === "scroll" || t === "scrollend"), m = T ? d !== null ? d + "Capture" : null : d;
          T = [];
          for (var r = s, v; r !== null; ) {
            var y = r;
            if (v = y.stateNode, y = y.tag, y !== 5 && y !== 26 && y !== 27 || v === null || m === null || (y = Ri(r, m), y != null && T.push(
              Qi(r, y, v)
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
          if (h = t === "mouseover" || t === "pointerover", d = t === "mouseout" || t === "pointerout", h && a !== Ff && (b = a.relatedTarget || a.fromElement) && (yn(b) || b[xu]))
            break t;
          (d || h) && (b = f.window === f ? f : (h = f.ownerDocument) ? h.defaultView || h.parentWindow : window, d ? (h = a.relatedTarget || a.toElement, d = s, h = h ? yn(h) : null, h !== null && (R = Ji(h), T = h.tag, h !== R || T !== 5 && T !== 27 && T !== 6) && (h = null)) : (d = null, h = s), d !== h && (T = Jh, y = "onMouseLeave", m = "onMouseEnter", r = "mouse", (t === "pointerout" || t === "pointerover") && (T = Fh, y = "onPointerLeave", m = "onPointerEnter", r = "pointer"), R = d == null ? b : gi(d), v = h == null ? b : gi(h), b = new T(
            y,
            r + "leave",
            d,
            a,
            f
          ), b.target = R, b.relatedTarget = v, y = null, yn(f) === s && (T = new T(
            m,
            r + "enter",
            h,
            a,
            f
          ), T.target = v, T.relatedTarget = R, y = T), R = y, T = d && h ? Lf(
            d,
            h,
            GN
          ) : null, d !== null && Kp(
            p,
            b,
            d,
            T,
            !1
          ), h !== null && R !== null && Kp(
            p,
            R,
            h,
            T,
            !0
          )));
        }
        t: {
          if (d = s ? gi(s) : window, h = d.nodeName && d.nodeName.toLowerCase(), h === "select" || h === "input" && d.type === "file")
            var C = ep;
          else if (tp(d))
            if (Fv)
              C = KS;
            else {
              C = ZS;
              var x = VS;
            }
          else
            h = d.nodeName, !h || h.toLowerCase() !== "input" || d.type !== "checkbox" && d.type !== "radio" ? s && td(s.elementType) && (C = ep) : C = $S;
          if (C && (C = C(t, s))) {
            Wv(
              p,
              C,
              a,
              f
            );
            break t;
          }
          x && x(t, d, s);
        }
        switch (x = s ? gi(s) : window, t) {
          case "focusin":
            (tp(x) || x.contentEditable === "true") && (ou = x, tr = s, wi = null);
            break;
          case "focusout":
            wi = tr = ou = null;
            break;
          case "mousedown":
            er = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            er = !1, up(p, a, f);
            break;
          case "selectionchange":
            if (WS) break;
          case "keydown":
          case "keyup":
            up(p, a, f);
        }
        var O;
        if (nd)
          t: {
            switch (t) {
              case "compositionstart":
                var M = "onCompositionStart";
                break t;
              case "compositionend":
                M = "onCompositionEnd";
                break t;
              case "compositionupdate":
                M = "onCompositionUpdate";
                break t;
            }
            M = void 0;
          }
        else
          iu ? Kv(t, a) && (M = "onCompositionEnd") : t === "keydown" && a.keyCode === 229 && (M = "onCompositionStart");
        M && ($v && a.locale !== "ko" && (iu || M !== "onCompositionStart" ? M === "onCompositionEnd" && iu && (O = Zv()) : (Dl = f, ad = "value" in Dl ? Dl.value : Dl.textContent, iu = !0)), x = Zc(s, M), 0 < x.length && (M = new Wh(
          M,
          t,
          null,
          a,
          f
        ), p.push({ event: M, listeners: x }), O ? M.data = O : (O = Jv(a), O !== null && (M.data = O)))), (O = jS ? YS(t, a) : GS(t, a)) && (M = Zc(s, "onBeforeInput"), 0 < M.length && (x = new Wh(
          "onBeforeInput",
          "beforeinput",
          null,
          a,
          f
        ), p.push({
          event: x,
          listeners: M
        }), x.data = O)), jN(
          p,
          t,
          s,
          a,
          f
        );
      }
      Vy(p, e);
    });
  }
  function Qi(t, e, a) {
    return {
      instance: t,
      listener: e,
      currentTarget: a
    };
  }
  function Zc(t, e) {
    for (var a = e + "Capture", l = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = Ri(t, a), n != null && l.unshift(
        Qi(t, n, u)
      ), n = Ri(t, e), n != null && l.push(
        Qi(t, n, u)
      )), t.tag === 3) return l;
      t = t.return;
    }
    return [];
  }
  function GN(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function Kp(t, e, a, l, n) {
    for (var u = e._reactName, i = []; a !== null && a !== l; ) {
      var o = a, c = o.alternate, s = o.stateNode;
      if (o = o.tag, c !== null && c === l) break;
      o !== 5 && o !== 26 && o !== 27 || s === null || (c = s, n ? (s = Ri(a, u), s != null && i.unshift(
        Qi(a, s, c)
      )) : n || (s = Ri(a, u), s != null && i.push(
        Qi(a, s, c)
      ))), a = a.return;
    }
    i.length !== 0 && t.push({ event: e, listeners: i });
  }
  var QN = /\r\n?/g, XN = /\u0000|\uFFFD/g;
  function Jp(t) {
    return (typeof t == "string" ? t : "" + t).replace(QN, `
`).replace(XN, "");
  }
  function $y(t, e) {
    return e = Jp(e), Jp(t) === e;
  }
  function mt(t, e, a, l, n, u) {
    switch (a) {
      case "children":
        if (typeof l == "string")
          e === "body" || e === "textarea" && l === "" || Ou(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          e !== "body" && Ou(t, "" + l);
        else return;
        break;
      case "className":
        qo(t, "class", l);
        break;
      case "tabIndex":
        qo(t, "tabindex", l);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        qo(t, a, l);
        break;
      case "style":
        Xv(t, l, u);
        return;
      case "data":
        if (e !== "object") {
          qo(t, "data", l);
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
        l = ac(l), t.setAttribute(a, l);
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
          typeof u == "function" && (a === "formAction" ? (e !== "input" && mt(t, e, "name", n.name, n, null), mt(
            t,
            e,
            "formEncType",
            n.formEncType,
            n,
            null
          ), mt(
            t,
            e,
            "formMethod",
            n.formMethod,
            n,
            null
          ), mt(
            t,
            e,
            "formTarget",
            n.formTarget,
            n,
            null
          )) : (mt(t, e, "encType", n.encType, n, null), mt(t, e, "method", n.method, n, null), mt(t, e, "target", n.target, n, null)));
        if (l == null || typeof l == "symbol" || typeof l == "boolean") {
          t.removeAttribute(a);
          break;
        }
        l = ac(l), t.setAttribute(a, l);
        break;
      case "onClick":
        l != null && (t.onclick = Aa);
        return;
      case "onScroll":
        l != null && P("scroll", t);
        return;
      case "onScrollEnd":
        l != null && P("scrollend", t);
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
        a = ac(l), t.setAttributeNS(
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
        P("beforetoggle", t), P("toggle", t), ec(t, "popover", l);
        break;
      case "xlinkActuate":
        $a(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          l
        );
        break;
      case "xlinkArcrole":
        $a(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          l
        );
        break;
      case "xlinkRole":
        $a(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          l
        );
        break;
      case "xlinkShow":
        $a(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          l
        );
        break;
      case "xlinkTitle":
        $a(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          l
        );
        break;
      case "xlinkType":
        $a(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          l
        );
        break;
      case "xmlBase":
        $a(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          l
        );
        break;
      case "xmlLang":
        $a(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          l
        );
        break;
      case "xmlSpace":
        $a(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          l
        );
        break;
      case "is":
        ec(t, "is", l);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < a.length) || a[0] !== "o" && a[0] !== "O" || a[1] !== "n" && a[1] !== "N")
          a = rS.get(a) || a, ec(t, a, l);
        else return;
    }
    it = !0;
  }
  function qr(t, e, a, l, n, u) {
    switch (a) {
      case "style":
        Xv(t, l, u);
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
        if (typeof l == "string") Ou(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          Ou(t, "" + l);
        else return;
        break;
      case "onScroll":
        l != null && P("scroll", t);
        return;
      case "onScrollEnd":
        l != null && P("scrollend", t);
        return;
      case "onClick":
        l != null && (t.onclick = Aa);
        return;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "ref":
        return;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!qv.hasOwnProperty(a))
          t: {
            if (a[0] === "o" && a[1] === "n" && (n = a.endsWith("Capture"), u = a.slice(2, n ? a.length - 7 : void 0), e = t[Be] || null, e = e != null ? e[a] : null, typeof e == "function" && t.removeEventListener(u, e, n), typeof l == "function")) {
              typeof e != "function" && e !== null && (a in t ? t[a] = null : t.hasAttribute(a) && t.removeAttribute(a)), t.addEventListener(u, l, n);
              break t;
            }
            it = !0, a in t ? t[a] = l : l === !0 ? t.setAttribute(a, "") : ec(t, a, l);
          }
        return;
    }
    it = !0;
  }
  function ne(t, e, a) {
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
        P("error", t), P("load", t);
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
                  mt(t, e, u, i, a, null);
              }
          }
        n && mt(t, e, "srcSet", a.srcSet, a, null), l && mt(t, e, "src", a.src, a, null);
        return;
      case "input":
        P("invalid", t);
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
                  mt(t, e, l, f, a, null);
              }
          }
        Yv(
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
        P("invalid", t), l = i = u = null;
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
                mt(t, e, n, o, a, null);
            }
        e = u, a = i, t.multiple = !!l, e != null ? pu(t, !!l, e, !1) : a != null && pu(t, !!l, a, !0);
        return;
      case "textarea":
        P("invalid", t), u = n = l = null;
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
                mt(t, e, i, o, a, null);
            }
        Qv(t, l, n, u);
        return;
      case "option":
        for (c in a)
          a.hasOwnProperty(c) && (l = a[c], l != null) && (c === "selected" ? t.selected = l && typeof l != "function" && typeof l != "symbol" : mt(t, e, c, l, a, null));
        return;
      case "dialog":
        P("beforetoggle", t), P("toggle", t), P("cancel", t), P("close", t);
        break;
      case "iframe":
      case "object":
        P("load", t);
        break;
      case "video":
      case "audio":
        for (l = 0; l < Gi.length; l++)
          P(Gi[l], t);
        break;
      case "image":
        P("error", t), P("load", t);
        break;
      case "details":
        P("toggle", t);
        break;
      case "embed":
      case "source":
      case "link":
        P("error", t), P("load", t);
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
                mt(t, e, s, l, a, null);
            }
        return;
      default:
        if (td(e)) {
          for (f in a)
            a.hasOwnProperty(f) && (l = a[f], l !== void 0 && qr(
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
      a.hasOwnProperty(o) && (l = a[o], l != null && mt(t, e, o, l, a, null));
  }
  var VN = {};
  function ZN(t, e, a, l) {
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
                l.hasOwnProperty(h) || mt(t, e, h, null, l, p);
            }
        }
        for (var d in l) {
          var h = l[d];
          if (p = a[d], l.hasOwnProperty(d) && (h != null || p != null))
            switch (d) {
              case "type":
                h !== p && (it = !0), u = h;
                break;
              case "name":
                h !== p && (it = !0), n = h;
                break;
              case "checked":
                h !== p && (it = !0), s = h;
                break;
              case "defaultChecked":
                h !== p && (it = !0), f = h;
                break;
              case "value":
                h !== p && (it = !0), i = h;
                break;
              case "defaultValue":
                h !== p && (it = !0), o = h;
                break;
              case "children":
              case "dangerouslySetInnerHTML":
                if (h != null)
                  throw Error(N(137, e));
                break;
              default:
                h !== p && mt(
                  t,
                  e,
                  d,
                  h,
                  l,
                  p
                );
            }
        }
        Wf(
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
                l.hasOwnProperty(u) || mt(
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
                u !== c && (it = !0), d = u;
                break;
              case "defaultValue":
                u !== c && (it = !0), o = u;
                break;
              case "multiple":
                u !== c && (it = !0), i = u;
              default:
                u !== c && mt(
                  t,
                  e,
                  n,
                  u,
                  l,
                  c
                );
            }
        e = o, a = i, l = h, d != null ? pu(t, !!a, d, !1) : !!l != !!a && (e != null ? pu(t, !!a, e, !0) : pu(t, !!a, a ? [] : "", !1));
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
                mt(t, e, o, null, l, n);
            }
        for (i in l)
          if (n = l[i], u = a[i], l.hasOwnProperty(i) && (n != null || u != null))
            switch (i) {
              case "value":
                n !== u && (it = !0), d = n;
                break;
              case "defaultValue":
                n !== u && (it = !0), h = n;
                break;
              case "children":
                break;
              case "dangerouslySetInnerHTML":
                if (n != null) throw Error(N(91));
                break;
              default:
                n !== u && mt(t, e, i, n, l, u);
            }
        Gv(t, d, h);
        return;
      case "option":
        for (var b in a)
          d = a[b], a.hasOwnProperty(b) && d != null && !l.hasOwnProperty(b) && (b === "selected" ? t.selected = !1 : mt(
            t,
            e,
            b,
            null,
            l,
            d
          ));
        for (c in l)
          d = l[c], h = a[c], l.hasOwnProperty(c) && d !== h && (d != null || h != null) && (c === "selected" ? (d !== h && (it = !0), t.selected = d && typeof d != "function" && typeof d != "symbol") : mt(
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
          d = a[T], a.hasOwnProperty(T) && d != null && !l.hasOwnProperty(T) && mt(t, e, T, null, l, d);
        for (s in l)
          if (d = l[s], h = a[s], l.hasOwnProperty(s) && d !== h && (d != null || h != null))
            switch (s) {
              case "children":
              case "dangerouslySetInnerHTML":
                if (d != null)
                  throw Error(N(137, e));
                break;
              default:
                mt(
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
        if (td(e)) {
          for (var R in a)
            d = a[R], a.hasOwnProperty(R) && d !== void 0 && !l.hasOwnProperty(R) && qr(
              t,
              e,
              R,
              void 0,
              l,
              d
            );
          for (f in l)
            d = l[f], h = a[f], !l.hasOwnProperty(f) || d === h || d === void 0 && h === void 0 || qr(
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
      d = a[m], a.hasOwnProperty(m) && d != null && !l.hasOwnProperty(m) && mt(t, e, m, null, l, d);
    for (p in l)
      d = l[p], h = a[p], !l.hasOwnProperty(p) || d === h || d == null && h == null || mt(t, e, p, d, l, h);
  }
  function Wp(t) {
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
  function $N() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, e = 0, a = performance.getEntriesByType("resource"), l = 0; l < a.length; l++) {
        var n = a[l], u = n.transferSize, i = n.initiatorType, o = n.duration;
        if (u && o && Wp(i)) {
          for (i = 0, o = n.responseEnd, l += 1; l < a.length; l++) {
            var c = a[l], s = c.startTime;
            if (s > o) break;
            var f = c.transferSize, p = c.initiatorType;
            f && Wp(p) && (c = c.responseEnd, i += f * (c < o ? 1 : (o - s) / (c - s)));
          }
          if (--l, e += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return e / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var Lr = null, jr = null;
  function Xi(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function Fp(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function Ky(t, e) {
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
  function Jy(t, e, a, l) {
    return a = Xi(
      a
    ).createElement(t), a[te] = l, a[Be] = e, ne(a, t, e), Jt(a), a;
  }
  function Yr(t, e) {
    return t === "textarea" || t === "noscript" || typeof e.children == "string" || typeof e.children == "number" || typeof e.children == "bigint" || typeof e.dangerouslySetInnerHTML == "object" && e.dangerouslySetInnerHTML !== null && e.dangerouslySetInnerHTML.__html != null;
  }
  var Uf = null;
  function KN() {
    var t = window.event;
    return t && t.type === "popstate" ? t === Uf ? !1 : (Uf = t, !0) : (Uf = null, !1);
  }
  var jd = typeof setTimeout == "function" ? setTimeout : void 0, JN = typeof clearTimeout == "function" ? clearTimeout : void 0, Ip = typeof Promise == "function" ? Promise : void 0, Pp = typeof requestAnimationFrame == "function" ? requestAnimationFrame : jd, WN = typeof queueMicrotask == "function" ? queueMicrotask : typeof Ip < "u" ? function(t) {
    return Ip.resolve(null).then(t).catch(FN);
  } : jd;
  function FN(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function Il(t) {
    return t === "head";
  }
  function tv(t, e) {
    var a = e, l = 0;
    do {
      var n = a.nextSibling;
      if (t.removeChild(a), n && n.nodeType === 8)
        if (a = n.data, a === "/$" || a === "/&") {
          if (l === 0) {
            t.removeChild(n), Hu(e);
            return;
          }
          l--;
        } else if (a === "$" || a === "$?" || a === "$~" || a === "$!" || a === "&")
          l++;
        else if (a === "html")
          xf(
            t.ownerDocument.documentElement
          );
        else if (a === "head") {
          a = t.ownerDocument.head, xf(a);
          for (var u = a.firstChild; u; ) {
            var i = u.nextSibling, o = u.nodeName;
            u[Pi] || o === "SCRIPT" || o === "STYLE" || o === "LINK" && u.rel.toLowerCase() === "stylesheet" || a.removeChild(u), u = i;
          }
        } else
          a === "body" && xf(t.ownerDocument.body);
      a = n;
    } while (a);
    Hu(e);
  }
  function ev(t, e) {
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
  function Wy(t, e, a) {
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
  function Fy(t, e) {
    t = t.style, e = e.style;
    var a = e != null ? e.hasOwnProperty("viewTransitionName") ? e.viewTransitionName : e.hasOwnProperty("view-transition-name") ? e["view-transition-name"] : null : null;
    t.viewTransitionName = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), a = e != null ? e.hasOwnProperty("viewTransitionClass") ? e.viewTransitionClass : e.hasOwnProperty("view-transition-class") ? e["view-transition-class"] : null : null, t.viewTransitionClass = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), t.display === "inline-block" && (e == null ? t.display = t.margin = "" : (a = e.display, t.display = a == null || typeof a == "boolean" ? "" : a, a = e.margin, a != null ? t.margin = a : (a = e.hasOwnProperty("marginTop") ? e.marginTop : e["margin-top"], t.marginTop = a == null || typeof a == "boolean" ? "" : a, e = e.hasOwnProperty("marginBottom") ? e.marginBottom : e["margin-bottom"], t.marginBottom = e == null || typeof e == "boolean" ? "" : e)));
  }
  function Iy(t, e, a) {
    return a = a.ownerDocument.defaultView, {
      rect: t,
      abs: e.position === "absolute" || e.position === "fixed",
      clip: e.clipPath !== "none" || e.overflow !== "visible" || e.filter !== "none" || e.mask !== "none" || e.mask !== "none" || e.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= a.innerHeight && t.left <= a.innerWidth
    };
  }
  function Gr(t) {
    var e = t.getBoundingClientRect(), a = getComputedStyle(t);
    return Iy(e, a, t);
  }
  function IN(t) {
    var e = t.getBoundingClientRect();
    e = new DOMRect(
      e.x + 2e4,
      e.y + 2e4,
      e.width,
      e.height
    );
    var a = getComputedStyle(t);
    return Iy(e, a, t);
  }
  function PN(t) {
    return t.documentElement.clientHeight;
  }
  function tw(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function ew(t, e, a, l, n, u, i, o, c) {
    var s = e.nodeType === 9 ? e : e.ownerDocument;
    try {
      var f = s.startViewTransition({
        update: function() {
          var d = s.defaultView, h = d.navigation && d.navigation.transition, b = s.fonts.status;
          l();
          var T = [];
          if (b === "loaded" && (PN(s), s.fonts.status === "loading" && T.push(s.fonts.ready)), b = T.length, t !== null)
            for (var R = t.suspenseyImages, m = 0, r = 0; r < R.length; r++) {
              var v = R[r];
              if (!v.complete) {
                var y = v.getBoundingClientRect();
                if (0 < y.bottom && 0 < y.right && y.top < d.innerHeight && y.left < d.innerWidth) {
                  if (m += f0(v), m > gc) {
                    T.length = b;
                    break;
                  }
                  v = new Promise(
                    tw.bind(v)
                  ), T.push(v);
                }
              }
            }
          if (0 < T.length)
            return d = Promise.race([
              Promise.all(T),
              new Promise(function(C) {
                return setTimeout(C, 500);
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
                var y = b[v], C = y.width;
                if (R === void 0) R = C;
                else if (R !== C) {
                  r = !1;
                  break;
                }
                if (C = y.height, m === void 0) m = C;
                else if (m !== C) {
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
  function bn(t, e) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + e + ")";
  }
  bn.prototype.animate = function(t, e) {
    return e = typeof e == "number" ? { duration: e } : gt({}, e), e.pseudoElement = this._selector, this._scope.animate(t, e);
  };
  bn.prototype.getAnimations = function() {
    for (var t = this._scope, e = this._selector, a = t.getAnimations({ subtree: !0 }), l = [], n = 0; n < a.length; n++) {
      var u = a[n].effect;
      u !== null && u.target === t && u.pseudoElement === e && l.push(a[n]);
    }
    return l;
  };
  bn.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function Py(t) {
    return {
      name: t,
      group: new bn("group", t),
      imagePair: new bn("image-pair", t),
      old: new bn("old", t),
      new: new bn("new", t)
    };
  }
  function $e(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  $e.prototype.addEventListener = function(t, e, a) {
    var l = null, n = null;
    if (!(a != null && typeof a != "boolean" && (l = a.signal || null, l !== null && l.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (t0(u, t, e, a) === -1) {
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
        ), l.addEventListener("abort", n, { once: !0 }), n = l.removeEventListener.bind(l, "abort", n)), l = Mu(a), u.push({
          type: t,
          listener: e,
          optionsOrUseCapture: a,
          attachedListener: o,
          cleanup: n
        }), Me(
          this._fragmentFiber.child,
          !1,
          aw,
          t,
          o,
          l
        );
      }
      this._eventListeners = u;
    }
  };
  function aw(t, e, a, l) {
    return Qt(t).addEventListener(
      e,
      a,
      l
    ), !1;
  }
  $e.prototype.removeEventListener = function(t, e, a) {
    var l = this._eventListeners;
    if (l !== null && (e = t0(
      l,
      t,
      e,
      a
    ), e !== -1)) {
      var n = l[e];
      a = n.attachedListener;
      var u = n.cleanup;
      n = Mu(n.optionsOrUseCapture), Me(
        this._fragmentFiber.child,
        !1,
        lw,
        t,
        a,
        n
      ), l.splice(e, 1), u !== null && u();
    }
  };
  function lw(t, e, a, l) {
    return Qt(t).removeEventListener(
      e,
      a,
      l
    ), !1;
  }
  function Mu(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function av(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function t0(t, e, a, l) {
    if (t.length === 0) return -1;
    l = av(l);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === e && u.listener === a && av(u.optionsOrUseCapture) === l)
        return n;
    }
    return -1;
  }
  $e.prototype.dispatchEvent = function(t) {
    var e = Bn(
      this._fragmentFiber
    );
    if (e === null) return !0;
    e = Qt(e);
    var a = this._eventListeners;
    if (a !== null && 0 < a.length || !t.bubbles) {
      var l = e.nodeType === 9 ? e.createComment("") : document.createTextNode("");
      if (a)
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.addEventListener(
            u.type,
            u.attachedListener,
            Mu(u.optionsOrUseCapture)
          );
        }
      if (e.appendChild(l), t = l.dispatchEvent(t), a)
        for (n = 0; n < a.length; n++)
          u = a[n], l.removeEventListener(
            u.type,
            u.attachedListener,
            Mu(u.optionsOrUseCapture)
          );
      return e.removeChild(l), t;
    }
    return e.dispatchEvent(t);
  };
  $e.prototype.focus = function(t) {
    Me(
      this._fragmentFiber.child,
      !0,
      e0,
      t,
      void 0,
      void 0
    );
  };
  function e0(t, e) {
    return t.tag === 6 ? !1 : (t = Qt(t), pw(t, e));
  }
  $e.prototype.focusLast = function(t) {
    var e = [];
    Me(
      this._fragmentFiber.child,
      !0,
      Yd,
      e,
      void 0,
      void 0
    );
    for (var a = e.length - 1; 0 <= a && !e0(e[a], t); a--) ;
  };
  function Yd(t, e) {
    return e.push(t), !1;
  }
  $e.prototype.blur = function() {
    var t = Bn(
      this._fragmentFiber
    );
    t !== null && (t = Qt(t), t = Xi(t).activeElement, t !== null && Me(
      this._fragmentFiber.child,
      !1,
      nw,
      t,
      void 0,
      void 0
    ));
  };
  function nw(t, e) {
    return t.tag === 6 ? !1 : (t = Qt(t), t === e || t.contains(e) ? (e.blur(), !0) : !1);
  }
  $e.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), Me(
      this._fragmentFiber.child,
      !1,
      uw,
      t,
      void 0,
      void 0
    );
  };
  function uw(t, e) {
    return t.tag === 6 || (t = Qt(t), e.observe(t)), !1;
  }
  $e.prototype.unobserveUsing = function(t) {
    var e = this._observers;
    if (e !== null && e.has(t)) {
      e.delete(t), Me(
        this._fragmentFiber.child,
        !1,
        iw,
        t,
        void 0,
        void 0
      );
      for (var a = e = 0; a < ha.length; a++) {
        var l = ha[a];
        l.fragmentInstance === this && l.observer === t ? t.unobserve(l.instance) : ha[e++] = l;
      }
      ha.length = e;
    }
  };
  function iw(t, e) {
    return t.tag === 6 || (t = Qt(t), e.unobserve(t)), !1;
  }
  var ha = [], Hf = !1;
  function ow(t, e, a) {
    ha.push({
      fragmentInstance: t,
      observer: e,
      instance: a
    }), Hf || (Hf = !0, vw(function() {
      Hf = !1;
      var l = ha;
      ha = [];
      for (var n = 0; n < l.length; n++) {
        var u = l[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  $e.prototype.getClientRects = function() {
    var t = [];
    return Me(
      this._fragmentFiber.child,
      !1,
      cw,
      t,
      void 0,
      void 0
    ), t;
  };
  function cw(t, e) {
    if (t.tag === 6) {
      t = t.stateNode;
      var a = t.ownerDocument.createRange();
      a.selectNodeContents(t), e.push.apply(e, a.getClientRects());
    } else
      t = Qt(t), e.push.apply(e, t.getClientRects());
    return !1;
  }
  $e.prototype.getRootNode = function(t) {
    var e = Bn(
      this._fragmentFiber
    );
    return e === null ? this : Qt(e).getRootNode(t);
  };
  $e.prototype.compareDocumentPosition = function(t) {
    var e = Bn(
      this._fragmentFiber
    );
    if (e === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var a = [];
    Me(
      this._fragmentFiber.child,
      !1,
      Yd,
      a,
      void 0,
      void 0
    );
    var l = Qt(e);
    if (a.length === 0) {
      if (a = l, Uh(this._fragmentFiber)) {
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
      return a === t ? n = Node.DOCUMENT_POSITION_CONTAINS : l & Node.DOCUMENT_POSITION_CONTAINED_BY && (a = Tv(e)[1], a === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = Qt(a).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    e = Qt(a[0]), n = Qt(a[a.length - 1]);
    var u = Uh(this._fragmentFiber) ? e.parentElement : l;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    l = u.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = e.compareDocumentPosition(t), o = n.compareDocumentPosition(t), c = i & Node.DOCUMENT_POSITION_CONTAINED_BY || o & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return o = l && u && i & Node.DOCUMENT_POSITION_FOLLOWING && o & Node.DOCUMENT_POSITION_PRECEDING, e = l && e === t || u && n === t || c || o ? Node.DOCUMENT_POSITION_CONTAINED_BY : !l && e === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, e & Node.DOCUMENT_POSITION_DISCONNECTED || e & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || sw(
      e,
      this._fragmentFiber,
      a[0],
      a[a.length - 1],
      t
    ) ? e : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function sw(t, e, a, l, n) {
    var u = yn(n);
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
        for (u = e, e = Bn(e); u !== null; ) {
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
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((e = !!u) && !(e = u === a) && (e = Lf(
      a,
      u,
      Hh
    ), e === null ? e = !1 : (Me(
      e,
      !0,
      Lb,
      u,
      a
    ), u = au, au = null, e = u !== null)), e) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((e = !!u) && !(e = u === l) && (e = Lf(
      l,
      u,
      Hh
    ), e === null ? e = !1 : (Me(
      e,
      !0,
      jb,
      u,
      l
    ), u = au, qf = au = null, e = u !== null)), e) : !1;
  }
  function lv(t, e) {
    var a = t.ownerDocument.createRange();
    a.selectNodeContents(t), t = a.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      e ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  $e.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(N(566));
    var e = [];
    Me(
      this._fragmentFiber.child,
      !1,
      Yd,
      e,
      void 0,
      void 0
    );
    var a = t !== !1;
    if (e.length === 0) {
      var l = Tv(
        this._fragmentFiber
      );
      if (l = a ? l[1] || l[0] || Bn(this._fragmentFiber) : l[0] || l[1], l === null) return;
      if (l.tag === 6) {
        t = Qt(l), lv(t, a);
        return;
      }
      if (l = Qt(l), l.nodeType !== 9) {
        if (l.nodeType === 11) {
          a = "host" in l ? l.host : null, a !== null && a.scrollIntoView(t);
          return;
        }
        l.scrollIntoView(t);
      }
    }
    for (l = a ? e.length - 1 : 0; l !== (a ? -1 : e.length); ) {
      var n = e[l];
      n.tag === 6 ? (n = Qt(n), lv(n, a)) : Qt(n).scrollIntoView(t), l += a ? -1 : 1;
    }
  };
  function fw(t, e) {
    return t = Qt(t), a0(t, e), !1;
  }
  function a0(t, e) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(e);
  }
  function l0(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.addEventListener(
          n.type,
          n.attachedListener,
          Mu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      for (var i = 0, o = 0; o < ha.length; o++) {
        var c = ha[o];
        (c.fragmentInstance !== e || c.observer !== u || c.instance !== t) && (ha[i++] = c);
      }
      ha.length = i, u.observe(t);
    }), a0(t, e));
  }
  function rw(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.removeEventListener(
          n.type,
          n.attachedListener,
          Mu(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      typeof u.rootMargin == "string" ? ow(
        e,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(e));
  }
  function Qr(t) {
    var e = t.firstChild;
    for (e && e.nodeType === 10 && (e = e.nextSibling); e; ) {
      var a = e;
      switch (e = e.nextSibling, a.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          Qr(a), Wc(a);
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
  function dw(t, e, a, l) {
    for (; t.nodeType === 1; ) {
      var n = a;
      if (t.nodeName.toLowerCase() !== e.toLowerCase()) {
        if (!l && (t.nodeName !== "INPUT" || t.type !== "hidden"))
          break;
      } else if (l) {
        if (!t[Pi])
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
      if (t = na(t.nextSibling), t === null) break;
    }
    return null;
  }
  function mw(t, e, a) {
    if (e === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !a || (t = na(t.nextSibling), t === null)) return null;
    return t;
  }
  function n0(t, e) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = na(t.nextSibling), t === null)) return null;
    return t;
  }
  function Xr(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function Gd(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function hw(t, e) {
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
  function na(t) {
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
  var Vr = null;
  function nv(t) {
    t = t.nextSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var a = t.data;
        if (a === "/$" || a === "/&") {
          if (e === 0)
            return na(t.nextSibling);
          e--;
        } else
          a !== "$" && a !== "$!" && a !== "$?" && a !== "$~" && a !== "&" || e++;
      }
      t = t.nextSibling;
    }
    return null;
  }
  function uv(t) {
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
  function pw(t, e) {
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
  function vw(t) {
    Pp(function() {
      Pp(function(e) {
        return t(e);
      });
    });
  }
  function u0(t, e, a) {
    switch (e = Xi(a), t) {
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
  function i0(t, e, a) {
    for (var l in a) {
      var n = a[l];
      a.hasOwnProperty(l) && n != null && mt(t, e, l, null, VN, n);
    }
    a.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === Aa && (t.onclick = null), Wc(t);
  }
  function xf(t) {
    for (var e = t.attributes; e.length; )
      t.removeAttributeNode(e[0]);
    Wc(t);
  }
  var ua = /* @__PURE__ */ new Map(), iv = /* @__PURE__ */ new Set();
  function Vi(t) {
    if (typeof t.getRootNode == "function") {
      var e = t.getRootNode();
      if (e.nodeType === 9 || e.nodeType === 11) return e;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var ol = ct.d;
  ct.d = {
    f: gw,
    r: yw,
    D: bw,
    C: Sw,
    L: Nw,
    m: ww,
    X: Ew,
    S: Tw,
    M: zw
  };
  function gw() {
    var t = ol.f(), e = fs();
    return t || e;
  }
  function yw(t) {
    var e = qu(t);
    e !== null && e.tag === 5 && e.type === "form" ? Xg(e) : ol.r(t);
  }
  var Gu = typeof document > "u" ? null : document;
  function o0(t, e, a) {
    var l = Gu;
    if (l && typeof e == "string" && e) {
      var n = ea(e);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof a == "string" && (n += '[crossorigin="' + a + '"]'), iv.has(n) || (iv.add(n), t = { rel: t, crossOrigin: a, href: e }, l.querySelector(n) === null && (e = l.createElement("link"), ne(e, "link", t), Jt(e), l.head.appendChild(e)));
    }
  }
  function bw(t) {
    ol.D(t), o0("dns-prefetch", t, null);
  }
  function Sw(t, e) {
    ol.C(t, e), o0("preconnect", t, e);
  }
  function Nw(t, e, a) {
    ol.L(t, e, a);
    var l = Gu;
    if (l && t && e) {
      var n = 'link[rel="preload"][as="' + ea(e) + '"]';
      e === "image" && a && a.imageSrcSet ? (n += '[imagesrcset="' + ea(
        a.imageSrcSet
      ) + '"]', typeof a.imageSizes == "string" && (n += '[imagesizes="' + ea(
        a.imageSizes
      ) + '"]')) : n += '[href="' + ea(t) + '"]';
      var u = n;
      switch (e) {
        case "style":
          u = Bu(t);
          break;
        case "script":
          u = Qu(t);
      }
      if (!(ua.has(u) || (t = gt(
        {
          rel: "preload",
          href: e === "image" && a && a.imageSrcSet ? void 0 : t,
          as: e
        },
        a
      ), ua.set(u, t), l.querySelector(n) !== null || e === "style" && l.querySelector(uo(u)) || e === "script" && l.querySelector(io(u))))) {
        var i = l.createElement("link");
        ne(i, "link", t), e === "style" && (i[Ec] = !0, i.onload = i.onerror = function() {
          Hv(i);
        }), Jt(i), l.head.appendChild(i);
      }
    }
  }
  function ww(t, e) {
    ol.m(t, e);
    var a = Gu;
    if (a && t) {
      var l = e && typeof e.as == "string" ? e.as : "script", n = 'link[rel="modulepreload"][as="' + ea(l) + '"][href="' + ea(t) + '"]', u = n;
      switch (l) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = Qu(t);
      }
      if (!ua.has(u) && (t = gt({ rel: "modulepreload", href: t }, e), ua.set(u, t), a.querySelector(n) === null)) {
        switch (l) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (a.querySelector(io(u)))
              return;
        }
        l = a.createElement("link"), ne(l, "link", t), Jt(l), a.head.appendChild(l);
      }
    }
  }
  function Tw(t, e, a) {
    ol.S(t, e, a);
    var l = Gu;
    if (l && t) {
      var n = hu(l).hoistableStyles, u = Bu(t);
      e = e || "default";
      var i = n.get(u);
      if (!i) {
        var o = { loading: 0, preload: null };
        if (i = l.querySelector(
          uo(u)
        ))
          o.loading = 5;
        else {
          t = gt(
            { rel: "stylesheet", href: t, "data-precedence": e },
            a
          ), (a = ua.get(u)) && Qd(t, a);
          var c = i = l.createElement("link");
          Jt(c), ne(c, "link", t), c._p = new Promise(function(s, f) {
            c.onload = s, c.onerror = f;
          }), c.addEventListener("load", function() {
            o.loading |= 1;
          }), c.addEventListener("error", function() {
            o.loading |= 2;
          }), o.loading |= 4, pc(i, e, l);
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
  function Ew(t, e) {
    ol.X(t, e);
    var a = Gu;
    if (a && t) {
      var l = hu(a).hoistableScripts, n = Qu(t), u = l.get(n);
      u || (u = a.querySelector(io(n)), u || (t = gt({ src: t, async: !0 }, e), (e = ua.get(n)) && Xd(t, e), u = a.createElement("script"), Jt(u), ne(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function zw(t, e) {
    ol.M(t, e);
    var a = Gu;
    if (a && t) {
      var l = hu(a).hoistableScripts, n = Qu(t), u = l.get(n);
      u || (u = a.querySelector(io(n)), u || (t = gt({ src: t, async: !0, type: "module" }, e), (e = ua.get(n)) && Xd(t, e), u = a.createElement("script"), Jt(u), ne(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function ov(t, e, a, l) {
    var n = (n = Hl.current) ? Vi(n) : null;
    if (!n) throw Error(N(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof a.precedence == "string" && typeof a.href == "string" ? (a = Bu(a.href), e = hu(
          n
        ).hoistableStyles, l = e.get(a), l || (l = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, e.set(a, l)), l) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (a.rel === "stylesheet" && typeof a.href == "string" && typeof a.precedence == "string") {
          t = Bu(a.href);
          var u = hu(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            uo(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = ua.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: a.href,
            crossOrigin: a.crossOrigin,
            integrity: a.integrity,
            media: a.media,
            hrefLang: a.hrefLang,
            referrerPolicy: a.referrerPolicy
          }, ua.set(t, u)), Ow(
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
        return e = a.async, a = a.src, typeof a == "string" && e && typeof e != "function" && typeof e != "symbol" ? (a = Qu(a), e = hu(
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
  function Bu(t) {
    return 'href="' + ea(t) + '"';
  }
  function uo(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function c0(t) {
    return gt({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function Ow(t, e, a, l) {
    if (e = t.querySelector(
      'link[rel="preload"][as="style"][' + e + "]"
    )) {
      if (e[Ec] !== !0) {
        l.loading = 1;
        return;
      }
    } else
      e = t.createElement("link"), e[Ec] = !0, e.onload = e.onerror = Hv.bind(null, e), ne(e, "link", a), Jt(e), t.head.appendChild(e);
    l.preload = e, e.addEventListener("load", function() {
      return l.loading |= 1;
    }), e.addEventListener("error", function() {
      return l.loading |= 2;
    });
  }
  function Qu(t) {
    return '[src="' + ea(t) + '"]';
  }
  function io(t) {
    return "script[async]" + t;
  }
  function cv(t, e, a) {
    if (e.count++, e.instance === null)
      switch (e.type) {
        case "style":
          var l = t.querySelector(
            'style[data-href~="' + ea(a.href) + '"]'
          );
          if (l)
            return e.instance = l, Jt(l), l;
          var n = gt({}, a, {
            "data-href": a.href,
            "data-precedence": a.precedence,
            href: null,
            precedence: null
          });
          return l = (t.ownerDocument || t).createElement(
            "style"
          ), Jt(l), ne(l, "style", n), pc(l, a.precedence, t), e.instance = l;
        case "stylesheet":
          n = Bu(a.href);
          var u = t.querySelector(
            uo(n)
          );
          if (u)
            return e.state.loading |= 4, e.instance = u, Jt(u), u;
          l = c0(a), (n = ua.get(n)) && Qd(l, n), u = (t.ownerDocument || t).createElement("link"), Jt(u);
          var i = u;
          return i._p = new Promise(function(o, c) {
            i.onload = o, i.onerror = c;
          }), ne(u, "link", l), e.state.loading |= 4, pc(u, a.precedence, t), e.instance = u;
        case "script":
          return u = Qu(a.src), (n = t.querySelector(
            io(u)
          )) ? (e.instance = n, Jt(n), n) : (l = a, (n = ua.get(u)) && (l = gt({}, a), Xd(l, n)), t = t.ownerDocument || t, n = t.createElement("script"), Jt(n), ne(n, "link", l), t.head.appendChild(n), e.instance = n);
        case "void":
          return null;
        default:
          throw Error(N(443, e.type));
      }
    else
      e.type === "stylesheet" && (e.state.loading & 4) === 0 && (l = e.instance, e.state.loading |= 4, pc(l, a.precedence, t));
    return e.instance;
  }
  function pc(t, e, a) {
    for (var l = a.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = l.length ? l[l.length - 1] : null, u = n, i = 0; i < l.length; i++) {
      var o = l[i];
      if (o.dataset.precedence === e) u = o;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (e = a.nodeType === 9 ? a.head : a, e.insertBefore(t, e.firstChild));
  }
  function Qd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.title == null && (t.title = e.title);
  }
  function Xd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.integrity == null && (t.integrity = e.integrity);
  }
  var vc = null;
  function sv(t, e, a) {
    if (vc === null) {
      var l = /* @__PURE__ */ new Map(), n = vc = /* @__PURE__ */ new Map();
      n.set(a, l);
    } else
      n = vc, l = n.get(a), l || (l = /* @__PURE__ */ new Map(), n.set(a, l));
    if (l.has(t)) return l;
    for (l.set(t, null), a = a.getElementsByTagName(t), n = 0; n < a.length; n++) {
      var u = a[n];
      if (!(u[Pi] || u[te] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(e) || "";
        i = t + i;
        var o = l.get(i);
        o ? o.push(u) : l.set(i, [u]);
      }
    }
    return l;
  }
  function Zr(t, e, a) {
    t = t.ownerDocument || t, t.head.insertBefore(
      a,
      e === "title" ? t.querySelector("head > title") : null
    );
  }
  function kw(t, e, a) {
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
  function fv(t, e) {
    return t === "img" && e.src != null && e.src !== "" && e.onLoad == null && e.loading !== "lazy";
  }
  function s0(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function f0(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function rv(t, e) {
    typeof e.decode == "function" && (t.imgCount++, e.complete || (t.imgBytes += f0(e), t.suspenseyImages.push(e)), t = Aw.bind(t), e.decode().then(t, t));
  }
  function Cw(t, e, a, l) {
    if (a.type === "stylesheet" && (typeof l.media != "string" || matchMedia(l.media).matches !== !1) && (a.state.loading & 4) === 0) {
      if (a.instance === null) {
        var n = Bu(l.href), u = e.querySelector(
          uo(n)
        );
        if (u) {
          e = u._p, e !== null && typeof e == "object" && typeof e.then == "function" && (t.count++, t = Zi.bind(t), e.then(t, t)), a.state.loading |= 4, a.instance = u, Jt(u);
          return;
        }
        u = e.ownerDocument || e, l = c0(l), (n = ua.get(n)) && Qd(l, n), u = u.createElement("link"), Jt(u);
        var i = u;
        i._p = new Promise(function(o, c) {
          i.onload = o, i.onerror = c;
        }), ne(u, "link", l), a.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(a, e), (e = a.state.preload) && (a.state.loading & 3) === 0 && (t.count++, a = Zi.bind(t), e.addEventListener("load", a), e.addEventListener("error", a));
    }
  }
  var gc = 0;
  function _w(t, e) {
    return t.stylesheets && t.count === 0 && yc(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(a) {
      var l = setTimeout(function() {
        if (t.stylesheets && yc(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + e);
      0 < t.imgBytes && gc === 0 && (gc = 62500 * $N());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && yc(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > gc ? 50 : 800) + e
      );
      return t.unsuspend = a, function() {
        t.unsuspend = null, clearTimeout(l), clearTimeout(n);
      };
    } : null;
  }
  function r0(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) yc(t, t.stylesheets);
      else if (t.unsuspend) {
        var e = t.unsuspend;
        t.unsuspend = null, e();
      }
    }
  }
  function Zi() {
    this.count--, r0(this);
  }
  function Aw() {
    this.imgCount--, r0(this);
  }
  var $c = null;
  function yc(t, e) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, $c = /* @__PURE__ */ new Map(), e.forEach(Dw, t), $c = null, Zi.call(t));
  }
  function Dw(t, e) {
    if (!(e.state.loading & 4)) {
      var a = $c.get(t);
      if (a) var l = a.get(null);
      else {
        a = /* @__PURE__ */ new Map(), $c.set(t, a);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (a.set(i.dataset.precedence, i), l = i);
        }
        l && a.set(null, l);
      }
      n = e.instance, i = n.getAttribute("data-precedence"), u = a.get(i) || l, u === l && a.set(null, n), a.set(i, n), this.count++, l = Zi.bind(this), n.addEventListener("load", l), n.addEventListener("error", l), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), e.state.loading |= 4;
    }
  }
  var Ru = {
    $$typeof: _a,
    Provider: null,
    Consumer: null,
    _currentValue: Sn,
    _currentValue2: Sn,
    _threadCount: 0
  };
  function Mw(t, e, a, l, n, u, i, o, c) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = rf(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = rf(0), this.hiddenUpdates = rf(null), this.identifierPrefix = l, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = c, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function d0(t, e, a, l, n, u, i, o, c, s, f, p) {
    return t = new Mw(
      t,
      e,
      a,
      i,
      c,
      s,
      f,
      p,
      o
    ), e = 1, u === !0 && (e |= 24), u = Ae(3, null, null, e), t.current = u, u.stateNode = t, e = fd(), e.refCount++, t.pooledCache = e, e.refCount++, u.memoizedState = {
      element: l,
      isDehydrated: a,
      cache: e
    }, md(u), t;
  }
  function m0(t) {
    return t ? (t = fu, t) : fu;
  }
  function h0(t, e, a, l, n, u) {
    n = m0(n), l.context === null ? l.context = n : l.pendingContext = n, l = ql(e), l.payload = { element: a }, u = u === void 0 ? null : u, u !== null && (l.callback = u), a = Ll(t, l, e), a !== null && (De(a, t, e), Ei(a, t, e));
  }
  function dv(t, e) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var a = t.retryLane;
      t.retryLane = a !== 0 && a < e ? a : e;
    }
  }
  function Vd(t, e) {
    dv(t, e), (t = t.alternate) && dv(t, e);
  }
  function p0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Hn(t, 67108864);
      e !== null && De(e, t, 67108864), Vd(t, 67108864);
    }
  }
  function mv(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Ve();
      e = Ir(e);
      var a = Hn(t, e);
      a !== null && De(a, t, e), Vd(t, e);
    }
  }
  var Uu = !0;
  function Bw(t, e, a, l) {
    var n = G.T;
    G.T = null;
    var u = ct.p;
    try {
      ct.p = 2, Zd(t, e, a, l);
    } finally {
      ct.p = u, G.T = n;
    }
  }
  function Rw(t, e, a, l) {
    var n = G.T;
    G.T = null;
    var u = ct.p;
    try {
      ct.p = 8, Zd(t, e, a, l);
    } finally {
      ct.p = u, G.T = n;
    }
  }
  function Zd(t, e, a, l) {
    if (Uu) {
      var n = $r(l);
      if (n === null)
        Rf(
          t,
          e,
          l,
          Kc,
          a
        ), hv(t, l);
      else if (Hw(
        n,
        t,
        e,
        a,
        l
      ))
        l.stopPropagation();
      else if (hv(t, l), e & 4 && -1 < Uw.indexOf(t)) {
        for (; n !== null; ) {
          var u = qu(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = pn(u.pendingLanes);
                  if (i !== 0) {
                    var o = u;
                    for (o.pendingLanes |= 2, o.entangledLanes |= 2; i; ) {
                      var c = 1 << 31 - Xe(i);
                      o.entanglements[1] |= c, i &= ~c;
                    }
                    xa(u), (ot & 6) === 0 && (Gc = Ge() + 500, no(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                o = Hn(u, 2), o !== null && De(o, u, 2), fs(), Vd(u, 2);
            }
          if (u = $r(l), u === null && Rf(
            t,
            e,
            l,
            Kc,
            a
          ), u === n) break;
          n = u;
        }
        n !== null && l.stopPropagation();
      } else
        Rf(
          t,
          e,
          l,
          null,
          a
        );
    }
  }
  function $r(t) {
    return t = ed(t), $d(t);
  }
  var Kc = null;
  function $d(t) {
    if (Kc = null, t = yn(t), t !== null) {
      var e = Ji(t);
      if (e === null) t = null;
      else {
        var a = e.tag;
        if (a === 13) {
          if (t = Sv(e), t !== null) return t;
          t = null;
        } else if (a === 31) {
          if (t = Nv(e), t !== null) return t;
          t = null;
        } else if (a === 3) {
          if (e.stateNode.current.memoizedState.isDehydrated)
            return e.tag === 3 ? e.stateNode.containerInfo : null;
          t = null;
        } else e !== t && (t = null);
      }
    }
    return Kc = t, null;
  }
  function v0(t) {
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
        switch (Jb()) {
          case kv:
            return 2;
          case Cv:
            return 8;
          case Tc:
          case Wb:
            return 32;
          case _v:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var Kr = !1, Ql = null, Xl = null, Vl = null, $i = /* @__PURE__ */ new Map(), Ki = /* @__PURE__ */ new Map(), _l = [], Uw = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function hv(t, e) {
    switch (t) {
      case "focusin":
      case "focusout":
        Ql = null;
        break;
      case "dragenter":
      case "dragleave":
        Xl = null;
        break;
      case "mouseover":
      case "mouseout":
        Vl = null;
        break;
      case "pointerover":
      case "pointerout":
        $i.delete(e.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        Ki.delete(e.pointerId);
    }
  }
  function mi(t, e, a, l, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: e,
      domEventName: a,
      eventSystemFlags: l,
      nativeEvent: u,
      targetContainers: [n]
    }, e !== null && (e = qu(e), e !== null && p0(e)), t) : (t.eventSystemFlags |= l, e = t.targetContainers, n !== null && e.indexOf(n) === -1 && e.push(n), t);
  }
  function Hw(t, e, a, l, n) {
    switch (e) {
      case "focusin":
        return Ql = mi(
          Ql,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "dragenter":
        return Xl = mi(
          Xl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "mouseover":
        return Vl = mi(
          Vl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return $i.set(
          u,
          mi(
            $i.get(u) || null,
            t,
            e,
            a,
            l,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, Ki.set(
          u,
          mi(
            Ki.get(u) || null,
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
  function g0(t) {
    var e = yn(t.target);
    if (e !== null) {
      var a = Ji(e);
      if (a !== null) {
        if (e = a.tag, e === 13) {
          if (e = Sv(a), e !== null) {
            t.blockedOn = e, jh(t.priority, function() {
              mv(a);
            });
            return;
          }
        } else if (e === 31) {
          if (e = Nv(a), e !== null) {
            t.blockedOn = e, jh(t.priority, function() {
              mv(a);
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
  function bc(t) {
    if (t.blockedOn !== null) return !1;
    for (var e = t.targetContainers; 0 < e.length; ) {
      var a = $r(t.nativeEvent);
      if (a === null) {
        a = t.nativeEvent;
        var l = new a.constructor(
          a.type,
          a
        );
        Ff = l, a.target.dispatchEvent(l), Ff = null;
      } else
        return e = qu(a), e !== null && p0(e), t.blockedOn = a, !1;
      e.shift();
    }
    return !0;
  }
  function pv(t, e, a) {
    bc(t) && a.delete(e);
  }
  function xw() {
    Kr = !1, Ql !== null && bc(Ql) && (Ql = null), Xl !== null && bc(Xl) && (Xl = null), Vl !== null && bc(Vl) && (Vl = null), $i.forEach(pv), Ki.forEach(pv);
  }
  function Po(t, e) {
    t.blockedOn === e && (t.blockedOn = null, Kr || (Kr = !0, Xt.unstable_scheduleCallback(
      Xt.unstable_NormalPriority,
      xw
    )));
  }
  var tc = null;
  function vv(t) {
    tc !== t && (tc = t, Xt.unstable_scheduleCallback(
      Xt.unstable_NormalPriority,
      function() {
        tc === t && (tc = null);
        for (var e = 0; e < t.length; e += 3) {
          var a = t[e], l = t[e + 1], n = t[e + 2];
          if (typeof l != "function") {
            if ($d(l || a) === null)
              continue;
            break;
          }
          var u = qu(a);
          u !== null && (t.splice(e, 3), e -= 3, mr(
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
  function Hu(t) {
    function e(c) {
      return Po(c, t);
    }
    Ql !== null && Po(Ql, t), Xl !== null && Po(Xl, t), Vl !== null && Po(Vl, t), $i.forEach(e), Ki.forEach(e);
    for (var a = 0; a < _l.length; a++) {
      var l = _l[a];
      l.blockedOn === t && (l.blockedOn = null);
    }
    for (; 0 < _l.length && (a = _l[0], a.blockedOn === null); )
      g0(a), a.blockedOn === null && _l.shift();
    if (a = (t.ownerDocument || t).$$reactFormReplay, a != null)
      for (l = 0; l < a.length; l += 3) {
        var n = a[l], u = a[l + 1], i = n[Be] || null;
        if (typeof u == "function")
          i || vv(a);
        else if (i) {
          var o = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[Be] || null)
              o = i.formAction;
            else if ($d(n) !== null) continue;
          } else o = i.action;
          typeof o == "function" ? a[l + 1] = o : (a.splice(l, 3), l -= 3), vv(a);
        }
      }
  }
  function y0() {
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
  function Kd(t) {
    this._internalRoot = t;
  }
  ms.prototype.render = Kd.prototype.render = function(t) {
    var e = this._internalRoot;
    if (e === null) throw Error(N(409));
    var a = e.current, l = Ve();
    h0(a, l, t, e, null, null);
  };
  ms.prototype.unmount = Kd.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var e = t.containerInfo;
      h0(t.current, 2, null, t, null, null), fs(), e[xu] = null;
    }
  };
  function ms(t) {
    this._internalRoot = t;
  }
  ms.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var e = Uv();
      t = { blockedOn: null, target: t, priority: e };
      for (var a = 0; a < _l.length && e !== 0 && e < _l[a].priority; a++) ;
      _l.splice(a, 0, t), a === 0 && g0(t);
    }
  };
  var gv = yv.version;
  if (gv !== "19.3.1")
    throw Error(
      N(
        527,
        gv,
        "19.3.1"
      )
    );
  ct.findDOMNode = function(t) {
    var e = t._reactInternals;
    if (e === void 0)
      throw typeof t.render == "function" ? Error(N(188)) : (t = Object.keys(t).join(","), Error(N(268, t)));
    return t = qb(e), t = t !== null ? wv(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var qw = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: G,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (hi = __REACT_DEVTOOLS_GLOBAL_HOOK__, !hi.isDisabled && hi.supportsFiber))
    try {
      Wi = hi.inject(
        qw
      ), Qe = hi;
    } catch {
    }
  var hi;
  hs.createRoot = function(t, e) {
    if (!bv(t)) throw Error(N(299));
    var a = !1, l = "", n = Ig, u = Pg, i = ty;
    return e != null && (e.unstable_strictMode === !0 && (a = !0), e.identifierPrefix !== void 0 && (l = e.identifierPrefix), e.onUncaughtError !== void 0 && (n = e.onUncaughtError), e.onCaughtError !== void 0 && (u = e.onCaughtError), e.onRecoverableError !== void 0 && (i = e.onRecoverableError)), e = d0(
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
      y0
    ), t[xu] = e.current, Ld(t), new Kd(e);
  };
  hs.hydrateRoot = function(t, e, a) {
    if (!bv(t)) throw Error(N(299));
    var l = !1, n = "", u = Ig, i = Pg, o = ty, c = null;
    return a != null && (a.unstable_strictMode === !0 && (l = !0), a.identifierPrefix !== void 0 && (n = a.identifierPrefix), a.onUncaughtError !== void 0 && (u = a.onUncaughtError), a.onCaughtError !== void 0 && (i = a.onCaughtError), a.onRecoverableError !== void 0 && (o = a.onRecoverableError), a.formState !== void 0 && (c = a.formState)), e = d0(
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
      y0
    ), e.context = m0(null), a = e.current, l = Ve(), l = Ir(l), n = ql(l), n.callback = null, Ll(a, n, l), a = l, e.current.lanes = a, Ii(e, a), xa(e), t[xu] = e.current, Ld(t), new ms(e);
  };
  hs.version = "19.3.1";
});

// node_modules/react-dom/client.js
var w0 = wa((X2, N0) => {
  "use strict";
  function S0() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(S0);
      } catch (t) {
        console.error(t);
      }
  }
  S0(), N0.exports = b0();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var E0 = wa((ps) => {
  "use strict";
  var Lw = /* @__PURE__ */ Symbol.for("react.transitional.element"), jw = /* @__PURE__ */ Symbol.for("react.fragment");
  function T0(t, e, a) {
    var l = null;
    if (a !== void 0 && (l = "" + a), e.key !== void 0 && (l = "" + e.key), "key" in e) {
      a = {};
      for (var n in e)
        n !== "key" && (a[n] = e[n]);
    } else a = e;
    return e = a.ref, {
      $$typeof: Lw,
      type: t,
      key: l,
      ref: e !== void 0 ? e : null,
      props: a
    };
  }
  ps.Fragment = jw;
  ps.jsx = T0;
  ps.jsxs = T0;
});

// node_modules/react/jsx-runtime.js
var U = wa(($2, z0) => {
  "use strict";
  z0.exports = E0();
});

// screens/index.jsx
var Xs = k(Ao(), 1), Pm = k(w0(), 1);

// screens/card.jsx
var Ts = k(qt(), 1);
import { drawWith as Jw } from "../../kit.js";

// design/react/kit/build.jsx
var bs = k(qt(), 1);

// design/react/kit/pane.jsx
var tm = k(qt(), 1);

// design/react/kit/names.js
var rt = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var qa = k(U(), 1);
function Pl({ small: t, children: e }) {
  return /* @__PURE__ */ (0, qa.jsx)("svg", { className: rt("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: e });
}
var O0 = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function La({ state: t, label: e }) {
  return /* @__PURE__ */ (0, qa.jsx)("svg", { className: rt("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...e ? { role: "img", "aria-label": e } : { "aria-hidden": !0 }, children: O0[t] ? /* @__PURE__ */ (0, qa.jsx)("path", { d: O0[t] }) : /* @__PURE__ */ (0, qa.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var cl = ({ label: t }) => /* @__PURE__ */ (0, qa.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function Re() {
  return /* @__PURE__ */ (0, qa.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, qa.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var we = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, qa.jsx)("span", { className: "dot", role: "img", "aria-label": t }), sl = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, qa.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var k0 = k(qt(), 1), vs = (0, k0.createContext)(null);

// design/react/kit/sizes.jsx
var de = k(qt(), 1), Jd = k(Ao(), 1);
var ga = k(U(), 1), gs = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, Yw = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, Gw = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, Qw = 1100, fl = (0, de.createContext)(null), Wd = /* @__PURE__ */ new Map(), Xw = (t) => {
  try {
    return Wd.get(t) || localStorage.getItem(`design-size:${t}`);
  } catch {
    return Wd.get(t);
  }
}, C0 = (t, e) => {
  Wd.set(t, e);
  try {
    localStorage.setItem(`design-size:${t}`, e);
  } catch {
  }
};
function Fd(t, e, a) {
  let [l, n] = (0, de.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [u, i] = (0, de.useState)(null), [, o] = (0, de.useState)(0), c = (0, de.useRef)(0), s = (0, de.useRef)(null), f = () => {
    let D = e.current, I = D?.closest(".app");
    if (!I) return;
    let Ft = D.querySelector(".zone"), It = Ft?.querySelector(":scope > .below");
    It?.offsetHeight && (c.current = It.offsetHeight);
    let ve = { width: I.clientWidth, zone: Ft?.clientHeight || 0, below: c.current };
    n((Oe) => Oe.width === ve.width && Oe.zone === ve.zone && Oe.below === ve.below ? Oe : ve);
  };
  (0, de.useLayoutEffect)(f), (0, de.useLayoutEffect)(() => {
    let D = e.current?.closest(".app");
    if (!D) return;
    let I = 0, Ft = new ResizeObserver(() => {
      cancelAnimationFrame(I), I = requestAnimationFrame(() => p(f));
    });
    return Ft.observe(D), () => {
      cancelAnimationFrame(I), Ft.disconnect();
    };
  }, []), (0, de.useLayoutEffect)(() => () => {
    s.current && (s.current(), i(null));
  }, [t]);
  function p(D) {
    let I = e.current?.closest(".app");
    I && globalThis.redraw ? globalThis.redraw.around(I, () => (0, Jd.flushSync)(D)) : (0, Jd.flushSync)(D);
  }
  let d = l.width < 900, h = !!t && !d, b = t === "build", T = b ? ["contracted", "standard", "expanded"] : l.width >= Qw ? ["narrow", "half", "full"] : ["narrow", "full"], R = (D) => T.includes(D) ? D : T[0], m = Yw[t] || a, r = h ? u?.size || R(Xw(t) || m) : null, v = (D) => {
    if (b) return D === "contracted" ? 45 : D === "standard" ? Math.max(264, Math.round(l.zone / 2)) : l.zone - l.below;
    let I = l.width - (e.current.querySelector(".side")?.offsetWidth || 0);
    return D === "narrow" ? l.width < 1200 ? 300 : 372 : D === "half" ? Math.round(I / 2) : I;
  }, y = (D) => e.current.matches(D) ? e.current : e.current.querySelector(D), C = () => y(b ? ".buildpart" : ".sized"), x = (D) => b ? { height: `${D.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(D).gridTemplateColumns }, O = (D) => {
    let I = C(), Ft = matchMedia("(prefers-reduced-motion: reduce)").matches, It = I && !Ft && x(I);
    if (p(D), !It) return;
    let ve = getComputedStyle(I);
    I.animate([It, x(I)], { duration: parseFloat(ve.getPropertyValue("--t-regular")) || 0, easing: ve.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, M = (D) => {
    !T.includes(D) || D === r || O(() => {
      C0(t, D), o((I) => I + 1);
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
    set: M,
    start: (D) => {
      if (D.button || s.current) return;
      D.preventDefault(), D.currentTarget.focus({ preventScroll: !0 });
      let I = y(b ? ".zone" : ".sized").getBoundingClientRect(), Ft = { x: D.clientX, y: D.clientY }, It = null, ve = (dn) => {
        if (!It && Math.abs(dn.clientX - Ft.x) + Math.abs(dn.clientY - Ft.y) < 3) return;
        let ib = b ? dn.clientY - I.top : I.right - dn.clientX, Vs = Math.round(Math.min(Math.max(ib, v(T[0])), v(T.at(-1)))), ob = T.reduce((eh, ah) => Math.abs(v(ah) - Vs) < Math.abs(v(eh) - Vs) ? ah : eh);
        It = { px: Vs, size: ob }, p(() => i(It));
      }, Oe = () => {
        removeEventListener("pointermove", ve), removeEventListener("pointerup", Q), removeEventListener("pointercancel", ce), removeEventListener("keydown", th, !0), s.current = null;
      }, Q = () => {
        Oe(), It && O(() => {
          C0(t, It.size), i(null);
        });
      }, ce = () => {
        Oe(), It && O(() => i(null));
      }, th = (dn) => {
        dn.key === "Escape" && (dn.preventDefault(), ce());
      };
      addEventListener("pointermove", ve), addEventListener("pointerup", Q), addEventListener("pointercancel", ce), addEventListener("keydown", th, !0), s.current = Oe;
    },
    usual: () => M(R(m)),
    step: (D) => M(T[T.indexOf(r) + D]),
    /* Where a build is low, a question takes one line in Standard. */
    short: b && r === "standard" && l.zone > 0 && l.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => M(T.at(-2)),
    talk: () => {
      r === T.at(-1) && (b || r === "full") && M(T.at(-2)), e.current.querySelector(".composer textarea")?.focus();
    }
  };
}
function Id() {
  let { size: t, ladder: e, build: a, step: l } = (0, de.useContext)(fl), n = e.indexOf(t), u = (c, s) => {
    let f = e[n + c], p = f ? `${c > 0 ? "Expand" : "Contract"} to ${gs[f]}` : `Already the ${c > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, ga.jsx)("button", { type: "button", className: "icon-btn", "data-f": c > 0 ? "bigger" : "smaller", "aria-disabled": !f, "aria-label": p, title: f ? p : void 0, onClick: () => l(c), children: /* @__PURE__ */ (0, ga.jsx)(Pl, { children: /* @__PURE__ */ (0, ga.jsx)("path", { d: Gw[s] }) }) });
  }, i = u(-1, a ? "up" : "right"), o = u(1, a ? "down" : "left");
  return /* @__PURE__ */ (0, ga.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    a ? i : o,
    /* @__PURE__ */ (0, ga.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: gs[t] }),
    a ? o : i
  ] });
}
function Pd() {
  let { size: t, build: e, start: a, step: l, set: n, ladder: u, usual: i } = (0, de.useContext)(fl), o = (c) => {
    let s = e ? "ArrowDown" : "ArrowLeft", f = e ? "ArrowUp" : "ArrowRight";
    if (c.key === s) l(1);
    else if (c.key === f) l(-1);
    else if (c.key === "Home") n(u[0]);
    else if (c.key === "End") n(u.at(-1));
    else return;
    c.preventDefault();
  };
  return /* @__PURE__ */ (0, ga.jsx)(
    "div",
    {
      className: `grab ${e ? "y" : "x"}`,
      "data-f": "grab",
      role: "separator",
      tabIndex: 0,
      "aria-orientation": e ? "horizontal" : "vertical",
      "aria-label": `Size: ${gs[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: a,
      onKeyDown: o,
      onDoubleClick: i
    }
  );
}
function ys({ sizes: t }) {
  let { drag: e, ladder: a, extent: l, build: n, size: u } = t;
  return e ? /* @__PURE__ */ (0, ga.jsx)("div", { className: "stops", "aria-hidden": "true", children: a.map((i) => {
    let o = l(i), c = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${o}` : "Expanded \xB7 all but the box" : `${gs[i]} \xB7 ${o}`;
    return /* @__PURE__ */ (0, ga.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: o } : { left: `calc(100% - ${o}px)` }, children: /* @__PURE__ */ (0, ga.jsx)("span", { children: c }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var ie = k(U(), 1);
function me({ label: t, title: e, aside: a, actions: l, onClose: n, foot: u, children: i, prose: o }) {
  let c = (0, tm.useContext)(vs), s = (0, tm.useContext)(fl);
  return /* @__PURE__ */ (0, ie.jsxs)("aside", { className: "pane", "aria-label": t || e, children: [
    /* @__PURE__ */ (0, ie.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, ie.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, ie.jsx)("h2", { className: "title", children: e }),
      a && s?.size !== "narrow" && /* @__PURE__ */ (0, ie.jsx)("span", { className: "aside", children: a }),
      s && /* @__PURE__ */ (0, ie.jsx)("span", { className: "spacer" }),
      l,
      n && (s ? /* @__PURE__ */ (0, ie.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, ie.jsx)(Pl, { children: /* @__PURE__ */ (0, ie.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, ie.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      s && /* @__PURE__ */ (0, ie.jsx)(Id, {})
    ] }),
    c && /* @__PURE__ */ (0, ie.jsx)("div", { className: "narrow-only", children: c }),
    /* @__PURE__ */ (0, ie.jsx)("div", { className: o ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, ie.jsx)("div", { className: "foot", children: u }),
    s && /* @__PURE__ */ (0, ie.jsx)(Pd, {})
  ] });
}

// design/react/kit/build.jsx
var em = k(U(), 1);

// design/react/kit/composer.jsx
var rl = k(qt(), 1);
var oe = k(U(), 1);
function am({ label: t = "Message", placeholder: e, value: a, onChange: l, onSend: n, disabled: u, to: i, tools: o, about: c, onDropAbout: s, commands: f, onCommand: p, className: d }) {
  let h = (0, rl.useRef)(null), b = (0, rl.useId)(), [T, R] = (0, rl.useState)(0), [m, r] = (0, rl.useState)(!1), [v, y] = (0, rl.useState)(!1), C = (0, rl.useRef)(!1), x = !u && !m && !v && /^\/[^\s/]*$/.test(a) ? a.toLowerCase() : null, O = x === null ? [] : (f || []).filter((Q) => Q.name.toLowerCase().startsWith(x)), M = Math.min(T, O.length - 1), at = (Q) => {
    R(0), p(Q);
  }, D = (Q) => {
    R(0), r(!1), l(Q.target.value);
  }, I = (Q) => {
    O.length && Q.preventDefault();
  }, Ft = (Q) => {
    !Q.currentTarget.contains(Q.relatedTarget) && document.activeElement !== Q.target && y(!0);
  }, It = (Q) => {
    if (Q.preventDefault(), O.length) {
      at(O[M]);
      return;
    }
    let ce = a.trim();
    ce && !u && n(ce);
  }, ve = (Q) => {
    if (!Q.nativeEvent.isComposing) {
      if (Q.key === "Enter") {
        if (Q.repeat && C.current) {
          Q.preventDefault();
          return;
        }
        C.current = !1;
      }
      if (O.length && !Q.shiftKey && !Q.altKey && !Q.ctrlKey && !Q.metaKey) {
        let ce = { ArrowDown: 1, ArrowUp: -1 }[Q.key];
        if (ce) {
          Q.preventDefault(), R((M + ce + O.length) % O.length);
          return;
        }
        if (Q.key === "Escape") {
          Q.preventDefault(), Q.stopPropagation(), r(!0);
          return;
        }
        if (Q.key === "Enter") {
          Q.preventDefault(), Q.repeat || (C.current = !0, at(O[M]));
          return;
        }
      }
      Q.key !== "Enter" || Q.shiftKey || Q.currentTarget.closest(".app")?.clientWidth < 900 || (Q.preventDefault(), Q.repeat || h.current.requestSubmit());
    }
  }, Oe = O.length > 0;
  return /* @__PURE__ */ (0, oe.jsxs)(oe.Fragment, { children: [
    Oe && /* @__PURE__ */ (0, oe.jsx)("ul", { className: "commands", id: b, role: "listbox", "aria-label": "Commands", onMouseDown: I, children: O.map((Q, ce) => /* @__PURE__ */ (0, oe.jsxs)("li", { id: `${b}-${ce}`, role: "option", "aria-selected": ce === M, onClick: () => at(Q), children: [
      /* @__PURE__ */ (0, oe.jsx)("b", { children: Q.name }),
      /* @__PURE__ */ (0, oe.jsx)("span", { children: Q.hint })
    ] }, Q.name)) }),
    /* @__PURE__ */ (0, oe.jsxs)("form", { ref: h, className: rt("composer", d), onSubmit: It, onFocus: () => y(!1), onBlur: Ft, children: [
      c && /* @__PURE__ */ (0, oe.jsxs)("div", { className: "about-line", children: [
        /* @__PURE__ */ (0, oe.jsx)("span", { children: c }),
        s && /* @__PURE__ */ (0, oe.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: s, children: "\xD7" })
      ] }),
      /* @__PURE__ */ (0, oe.jsx)(
        "textarea",
        {
          rows: 1,
          "aria-label": t,
          placeholder: e,
          value: a,
          onChange: D,
          onKeyDown: ve,
          "aria-autocomplete": f ? "list" : void 0,
          "aria-controls": Oe ? b : void 0,
          "aria-activedescendant": Oe ? `${b}-${M}` : void 0
        }
      ),
      /* @__PURE__ */ (0, oe.jsxs)("div", { className: "to", children: [
        /* @__PURE__ */ (0, oe.jsxs)("span", { children: [
          o,
          i
        ] }),
        /* @__PURE__ */ (0, oe.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, onMouseDown: I, children: "\u2191" })
      ] })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var nm = k(qt(), 1);

// design/react/kit/button.jsx
var lm = k(U(), 1);
function _({ variant: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, lm.jsx)("button", { type: e, className: rt("btn", t, a), ...l });
}
function yt({ muted: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, lm.jsx)("button", { type: e, className: rt("link", t && "muted", a), ...l });
}

// design/react/kit/cover.jsx
var _0 = k(U(), 1);

// design/react/kit/field.jsx
var Vw = k(qt(), 1);
var qn = k(U(), 1);
function oo({ rows: t, onChange: e, className: a, ...l }) {
  return /* @__PURE__ */ (0, qn.jsx)(
    t ? "textarea" : "input",
    {
      className: rt("field", a),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...l,
      onChange: e && ((u) => e(u.target.value, u))
    }
  );
}
function ia({ radio: t, answer: e, hint: a, onChange: l, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, qn.jsxs)("label", { className: rt("tick", e && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, qn.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: l && ((o) => l(o.target.checked, o)) }),
    (u || a) && /* @__PURE__ */ (0, qn.jsxs)("span", { children: [
      u,
      a && /* @__PURE__ */ (0, qn.jsx)("small", { children: a })
    ] })
  ] });
}

// design/react/kit/list.jsx
var nt = k(U(), 1);
function Te({ title: t, words: e, acts: a, children: l }) {
  return /* @__PURE__ */ (0, nt.jsxs)("section", { className: "group", children: [
    a || e ? /* @__PURE__ */ (0, nt.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, nt.jsxs)("h2", { children: [
        t,
        e && /* @__PURE__ */ (0, nt.jsx)("span", { children: e })
      ] }),
      a && /* @__PURE__ */ (0, nt.jsx)("div", { className: "acts", children: a })
    ] }) : t && /* @__PURE__ */ (0, nt.jsx)("h2", { children: t }),
    /* @__PURE__ */ (0, nt.jsx)("ul", { children: l })
  ] });
}
function Ue({ id: t, name: e, why: a, mark: l, num: n, tone: u, picked: i, onPick: o, pickLabel: c, grip: s, current: f, onOpen: p, end: d, inside: h, className: b, href: T, ...R }) {
  let m = T != null, r = m ? "a" : "button";
  return /* @__PURE__ */ (0, nt.jsxs)(nt.Fragment, { children: [
    /* @__PURE__ */ (0, nt.jsxs)("li", { className: rt("line-item", b), "data-row": t, children: [
      o && /* @__PURE__ */ (0, nt.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, nt.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": c || `Pick ${e}`, onChange: (v) => o(v.target.checked) }) }),
      s && /* @__PURE__ */ (0, nt.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, nt.jsxs)(r, { type: m ? void 0 : "button", href: m ? T : void 0, className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": f ? "true" : void 0, onClick: p, ...R, children: [
        /* @__PURE__ */ (0, nt.jsx)("span", { className: "mark", children: l }),
        /* @__PURE__ */ (0, nt.jsx)("span", { className: "name", children: e }),
        /* @__PURE__ */ (0, nt.jsx)("span", { className: rt("why", u), children: a }),
        n && /* @__PURE__ */ (0, nt.jsx)("span", { className: "num", children: n })
      ] }),
      d
    ] }),
    h && /* @__PURE__ */ (0, nt.jsx)("li", { className: "inside", children: h })
  ] });
}
function co({ done: t, total: e, label: a, open: l, onOpen: n, ...u }) {
  if (!e && !n) return /* @__PURE__ */ (0, nt.jsx)("span", { className: "count-end gap", "aria-hidden": "true" });
  let i = /* @__PURE__ */ (0, nt.jsxs)(nt.Fragment, { children: [
    e > 0 && /* @__PURE__ */ (0, nt.jsx)("span", { className: "meter short", "aria-hidden": "true", children: /* @__PURE__ */ (0, nt.jsx)("i", { style: { width: `${t / e * 100}%` } }) }),
    /* @__PURE__ */ (0, nt.jsx)("span", { className: "n", children: e > 0 && `${t}/${e}` }),
    n && /* @__PURE__ */ (0, nt.jsx)(Re, {})
  ] });
  return n ? /* @__PURE__ */ (0, nt.jsx)("button", { type: "button", className: "count-end", "aria-expanded": !!l, "aria-label": e > 0 ? `${a}, ${t} of ${e}` : a, onClick: n, ...u, children: i }) : /* @__PURE__ */ (0, nt.jsx)("span", { className: "count-end", children: i });
}
var um = ({ children: t }) => /* @__PURE__ */ (0, nt.jsxs)("span", { className: "drafted", children: [
  /* @__PURE__ */ (0, nt.jsx)("span", { children: t }),
  /* @__PURE__ */ (0, nt.jsx)("span", { className: "muted", children: " \xB7 draft" })
] });

// design/react/kit/layout.jsx
var Xu = k(qt(), 1);

// design/react/kit/kept.js
var A0 = k(qt(), 1), Ss = "foot", im = /* @__PURE__ */ new Map();
function om(t, e) {
  return (0, A0.useCallback)((a) => {
    if (!a) return;
    let l = !1, n = () => a.scrollHeight - a.clientHeight, u = () => {
      if (l || !a.clientHeight) return;
      let f = im.has(t) ? im.get(t) : e ? Ss : 0;
      (f === Ss ? n() <= 0 : n() < f) || (a.scrollTop = f === Ss ? a.scrollHeight : f, c());
    }, i = new ResizeObserver(() => u()), o = new MutationObserver(() => u()), c = () => {
      l = !0, i.disconnect(), o.disconnect();
    }, s = () => {
      a.scrollTop && c(), l && a.clientHeight && im.set(t, e && n() - a.scrollTop < 1 ? Ss : a.scrollTop);
    };
    return i.observe(a), o.observe(a, { childList: !0, subtree: !0 }), u(), a.addEventListener("scroll", s, { passive: !0 }), () => {
      c(), a.removeEventListener("scroll", s);
    };
  }, [t, e]);
}

// design/react/kit/layout.jsx
var W = k(U(), 1), cm = (t) => t.closest(".app")?.clientWidth < 900;
function Zw() {
  let t = (0, Xu.useRef)(null);
  return (0, Xu.useLayoutEffect)(() => {
    let e = t.current.parentElement, a = e.querySelector(":scope > .pane"), l = document.activeElement, n = cm(e) ? "pushes-in" : "slides-in";
    a.classList.add(n);
    let u = () => a.classList.remove(n);
    return a.addEventListener("animationend", u), cm(e) && a.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      a.removeEventListener("animationend", u);
      let i = e.querySelector(":scope > .pane"), o = i?.contains(document.activeElement), c = e.querySelector(':scope > .screen > .scroll [aria-current="true"]') || l;
      if (i && e.isConnected && cm(e) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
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
  }, []), /* @__PURE__ */ (0, W.jsx)("span", { ref: t, hidden: !0 });
}
var sm = (t, e) => typeof t == "function" ? t(e) : t, D0 = (t) => ({ size: t.size, short: t.short, talk: t.talk }), M0 = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function Ke({ name: t, side: e, head: a, banner: l, children: n, foot: u, opened: i, bar: o, cover: c, scrollClass: s, kind: f, usual: p }) {
  let d = om(t), h = (0, Xu.useRef)(null), b = Fd(f, h, p), T = sm(i, D0(b)), R = !!T && b.active;
  return /* @__PURE__ */ (0, W.jsxs)(W.Fragment, { children: [
    /* @__PURE__ */ (0, W.jsxs)("div", { ref: h, className: rt("frame", T && "opened", R && `sized size-${b.size}`, b.drag && "dragging"), style: M0(b.drag), inert: !!c, children: [
      e,
      /* @__PURE__ */ (0, W.jsxs)("section", { className: rt("screen", o && "with-bar"), children: [
        /* @__PURE__ */ (0, W.jsx)("header", { className: "head", children: a }),
        l,
        /* @__PURE__ */ (0, W.jsx)("div", { ref: d, className: rt("scroll", s), children: n }, t),
        u
      ] }),
      T && /* @__PURE__ */ (0, W.jsx)(Zw, {}),
      /* @__PURE__ */ (0, W.jsx)(vs.Provider, { value: l || null, children: /* @__PURE__ */ (0, W.jsx)(fl.Provider, { value: R ? b : null, children: T }) }),
      R && /* @__PURE__ */ (0, W.jsx)(ys, { sizes: b }),
      o
    ] }),
    c
  ] });
}
var $w = { narrow: "narrow-pane", wide: "wide" };
function so({ name: t, side: e, title: a, from: l, tabs: n, actions: u, onBack: i, banner: o, top: c, children: s, below: f, pane: p, size: d = "narrow", onPane: h, onTurn: b, paneNames: T, answering: R, cover: m, kind: r, usual: v, start: y = "end" }) {
  let C = om(`talk:${t}`, y !== "top"), x = (0, Xu.useRef)(null), O = Fd(r, x, v), M = D0(O), at = sm(p, M), D = !!at && O.active, I = D && O.build, Ft = /* @__PURE__ */ (0, W.jsx)("div", { ref: C, className: "talk", children: /* @__PURE__ */ (0, W.jsx)("div", { className: "column", children: s }) }, t), It = /* @__PURE__ */ (0, W.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, W.jsx)(fl.Provider, { value: D ? O : null, children: sm(f, M) }) }), ve = /* @__PURE__ */ (0, W.jsx)(fl.Provider, { value: D ? O : null, children: at }), Oe = I ? `build size-${O.size}` : rt(at && "with-pane", at && (D ? `sized size-${O.size}` : $w[O.build ? "wide" : d]), at && h && "on-pane", at && R && "answering");
  return /* @__PURE__ */ (0, W.jsxs)(W.Fragment, { children: [
    /* @__PURE__ */ (0, W.jsxs)("div", { ref: x, className: "frame", inert: !!m, children: [
      e,
      /* @__PURE__ */ (0, W.jsxs)("section", { className: rt("chat", Oe, O.drag && "dragging"), style: M0(O.drag), children: [
        /* @__PURE__ */ (0, W.jsxs)("header", { className: "head tight stacks", children: [
          /* @__PURE__ */ (0, W.jsxs)("div", { className: "head-row", children: [
            i && /* @__PURE__ */ (0, W.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: i, children: "\u2039" }),
            /* @__PURE__ */ (0, W.jsx)("h1", { children: a })
          ] }),
          (l || n || u) && /* @__PURE__ */ (0, W.jsxs)("div", { className: "head-row", children: [
            l && /* @__PURE__ */ (0, W.jsx)("span", { className: "aside", children: l }),
            /* @__PURE__ */ (0, W.jsx)("span", { className: "spacer" }),
            /* @__PURE__ */ (0, W.jsxs)("span", { className: "end-of-row", children: [
              n,
              u
            ] })
          ] })
        ] }),
        /* @__PURE__ */ (0, W.jsxs)("div", { className: "chat-top", children: [
          o,
          c,
          at && T && /* @__PURE__ */ (0, W.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: T.map((Q, ce) => /* @__PURE__ */ (0, W.jsx)("button", { type: "button", "aria-pressed": !!h == !!ce, onClick: () => b(!!ce), children: Q }, ce)) })
        ] }),
        I ? /* @__PURE__ */ (0, W.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, W.jsx)(ys, { sizes: O }),
          ve,
          Ft,
          It
        ] }) : /* @__PURE__ */ (0, W.jsxs)(W.Fragment, { children: [
          Ft,
          It,
          ve,
          D && /* @__PURE__ */ (0, W.jsx)(ys, { sizes: O })
        ] })
      ] })
    ] }),
    m
  ] });
}

// design/react/kit/menu.jsx
var Ln = k(qt(), 1);
var Ot = k(U(), 1), Kw = /* @__PURE__ */ (0, Ot.jsx)(Pl, { children: /* @__PURE__ */ (0, Ot.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), fm = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function rm({ item: t }) {
  let { label: e, run: a, href: l, icon: n, tail: u, danger: i, disabled: o, menu: c, className: s, ...f } = t, p = /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, Ot.jsx)("span", { className: "name", children: e }),
    u && /* @__PURE__ */ (0, Ot.jsx)("span", { className: "tail", children: u })
  ] }), d = { className: rt("nav", i && "danger", s), onClick: a, ...f };
  return l ? /* @__PURE__ */ (0, Ot.jsx)("a", { href: l, ...d, children: p }) : /* @__PURE__ */ (0, Ot.jsx)("button", { type: "button", disabled: o, ...d, ...c ? { "data-menu": "" } : {}, children: p });
}
var B0 = (t, e) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((a) => B0(a, t.label)) : [{ ...t, label: e ? t.wide || `${e} ${t.label.toLowerCase()}` : t.label }], dm = (t) => t.key ?? t.label;
function R0({ items: t }) {
  return /* @__PURE__ */ (0, Ot.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((e, a) => {
    if (e === "-") return [/* @__PURE__ */ (0, Ot.jsx)("li", { role: "separator" }, `-${a}`)];
    let { items: l, wide: n, key: u, ...i } = e;
    return l ? [
      ...B0(e).map((o, c) => {
        if (o === "-") return /* @__PURE__ */ (0, Ot.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${dm(e)}-${c}`);
        let { items: s, wide: f, key: p, ...d } = o;
        return /* @__PURE__ */ (0, Ot.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, Ot.jsx)(rm, { item: d }) }, `wide:${d.label}`);
      }),
      /* @__PURE__ */ (0, Ot.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, Ot.jsx)(rm, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, Ot.jsx)(R0, { items: l })
      ] }, dm(e))
    ] : [/* @__PURE__ */ (0, Ot.jsx)("li", { children: /* @__PURE__ */ (0, Ot.jsx)(rm, { item: i }) }, dm(e))];
  }) });
}
function jn({ label: t, items: e, className: a = "icon-btn", children: l = Kw, ...n }) {
  let u = (0, Ln.useRef)(null), i = (0, Ln.useRef)(null), o = e.filter(Boolean), c = (s) => s?.getAttribute("aria-expanded") === "true";
  return (0, Ln.useLayoutEffect)(() => {
    let s = i.current, f = u.current;
    i.current = f, c(f) ? fm(f) : !f && c(s) && fm(document);
  }), (0, Ln.useEffect)(() => () => {
    let s = i.current;
    c(s) && queueMicrotask(() => fm(document));
  }, []), o.length ? /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
    /* @__PURE__ */ (0, Ot.jsx)("button", { ref: u, type: "button", className: a, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: l }),
    /* @__PURE__ */ (0, Ot.jsx)(R0, { items: o })
  ] }) : null;
}

// design/react/kit/panel.jsx
var oa = k(U(), 1);
function ca({ label: t, onSubmit: e, children: a }) {
  return /* @__PURE__ */ (0, oa.jsx)(e ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: e && ((n) => {
    n.preventDefault(), e(n);
  }), children: a });
}
function fo({ action: t, children: e }) {
  return /* @__PURE__ */ (0, oa.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, oa.jsx)("p", { children: e }),
    t
  ] });
}
function mm({ title: t, className: e, children: a }) {
  return /* @__PURE__ */ (0, oa.jsxs)("div", { className: rt("empty", e), children: [
    /* @__PURE__ */ (0, oa.jsx)("h2", { children: t }),
    a
  ] });
}
function hm({ count: t, said: e = `${t} picked`, onClear: a, children: l }) {
  return /* @__PURE__ */ (0, oa.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, oa.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, oa.jsx)("span", { className: "said", role: "status", children: t ? e : "" }),
    /* @__PURE__ */ (0, oa.jsxs)("div", { className: "acts", children: [
      l,
      a && /* @__PURE__ */ (0, oa.jsx)("button", { type: "button", className: "link", onClick: a, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var U0 = k(U(), 1);

// design/react/kit/steps.jsx
var pm = k(U(), 1);

// design/react/kit/talk.jsx
var Ee = k(U(), 1);
function vm({ who: t, children: e }) {
  return /* @__PURE__ */ (0, Ee.jsxs)("div", { className: "reply prose", children: [
    t && /* @__PURE__ */ (0, Ee.jsx)("p", { className: "who", children: t }),
    e
  ] });
}
function gm({ title: t, label: e = typeof t == "string" ? t : void 0, stacked: a, page: l, answers: n, own: u, children: i }) {
  return /* @__PURE__ */ (0, Ee.jsxs)("div", { className: rt("question", a && "stacked", l && "open-page"), role: e && "group", "aria-label": e, children: [
    /* @__PURE__ */ (0, Ee.jsxs)("div", { className: "what", children: [
      t && /* @__PURE__ */ (0, Ee.jsx)("h3", { children: t }),
      i
    ] }),
    n && /* @__PURE__ */ (0, Ee.jsx)("div", { className: "acts", children: n }),
    u && /* @__PURE__ */ (0, Ee.jsx)("div", { className: "own", children: u })
  ] });
}
var ym = ({ children: t }) => /* @__PURE__ */ (0, Ee.jsx)("ul", { className: "findings", children: t });
function bm({ title: t, weight: e, must: a, state: l = "todo", label: n, children: u }) {
  return /* @__PURE__ */ (0, Ee.jsxs)("li", { children: [
    e && /* @__PURE__ */ (0, Ee.jsx)("span", { className: rt("weight", a && "must"), children: e }),
    /* @__PURE__ */ (0, Ee.jsx)(La, { state: l, label: n }),
    /* @__PURE__ */ (0, Ee.jsxs)("div", { children: [
      /* @__PURE__ */ (0, Ee.jsx)("b", { children: t }),
      u
    ] })
  ] });
}

// screens/live.jsx
var Ns = k(qt(), 1);
function H0({ name: t, bind: e, build: a }) {
  let [, l] = (0, Ns.useReducer)((n) => n + 1, 0);
  return (0, Ns.useLayoutEffect)(() => (e[t] = l, () => {
    delete e[t];
  }), [e, t]), dl(a) || null;
}

// screens/words.jsx
var ws = k(qt(), 1), q0 = k(U(), 1);
function x0({ build: t, className: e }) {
  let a = (0, ws.useRef)(null);
  return (0, ws.useLayoutEffect)(() => {
    globalThis.redraw(a.current, t());
  }), /* @__PURE__ */ (0, q0.jsx)("div", { ref: a, className: e });
}

// screens/card.jsx
var ro = k(U(), 1), Ww = {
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
}, L0 = (t, e) => (a) => {
  !a || a.saidAs === String(e) || (a.saidAs = String(e), a[t] !== e && (a[t] = e));
};
function Fw(t, e = {}, ...a) {
  if (t === "ae-words") return /* @__PURE__ */ (0, ro.jsx)(x0, { className: e.class, build: e.build }, e.name);
  if (t === "ae-live") return /* @__PURE__ */ (0, ro.jsx)(H0, { name: e.name, bind: e.bind, build: e.build }, e.name);
  if (t === "ae-reply") return /* @__PURE__ */ (0, ro.jsx)(vm, { who: e.who, children: a }, e.name);
  if (t === "ae-block") return /* @__PURE__ */ (0, ro.jsx)(Ts.Fragment, { children: a }, e.name);
  let l = { key: e["data-f"] || e["data-row"] || void 0 };
  for (let [n, u] of Object.entries(e))
    u === !1 || u == null || (n === "onwheel" ? l.ref = (i) => {
      i && (i.onwheel = u);
    } : n === "value" && (t === "textarea" || t === "input" && e.type === "text") ? (l.defaultValue = u, l.ref = L0("value", u)) : n === "ref" ? l.ref = u : n !== "selected" && (l[Ww[n] || n] = u), n === "class" && u === "btn yes" && (l.className = "btn needs yes"), n === "class" && u === "underlined" && (l.className = "link underlined"));
  if (t === "input" && ["checkbox", "radio"].includes(e.type) && (l.checked = !!e.checked, l.onChange ||= () => {
  }), t === "textarea" && e["data-f"]?.includes(":box:") && (l.className = "field"), t === "select") {
    let n = a.flat(9).find((u) => u?.props?.["data-chosen"])?.props.value;
    n !== void 0 && (l.defaultValue = n, l.ref = L0("value", n));
  }
  return t === "option" && e.selected && (l["data-chosen"] = !0), (0, Ts.createElement)(t, l, ...a);
}
var dl = (t) => Jw(Fw, t);

// screens/now.jsx
import * as Sm from "../../api.js";
import * as Os from "../ask.js";
import { arrivals as $0 } from "../moves.js";
import * as st from "../now-rules.js";
import { hasDraft as Iw } from "../sheet.js";
import { builderChat as Pw } from "../work.js";

// screens/shell.jsx
var Vu = k(U(), 1), he = /* @__PURE__ */ (0, Vu.jsx)("div", { className: "side", "aria-hidden": "true" }), ja = /* @__PURE__ */ (0, Vu.jsx)("span", {}), ml = () => matchMedia("(max-width: 899px)").matches, sa = (t) => t.down && /* @__PURE__ */ (0, Vu.jsxs)(fo, { children: [
  /* @__PURE__ */ (0, Vu.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function tn(t, e, a) {
  let l = history.state;
  location.hash === e ? (location.hash = a, history.replaceState({ list: e }, "")) : history.replaceState(l, "", a), t.draw();
}
function Ya(t, e) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", e), t.draw();
}

// screens/now.jsx
var z = k(U(), 1), j0 = 500, zs = { id: "", at: 0 }, Es = null, tT = (t, e) => {
  let a = Pw(t.kept, e);
  return a ? st.talk(a.id) : st.piece(e);
}, K0 = (t, e) => st.opens(e, tT(t, e.task));
function J0({ context: t, one: e, f: a }) {
  if (!e.task) return e.title;
  let l = !["", "yes", "kept", void 0].includes(t.kept.tasks.get(e.task)?.tidied), n = e.chat || !l && e.conversation;
  return /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: n ? st.talk(n) : st.piece(e.task), "data-f": a, children: e.title });
}
var Y0 = { running: "at work", ready: "getting ready", pausing: "pausing" }, G0 = { paused: "paused", stopped: "stopped", refused: "not merged", off: "switched off" }, Q0 = { limit: "waits", turn: "waits" }, X0 = (t, e) => /* @__PURE__ */ (0, z.jsx)("svg", { className: t, viewBox: "0 0 12 12", "aria-hidden": "true", children: /* @__PURE__ */ (0, z.jsx)("path", { d: e }) });
function eT(t) {
  return Y0[t] ? /* @__PURE__ */ (0, z.jsx)(cl, { label: Y0[t] }) : G0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    X0("state-mark", "M4 2.5v7M8 2.5v7"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: G0[t] })
  ] }) : Q0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    X0("state-mark todo", "M6 2.2a3.8 3.8 0 1 0 .01 0z"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: Q0[t] })
  ] }) : null;
}
var mo = (t, e, a) => e || t?.kind === "held" ? /* @__PURE__ */ (0, z.jsx)(sl, {}) : t ? /* @__PURE__ */ (0, z.jsx)(we, {}) : eT(a);
function hl({ f: t, num: e, sub: a, needs: l, current: n, href: u, onPress: i, ...o }) {
  return /* @__PURE__ */ (0, z.jsx)(
    Ue,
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
function aT({ view: t, row: { wait: e, name: a, projectName: l } }) {
  let n = t.ui.lost.has(e.decision), u = [a && l, st.waitSays(e, t.needs(e))].filter(Boolean).join(" \xB7 "), i = /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    n ? "Your answer didn't get through. " : "",
    u
  ] });
  return /* @__PURE__ */ (0, z.jsx)(
    hl,
    {
      f: `line:${e.decision}`,
      "data-line": e.decision,
      href: `#now/${e.decision}`,
      current: t.ui.shown === e.decision,
      mark: mo(e),
      name: a || l,
      tone: n ? "bad" : "",
      why: Iw(e) ? /* @__PURE__ */ (0, z.jsx)(um, { children: i }) : i
    }
  );
}
function W0({ context: t, row: e }) {
  return /* @__PURE__ */ (0, z.jsx)(
    hl,
    {
      sub: e.sub,
      f: `t:${e.flight.task}`,
      href: K0(t, e.flight),
      mark: mo(null, e.stuck, e.stands),
      name: e.name,
      tone: e.stuck ? "bad" : "muted",
      why: [e.projectName, e.says].filter(Boolean).join(" \xB7 "),
      num: e.time || ""
    }
  );
}
function V0({ view: t, id: e, label: a, done: l, total: n }) {
  return /* @__PURE__ */ (0, z.jsx)(co, { "data-f": e, done: l, total: n, label: n ? a : `${a}: what's lined up`, open: t.ui.open.has(e), onOpen: () => t.toggle(e) });
}
function Z0(t, e) {
  let a = (n) => n.ticket || n.title, l = $0(`next:${t}`, e.map(a));
  return e.map((n) => {
    let u = l(a(n));
    return /* @__PURE__ */ (0, z.jsx)("li", { className: u === null ? void 0 : "just", "data-since": u === null ? void 0 : Date.now() - u, children: n.title }, a(n));
  });
}
function lT({ context: t, view: e, s: a, next: l }) {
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
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `pause:${a.id}`, onClick: () => t.tell(() => Sm.post(i ? "resume" : "pause", { stream: a.id })), children: i ? "Continue" : "Pause" }),
      st.finishing(a) && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `stopnow:${a.id}`, onClick: () => t.tell(() => Sm.post("pause", { stream: a.id, now: !0 })), children: "Stop now" })
    ] })
  ] });
}
function nT({ context: t, view: e, group: a, row: l }) {
  if (l.type === "agent") return /* @__PURE__ */ (0, z.jsx)(W0, { context: t, row: l });
  let n = { why: l.says, tone: "muted" };
  if (l.type === "planning")
    return /* @__PURE__ */ (0, z.jsx)(hl, { f: `planning:${a.project}`, href: st.talk(l.conversation), mark: mo(null, l.stuck), name: l.name, ...n, end: /* @__PURE__ */ (0, z.jsx)(co, {}) });
  if (l.type === "fixes") {
    let p = l.fixes, d = `in:fixes:${a.project}`, h = e.ui.open.has(d), b = Z0(`fixes:${a.project}`, p.next);
    return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)(
        hl,
        {
          f: `next:fixes:${a.project}`,
          "aria-expanded": h,
          onPress: () => e.toggle(d),
          mark: mo(null, l.stuck, l.stands),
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
  let u = l.stream, i = `in:${u.id}`, o = u.planned ? [] : Z0(u.id, u.next), { chat: c, plan: s } = t.now.opens[u.id] || {}, f = e.isBuild(u.id) ? e.planAt(a.project) : c ? st.talk(c, s) : "";
  return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    /* @__PURE__ */ (0, z.jsx)(
      hl,
      {
        f: `open:${u.id}`,
        href: f || void 0,
        onPress: f ? void 0 : () => e.firstChat(a.project, u.id),
        mark: mo(null, !1, l.stands),
        name: l.name,
        ...n,
        end: u.planned ? /* @__PURE__ */ (0, z.jsx)(co, {}) : /* @__PURE__ */ (0, z.jsx)(V0, { view: e, id: i, label: u.title, done: u.done, total: u.total })
      }
    ),
    !u.planned && e.ui.open.has(i) && /* @__PURE__ */ (0, z.jsx)(lT, { context: t, view: e, s: u, next: o })
  ] });
}
var F0 = (t, e) => dl(() => Os.receipt({ now: t.now, tell: t.tell, draw: t.draw, down: t.down, words: e.lineWords, undone: e.undone }));
function uT({ context: t, view: e }) {
  let { now: a } = t, l = st.heading(a), n = st.needs(a, [...t.kept.projects.values()]).find((o) => o.type === "wait"), u = st.stuckAgents(a)[0], i = n ? `#now/${n.wait.decision}` : u ? K0(t, u.flight) : "#now";
  return /* @__PURE__ */ (0, z.jsxs)("div", { className: "page-head", children: [
    /* @__PURE__ */ (0, z.jsx)("h1", { className: "headline", children: st.waiting(a) ? /* @__PURE__ */ (0, z.jsxs)("a", { "data-f": "jump", className: "jump", href: i, children: [
      /* @__PURE__ */ (0, z.jsx)(we, {}),
      l
    ] }) : l }),
    F0(t, e),
    /* @__PURE__ */ (0, z.jsxs)("p", { className: "asides", children: [
      a.done.length > 0 && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", "data-f": "since", className: "link muted", "aria-expanded": e.ui.open.has("since"), onClick: () => e.toggle("since"), children: `${a.done.length} done since you left` }),
      a.decided.length > 0 && /* @__PURE__ */ (0, z.jsx)("a", { className: "link muted", href: "#decided", "data-f": "decided", children: `${a.decided.length} decided without you` })
    ] })
  ] });
}
var ks = ({ over: t, answers: e, boxes: a }) => /* @__PURE__ */ (0, z.jsx)(gm, { stacked: !0, answers: e, own: a.length > 0 && a, children: t.flat().some(Boolean) && /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: t }) }), iT = (t) => /* @__PURE__ */ (0, z.jsx)(ym, { children: t.map(({ f: e, word: a, head: l, said: n }) => /* @__PURE__ */ (0, z.jsxs)(
  bm,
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
function oT(t, e) {
  let { ui: a } = e, { now: l } = t;
  if (!a.shown) return null;
  let n = l.waits.find((i) => i.decision === a.shown), u = !n && Es?.shown === a.shown && l.waits.find((i) => i.kind === "work" && i.task === Es.task);
  if (u) {
    let i = Es.shown;
    return queueMicrotask(() => {
      a.shown === i && location.replace(`#now/${u.decision}`);
    }), null;
  }
  return n?.kind === "work" && (Es = { shown: a.shown, task: n.task }), !n && a.answering !== a.shown && queueMicrotask(() => {
    a.shown && !t.now.waits.some((i) => i.decision === a.shown) && /^#now\//.test(location.hash) && location.replace("#now");
  }), n || null;
}
function cT(t, e, a) {
  zs.id !== a.decision && (zs = { id: a.decision, at: Date.now() }, setTimeout(t.draw, j0));
  let l = Date.now() - zs.at < j0 ? "settling" : void 0, n = t.kept.projects.get(a.project)?.name || "", [u, i] = dl(() => Os.card(a, { ...e.forPanel(), pinned: ks, found: (s) => iT(s) })), o = ml() && F0(t, e), c = o && o.props.children ? o : null;
  return /* @__PURE__ */ (0, z.jsxs)(me, { title: [n, a.title].filter(Boolean).join(", "), onClose: () => {
    location.hash = "#now";
  }, foot: /* @__PURE__ */ (0, z.jsx)("div", { className: l, children: i }), children: [
    c,
    /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: u }),
    a.kind === "merge" && a.task && /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: st.merging(a.task), "data-f": "mergesteps", children: "Read its steps" })
  ] }, a.decision);
}
function I0({ context: t, view: e }) {
  let { now: a, kept: l, down: n } = t, { ui: u } = e, i = [...l.projects.values()], o = st.needs(a, i), c = oT(t, e);
  c || (zs = { id: "", at: 0 });
  for (let f of a.projects) f.fixes || $0(`next:fixes:${f.project}`, []);
  let s = st.held(a);
  return /* @__PURE__ */ (0, z.jsxs)(Ke, { name: "now", side: he, bar: ja, kind: "now", usual: "half", opened: c && cT(t, e, c), head: /* @__PURE__ */ (0, z.jsx)("h1", { children: "Now" }), children: [
    n && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.refused || "ae isn't running. This is how it was." }),
    /* @__PURE__ */ (0, z.jsx)(uT, { context: t, view: e }),
    !n && s && /* @__PURE__ */ (0, z.jsx)("p", { className: "held", role: "status", children: s }),
    u.problem && u.problem !== u.refused && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", children: u.problem }),
    u.hint && !u.shown && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.hint }),
    u.open.has("since") && /* @__PURE__ */ (0, z.jsx)("div", { className: "since-list", children: st.doneBy(a).map((f) => /* @__PURE__ */ (0, z.jsxs)("section", { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: f.name }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: f.done.map((p) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)(J0, { context: t, one: p, f: `pop:${p.task}` }) }, p.task)) })
    ] }, f.name)) }),
    o.length > 0 && /* @__PURE__ */ (0, z.jsx)(Te, { title: "Waits for you", children: o.map((f) => f.type === "wait" ? /* @__PURE__ */ (0, z.jsx)(aT, { view: e, row: f }, f.wait.decision) : /* @__PURE__ */ (0, z.jsx)(W0, { context: t, row: f }, f.flight.task)) }),
    st.rows(a, i).map((f) => /* @__PURE__ */ (0, z.jsx)(Te, { title: f.name, children: f.rows.map((p) => /* @__PURE__ */ (0, z.jsx)(nT, { context: t, view: e, group: f, row: p }, `${p.type}:${p.stream?.id || p.flight?.task || p.conversation || ""}`)) }, f.project)),
    l.projects.size ? !a.projects.length && !a.waits.length && !a.planned.length && /* @__PURE__ */ (0, z.jsx)("p", { className: "muted", children: "Nothing is under way." }) : /* @__PURE__ */ (0, z.jsxs)("div", { className: "empty", children: [
      /* @__PURE__ */ (0, z.jsx)("h2", { children: "A project is where work begins." }),
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": "firstproject", onClick: t.newProject, children: "New project" })
    ] })
  ] });
}

// screens/chat.jsx
var He = k(U(), 1), Nm = (t, e = "ae-look") => /* @__PURE__ */ (0, He.jsx)("div", { className: e, children: t });
function P0({ view: t }) {
  let { beside: e } = t, a = e && (e.answering ? /* @__PURE__ */ (0, He.jsx)(me, { title: "To answer", actions: e.answering.shut, foot: e.answering.foot, children: e.answering.read }, "answering") : /* @__PURE__ */ (0, He.jsx)("aside", { className: "pane", children: /* @__PURE__ */ (0, He.jsx)("div", { className: "ae-look hosted", children: /* @__PURE__ */ (0, He.jsx)("div", { className: e.className, children: e.nodes }) }) }, e.key));
  return /* @__PURE__ */ (0, He.jsx)(
    so,
    {
      name: t.name,
      side: he,
      title: t.title,
      from: t.from,
      tabs: t.tabs,
      actions: t.actions,
      onBack: t.onBack,
      banner: Nm(t.banner),
      top: /* @__PURE__ */ (0, He.jsxs)(He.Fragment, { children: [
        Nm(t.top),
        t.pictured && Nm(t.pictured, "ae-look pictured")
      ] }),
      below: /* @__PURE__ */ (0, He.jsxs)(He.Fragment, { children: [
        t.asks,
        t.box && /* @__PURE__ */ (0, He.jsx)("div", { className: "below-box", children: t.box })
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

// screens/chats.jsx
var kt = k(U(), 1), t1 = ({ f: t, name: e, tail: a, needs: l, href: n, make: u }) => /* @__PURE__ */ (0, kt.jsx)(
  hl,
  {
    f: t,
    href: n || void 0,
    onPress: u,
    needs: l,
    mark: l && /* @__PURE__ */ (0, kt.jsxs)(kt.Fragment, { children: [
      /* @__PURE__ */ (0, kt.jsx)(we, {}),
      /* @__PURE__ */ (0, kt.jsx)("span", { className: "unseen", children: "waits for you" })
    ] }),
    name: e,
    why: "",
    num: a || void 0
  },
  t
);
function e1({ context: t, view: e }) {
  let { projects: a, finished: l } = e.list(), n = dl(() => e.form()), u = e.isOpen();
  return /* @__PURE__ */ (0, kt.jsxs)(Ke, { name: "chats", side: he, bar: ja, head: /* @__PURE__ */ (0, kt.jsx)("h1", { children: "Chats" }), banner: sa(t), children: [
    a.map(({ p: i, rows: o }) => /* @__PURE__ */ (0, kt.jsxs)(
      Te,
      {
        title: /* @__PURE__ */ (0, kt.jsxs)(kt.Fragment, { children: [
          /* @__PURE__ */ (0, kt.jsx)("a", { className: "link", "data-f": `name:${i.id}`, href: e.planAt(i.id), children: i.name }),
          e.needs(i.id) && /* @__PURE__ */ (0, kt.jsx)(we, {})
        ] }),
        acts: /* @__PURE__ */ (0, kt.jsx)("button", { type: "button", className: "icon-btn", "data-f": `menu:${i.id}`, "aria-label": `${i.name} menu`, onClick: () => e.menu(i.id), children: "\u2026" }),
        children: [
          o.map(t1),
          e.healthAt(i.id) && /* @__PURE__ */ (0, kt.jsx)(hl, { f: `sidehealth:${i.id}`, href: e.healthAt(i.id), name: "Health", why: "", num: "slow tests" })
        ]
      },
      i.id
    )),
    /* @__PURE__ */ (0, kt.jsx)("div", { className: "ae-look", children: n && /* @__PURE__ */ (0, kt.jsx)("div", { children: n }) }),
    l.length > 0 && /* @__PURE__ */ (0, kt.jsxs)(kt.Fragment, { children: [
      /* @__PURE__ */ (0, kt.jsx)("button", { type: "button", className: "link muted", "data-f": "finished", "aria-expanded": u, onClick: e.toggle, children: `Finished, ${l.length}` }),
      u && /* @__PURE__ */ (0, kt.jsx)(Te, { children: l.map(t1) })
    ] }),
    /* @__PURE__ */ (0, kt.jsx)(Te, { children: /* @__PURE__ */ (0, kt.jsx)(hl, { f: "settings", href: "#settings", name: "Settings", why: "", num: e.trouble() || void 0 }) })
  ] });
}

// screens/decided.jsx
import * as Tm from "../../api.js";
import { draft as sT, drafts as fT } from "../../kit.js";
import * as vl from "../now-rules.js";
var F = k(U(), 1), en = { kept: 0, undone: 0 }, Zu = [], pl = null, ho = "", po = "#decided", wm = (t) => `${po}/${encodeURIComponent(t)}`;
function a1() {
  en.kept = en.undone = Zu.length = 0, pl = null, ho = "";
}
function l1({ context: t, at: e }) {
  let { now: a, kept: l } = t, n = t.down, u = a?.decided || [], i = u.find((r) => r.id === e.id);
  i?.id === ho && (ho = ""), i && pl?.id !== i.id && (pl = { id: i.id, since: Date.now() }), e.id && e.id !== ho && a && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((r) => r.id === e.id) && location.hash === wm(e.id) && Ya(t, po);
  });
  let o = () => !n && (!pl || vl.settled(pl.since, Date.now())), c = (r) => {
    r.repeat && (r.key === "Enter" || r.key === " ") && r.preventDefault();
  }, s = (r) => () => {
    o() && (pl && (pl.since = Date.now()), t.tell(r));
  }, f = (r) => tn(t, po, wm(r)), p = (r, v) => s(async () => {
    let y = u.map((M) => M.id), C = y.indexOf(r[0].id);
    for (let M of r)
      await Tm.post("look_over", { decided: M.id, how: v }), en[v] += 1, v === "kept" && Zu.push(M.id);
    if (!e.id || location.hash !== wm(e.id)) return;
    let x = new Set(r.map((M) => M.id)), O = [...y.slice(C + 1), ...y.slice(0, C)].find((M) => !x.has(M));
    O ? f(O) : Ya(t, po);
  }), d = s(async () => {
    let r = Zu[Zu.length - 1];
    await Tm.post("look_over", { decided: r, how: "again" }), Zu.pop(), en.kept -= 1, ho = r, f(r);
  }), h = (r, v, y, C) => /* @__PURE__ */ (0, F.jsx)(_, { "data-f": r, variant: v, disabled: n, onKeyDown: c, onClick: C, children: y }), b = Zu.length > 0 && /* @__PURE__ */ (0, F.jsx)(yt, { "data-f": "oneBack", disabled: n, onKeyDown: c, onClick: d, children: "Back to the one before" }), T = u.filter((r) => !r.undoing), R = en.kept + en.undone, m = null;
  if (i) {
    let r = vl.preview(a, i), v = l.projects.get(i.project)?.name || "", y = i.chat ? /* @__PURE__ */ (0, F.jsx)("a", { className: "btn", href: vl.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => sT(i.chat, vl.aboutDecided(i.what, fT[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      o() && (pl && (pl.since = Date.now()), t.start(i.project, a.opens[i.stream] ? i.stream : void 0, { words: vl.aboutDecided(i.what) }));
    });
    m = /* @__PURE__ */ (0, F.jsxs)(
      me,
      {
        title: i.what,
        onClose: () => Ya(t, po),
        foot: /* @__PURE__ */ (0, F.jsxs)("div", { className: "acts", children: [
          h(`keep:${i.id}`, "needs", "Keep", p([i], "kept")),
          i.undo && h(`undo:${i.id}`, void 0, "Undo", p([i], "undone")),
          y
        ] }),
        children: [
          t.hinted && /* @__PURE__ */ (0, F.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
          /* @__PURE__ */ (0, F.jsx)("p", { className: "muted", children: v }),
          /* @__PURE__ */ (0, F.jsx)("h3", { className: "lp-what", children: i.what }),
          /* @__PURE__ */ (0, F.jsxs)("dl", { className: "pairs", children: [
            /* @__PURE__ */ (0, F.jsx)("dt", { children: "Why" }),
            /* @__PURE__ */ (0, F.jsx)("dd", { children: i.why }),
            /* @__PURE__ */ (0, F.jsx)("dt", { children: "What it changed" }),
            /* @__PURE__ */ (0, F.jsx)("dd", { children: i.changed || "ae didn't note this." }),
            /* @__PURE__ */ (0, F.jsx)("dt", { children: "To undo it" }),
            /* @__PURE__ */ (0, F.jsx)("dd", { children: i.back })
          ] }),
          r && /* @__PURE__ */ (0, F.jsxs)("div", { className: "report", children: [
            /* @__PURE__ */ (0, F.jsx)("p", { className: "muted", children: `Next in ${r.title}` }),
            /* @__PURE__ */ (0, F.jsx)("ol", { children: r.tickets.map((C, x) => /* @__PURE__ */ (0, F.jsxs)("li", { className: C.added ? "added" : void 0, children: [
              C.title,
              C.added && /* @__PURE__ */ (0, F.jsx)("em", { children: "added" })
            ] }, x)) })
          ] }),
          i.undoing && /* @__PURE__ */ (0, F.jsx)("p", { children: `Undo didn't finish, so work on this ticket waits. ${i.undo ? "Press Undo again, or Keep." : "Keep lets it go on."}` }),
          /* @__PURE__ */ (0, F.jsx)("p", { className: "muted", children: i.undo ? "Nothing is deleted: a dropped ticket keeps its text." : "ae can't undo this one safely by itself. Talk about it to change it." })
        ]
      },
      i.id
    );
  }
  return /* @__PURE__ */ (0, F.jsxs)(
    Ke,
    {
      name: "decided",
      side: he,
      bar: ja,
      kind: "decided",
      usual: "half",
      banner: sa(t),
      opened: m,
      head: /* @__PURE__ */ (0, F.jsxs)(F.Fragment, { children: [
        /* @__PURE__ */ (0, F.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, F.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(ml() && i) && /* @__PURE__ */ (0, F.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, F.jsx)(Te, { title: `${u.length} left`, children: u.map((r) => /* @__PURE__ */ (0, F.jsx)(Ue, { id: r.id, name: r.what, why: l.projects.get(r.project)?.name || "", tone: "muted", "data-f": `decided:${r.id}`, current: r.id === e.id, onOpen: () => f(r.id) }, r.id)) }) : a && /* @__PURE__ */ (0, F.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, F.jsx)("h2", { children: R ? "That was all of it" : "Nothing to look over" }),
          R > 0 && /* @__PURE__ */ (0, F.jsx)("p", { children: `${en.kept} kept, ${en.undone} undone.` }),
          /* @__PURE__ */ (0, F.jsx)("a", { className: "btn", href: "#now", "data-f": "home", children: "Back to Now" })
        ] }),
        /* @__PURE__ */ (0, F.jsxs)("p", { className: "lp-under", children: [
          T.length > 1 && /* @__PURE__ */ (0, F.jsx)(yt, { "data-f": "keepAll", disabled: n, onKeyDown: c, onClick: p(T, "kept"), children: `Keep all ${T.length}` }),
          b
        ] })
      ]
    }
  );
}

// screens/health.jsx
var As = k(qt(), 1);
import { about as dT, facts as mT, hundredths as u1, limitOf as hT, PARTS as _s, roughly as Em, SAYS as i1, sizeOf as pT, WRONG_LIMIT as n1 } from "../../health-rules.js";
import * as Y from "../health.js";
import { say as vT } from "../../kit.js";
import { many as Gn } from "../../rules.js";
var S = k(U(), 1), zm = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, Om = (t, e) => `#health/${encodeURIComponent(t)}${e ? `/${e}` : ""}`, an = (t) => /* @__PURE__ */ (0, S.jsx)("p", { className: "muted", children: t }), Cs = (t) => /* @__PURE__ */ (0, S.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, S.jsx)(cl, {}),
  " ",
  t
] });
function gT({ all: t }, e) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, S.jsx)(sl, {}) } : t.says?.length ? { why: i1[t.says[0].what](t.says[0], t, Y.took)[0], mark: /* @__PURE__ */ (0, S.jsx)(sl, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${Y.took(t.middle)} in the middle of the last ${Gn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: e ? "ae isn't running." : "Working it out.", mark: e ? null : /* @__PURE__ */ (0, S.jsx)(cl, {}) };
}
function yT({ all: t }) {
  let e = t && !t.wrong ? Object.values(t.share).reduce((l, n) => l + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !e) return { why: "Nothing merged here yet" };
  let a = u1(_s.map(([l]) => t.share[l]), e);
  return { why: _s.map(([, l], n) => [l, a[n]]).sort((l, n) => n[1] - l[1]).slice(0, 2).map(([l, n]) => `${l} ${n}%`).join(", ") };
}
function bT({ trees: t, clearing: e }) {
  if (e) return { why: `Clearing ${Gn(e, "worktree")}.`, mark: /* @__PURE__ */ (0, S.jsx)(cl, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, S.jsx)(sl, {}) };
  let a = t.worktrees.filter((l) => !l.why).length;
  return { why: t.worktrees.length ? `${Gn(t.worktrees.length, "worktree")}, ${a} can go` : "None" };
}
var ST = { tests: gT, time: yT, trees: bT }, $u = 320, Ku = 56, Yn = 5;
function NT({ runs: t, limit: e }) {
  let a = t.map((o) => o.seconds), l = Math.max(...a, e || 0) || 1, n = ($u - 2 * Yn) / Math.max(1, t.length - 1), u = (o) => (Yn + (t.length > 1 ? o * n : $u - 2 * Yn)).toFixed(1), i = (o) => (Ku - Yn - o / l * (Ku - 2 * Yn)).toFixed(1);
  return /* @__PURE__ */ (0, S.jsxs)("svg", { className: "spark", viewBox: `0 0 ${$u} ${Ku}`, role: "img", "aria-label": `${Gn(t.length, "run")}, from ${Y.took(Math.min(...a))} to ${Y.took(Math.max(...a))}. The last took ${Y.took(a.at(-1))}.`, children: [
    /* @__PURE__ */ (0, S.jsx)("line", { className: "floor", x1: "0", x2: $u, y1: Ku - Yn, y2: Ku - Yn }),
    e > 0 && /* @__PURE__ */ (0, S.jsx)("line", { className: "limit", x1: "0", x2: $u, y1: i(e), y2: i(e) }),
    /* @__PURE__ */ (0, S.jsx)("polyline", { points: a.map((o, c) => `${u(c)},${i(o)}`).join(" ") }),
    /* @__PURE__ */ (0, S.jsx)("circle", { cx: u(t.length - 1), cy: i(a.at(-1)), r: "4" }),
    a.map((o, c) => /* @__PURE__ */ (0, S.jsx)("rect", { className: "hit", x: (u(c) - n / 2).toFixed(1), y: "0", width: Math.min(n, $u).toFixed(1), height: Ku, children: /* @__PURE__ */ (0, S.jsx)("title", { children: `${Y.took(o)}, run ${c + 1} of ${t.length}` }) }, c))
  ] });
}
function wT({ context: t, project: e, limit: a, typed: l }) {
  let n = l ?? (a || "");
  return /* @__PURE__ */ (0, S.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = hT(String(n).trim());
    i ? Y.setLimit(e, i) : (Y.ui.limitWrong = e, vT(n1), t.draw());
  }, children: [
    /* @__PURE__ */ (0, S.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, S.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      Y.type(e, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, S.jsx)(_, { type: "submit", disabled: t.down, children: a ? "Change it" : "Set it" }),
    a > 0 && /* @__PURE__ */ (0, S.jsx)(_, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => Y.setLimit(e, 0), children: "No limit" }),
    Y.ui.limitWrong === e && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: n1 })
  ] });
}
function TT({ context: t, project: e, all: a, typed: l }) {
  let { runs: n, limit: u } = a, i = n.map((c) => c.seconds), o = Y.ui.shownRuns === e;
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    a.says?.length > 0 && /* @__PURE__ */ (0, S.jsxs)("div", { className: "lp-says", children: [
      a.says.map((c) => {
        let [s, f] = i1[c.what](c, a, Y.took);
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
        ` is the middle of the last ${Gn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(a.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, S.jsx)(NT, { runs: n, limit: u }),
      an(`First ${Y.took(i[0])}, last ${Y.took(i.at(-1))}, fastest ${Y.took(Math.min(...i))}, slowest ${Y.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${Y.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, S.jsxs)("div", { children: [
        /* @__PURE__ */ (0, S.jsxs)(yt, { muted: !0, "data-f": "eachrun", "aria-expanded": o, onClick: () => {
          Y.ui.shownRuns = o ? "" : e, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, S.jsx)(Re, {})
        ] }),
        o && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
          an("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, S.jsx)("ul", { className: "runs", children: [...i].reverse().map((c, s) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
            /* @__PURE__ */ (0, S.jsx)("span", { children: s ? `${s + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, S.jsx)("span", { children: Y.took(c) })
          ] }, s)) })
        ] })
      ] })
    ] }) : an("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, S.jsx)(wT, { context: t, project: e, limit: u, typed: l })
  ] });
}
function ET({ all: { share: t, pieces: e } }) {
  let a = Object.values(t).reduce((n, u) => n + u, 0);
  if (!e || !a) return an("Nothing was merged here yet that ae kept all the times of.");
  let l = u1(_s.map(([n]) => t[n]), a);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("p", { children: e > 1 ? `The last ${e} merged pieces of work, from proposed to merged. They took ${Em(a / e)} on average.` : `The one merged piece of work, from proposed to merged. It took ${Em(a)}.` }),
    /* @__PURE__ */ (0, S.jsx)("ul", { className: "shares", children: _s.map(([n, u], i) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
      /* @__PURE__ */ (0, S.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, S.jsx)("i", { style: { width: `${t[n] / a * 100}%` } }) }),
      /* @__PURE__ */ (0, S.jsx)("span", { children: `${l[i]}%` }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "muted", children: Em(t[n] / e) })
    ] }, n)) }),
    an("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function zT({ context: t, project: e, one: a, on: l, looking: n }) {
  let u = /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("small", { children: mT(a) }),
    /* @__PURE__ */ (0, S.jsx)("small", { id: `about-${a.id}`, children: a.why || dT(a) })
  ] });
  return a.why ? /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)("b", { children: a.name }),
    u
  ] }) : /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)(
      ia,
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
function OT({ context: t, project: e, going: a }) {
  let l = a.length === 1, n = a.filter((o) => o.branch_goes), u = a.some((o) => o.origin_goes), i = n.length ? ` ${l ? "Its branch goes" : n.length < a.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, S.jsxs)(ca, { label: "Delete them?", children: [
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
function kT({ context: t, project: e, trees: a, looking: l, clearing: n, came: u, ticked: i }) {
  let o = u && /* @__PURE__ */ (0, S.jsx)("ul", { className: "bullets", children: u.map((m) => /* @__PURE__ */ (0, S.jsx)("li", { children: m }, m)) });
  if (n) return Cs(`Clearing ${Gn(n, "worktree")}. ae looks at each again first.`);
  if (!a) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    Cs("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let c = l ? Cs("Looking again.") : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(yt, { "data-f": "treesagain", disabled: t.down, onClick: () => Y.lookAgain(e), children: "Look again" }) });
  if (a.wrong) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: `They couldn't be looked at. ${a.wrong}` }),
    c
  ] });
  let { worktrees: s, problems: f } = a, p = s.filter((m) => !m.why), d = s.filter((m) => m.why), h = s.reduce((m, r) => m + r.size, 0), b = s.every((m) => m.whole), T = p.filter((m) => i.has(m.id)), R = (m) => /* @__PURE__ */ (0, S.jsx)(zT, { context: t, project: e, one: m, on: i, looking: l }, m.id);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: s.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: Gn(s.length, "worktree") }),
      `, ${pT(h, b)}${b || h >= 1e6 ? " together" : ""}. ${p.length ? `${p.length} can go.` : "None can go now."}`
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
      Y.ui.sure === e && T.length ? /* @__PURE__ */ (0, S.jsx)(OT, { context: t, project: e, going: T }) : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(_, { "data-f": "cleartrees", disabled: t.down || !T.length || l, onClick: () => {
        Y.ui.sure = e, t.draw(), Y.focus("nevermind");
      }, children: T.length ? `Clear the ${T.length} ticked` : "Nothing is ticked" }) }),
      an("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    d.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: d.map(R) })
    ] })
  ] });
}
function o1({ context: t, at: e, back: a }) {
  let l = t.kept.projects.get(e.project), n = [...t.kept.projects.values()].filter((f) => Y.withRepo(f) || f.id === e.project), u = l && zm[e.open] ? e.open : "";
  l && queueMicrotask(() => Y.wanted(e.project, !0));
  let i = () => Ya(t, Om(e.project));
  u !== "trees" && (Y.ui.sure = "");
  let o = (0, As.useRef)(null);
  (0, As.useEffect)(() => {
    if (!l) return;
    let f = o.current;
    o.current = { project: e.project, part: u }, !u && !f?.part && f?.project !== e.project && document.querySelector(`#screens [data-row="${e.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [e.project, u, !!l]);
  let c = u && Y.of(e.project), s = null;
  if (u) {
    let { all: f } = c, p = u === "trees" ? /* @__PURE__ */ (0, S.jsx)(kT, { context: t, project: e.project, ...c }) : t.down && (!f || f.wrong) ? an("ae isn't running.") : f ? f.wrong ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("p", { children: `It couldn't be worked out. ${f.wrong}` }),
      /* @__PURE__ */ (0, S.jsx)(_, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => Y.again(e.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, S.jsx)(TT, { context: t, project: e.project, all: f, typed: c.typed }) : /* @__PURE__ */ (0, S.jsx)(ET, { all: f }) : Cs("Working it out.");
    s = /* @__PURE__ */ (0, S.jsxs)(me, { title: zm[u], aside: l.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      p
    ] }, `${e.project}/${u}`);
  }
  return /* @__PURE__ */ (0, S.jsxs)(
    Ke,
    {
      name: "health",
      side: he,
      bar: ja,
      kind: "health",
      usual: "half",
      banner: sa(t),
      opened: s,
      head: /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
        /* @__PURE__ */ (0, S.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, S.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !l && t.ready && an("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((f) => {
          let p = Y.of(f.id);
          return /* @__PURE__ */ (0, S.jsx)(Te, { title: f.name, children: Object.entries(zm).map(([d, h]) => {
            let b = ST[d](p, t.down);
            return /* @__PURE__ */ (0, S.jsx)(
              Ue,
              {
                id: `${f.id}/${d}`,
                name: h,
                why: b.why,
                tone: b.tone || "muted",
                mark: b.mark,
                "data-f": `health:${f.id}:${d}`,
                current: f.id === e.project && d === u,
                onOpen: () => tn(t, Om(e.project), Om(f.id, d))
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
import * as f1 from "../../api.js";
import { draft as ba, drafts as pe, say as r1 } from "../../kit.js";
import { route as CT } from "../chat-rules.js";
import { talk as _T } from "../now-rules.js";
var Z = k(U(), 1), go = "new", Ds = "new:where", vo = "new:tries", Ju = "new:for", km = "new:mode", nn = {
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
}, AT = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], ya = !1, ln = "", yo = !1, un = "", bo = "", Cm = !1;
async function d1(t, e, a, l, n) {
  ya = !0, t.draw();
  let u = JSON.stringify(l), i = pe[vo]?.[u] || crypto.randomUUID();
  ba(vo, { ...pe[vo], [u]: i });
  let o, c = await t.tell(async () => {
    o = await f1.post(e, { ...a, once: i }), t.merge({ conversations: [o] });
  });
  if (ya = !1, c) {
    let { [u]: s, ...f } = pe[vo] || {};
    ba(vo, Object.keys(f).length ? f : ""), n();
  }
  t.draw(), c && CT(location.hash).view === "new" && (location.hash = _T(o.id));
}
var m1 = (t) => t.kept.projects.has(pe[Ds]) ? pe[Ds] : [...t.kept.projects.keys()][0] || "";
async function c1(t) {
  let e = String(pe[go] || "").trim(), a = m1(t);
  if (!(ya || !a)) {
    if (bo = "words", yo = !e, yo) {
      t.draw(), r1("There's nothing in it yet."), _m();
      return;
    }
    ba(Ds, a), await d1(t, "start_chat", { project: a, words: e }, [a, e], () => ba(go, ""));
  }
}
async function s1(t, e) {
  let a = String(pe[nn[e].words] || "").trim() || nn[e].otherwise || "", l = t.kept.projects.has(pe[Ju]) ? pe[Ju] : "", n = e === "bug" && pe[km] || "prove";
  if (!ya) {
    if (bo = e, un = !l && "Choose a project." || !a && nn[e].none || "", un) {
      t.draw(), r1(un), document.getElementById(`new-${l ? "what" : "project"}-${e}`)?.focus();
      return;
    }
    await d1(t, "start_flow", { project: l, kind: e, words: a, mode: n }, e === "bug" ? [e, n, l, a] : [e, l, a], () => {
      ba(nn[e].words, ""), ba(Ju, ""), ln = "";
    });
  }
}
function DT({ context: t, kind: e, told: a }) {
  let l = nn[e], n = pe[km] || "prove", u = t.kept.projects.has(pe[Ju]) ? pe[Ju] : "", i = (o, c, s) => /* @__PURE__ */ (0, Z.jsx)(ia, { radio: !0, name: "new-mode", value: o, hint: s, checked: n === o, disabled: ya, onChange: () => {
    ba(km, o), t.draw();
  }, children: c });
  return /* @__PURE__ */ (0, Z.jsxs)("form", { className: "setup", onSubmit: (o) => {
    o.preventDefault(), s1(t, e);
  }, children: [
    /* @__PURE__ */ (0, Z.jsx)("label", { htmlFor: `new-project-${e}`, children: "Project" }),
    /* @__PURE__ */ (0, Z.jsxs)("select", { className: "field", id: `new-project-${e}`, value: u, disabled: ya, onChange: (o) => {
      ba(Ju, o.target.value), un = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, Z.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((o) => /* @__PURE__ */ (0, Z.jsx)("option", { value: o.id, children: o.name }, o.id))
    ] }),
    /* @__PURE__ */ (0, Z.jsx)("label", { htmlFor: `new-what-${e}`, children: l.ask }),
    /* @__PURE__ */ (0, Z.jsx)(
      oo,
      {
        rows: 2,
        id: `new-what-${e}`,
        placeholder: l.hint,
        value: pe[l.words] || "",
        readOnly: ya,
        onChange: (o) => {
          ba(l.words, o), un = "", t.draw();
        },
        onKeyDown: (o) => {
          o.key !== "Enter" || o.shiftKey || o.nativeEvent?.isComposing || ml() || (o.preventDefault(), o.repeat || s1(t, e));
        }
      }
    ),
    e === "bug" && /* @__PURE__ */ (0, Z.jsxs)("fieldset", { children: [
      /* @__PURE__ */ (0, Z.jsx)("legend", { children: "When it's fixed" }),
      i("prove", "Prove it to me", "You see what was wrong, and try the fix before it merges."),
      i("merge", "Merge it", "It merges once review and tests pass.")
    ] }),
    /* @__PURE__ */ (0, Z.jsx)("p", { className: "muted", children: `Steps: ${l.steps}.` }),
    a && /* @__PURE__ */ (0, Z.jsx)("p", { className: "trouble", role: "alert", children: a }),
    /* @__PURE__ */ (0, Z.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, Z.jsx)(_, { type: "submit", variant: "go", "aria-disabled": ya, children: "Start" }) })
  ] });
}
function h1({ context: t, back: e }) {
  let a = [...t.kept.projects.values()], l = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!ln && bo === ln, u = yo && "There's nothing in it yet." || (n ? "" : l), i = /* @__PURE__ */ (0, Z.jsx)(me, { title: "Flows", children: AT.map(([o, c]) => /* @__PURE__ */ (0, Z.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, Z.jsx)("h2", { children: o }),
    /* @__PURE__ */ (0, Z.jsx)("div", { children: c.length ? c.map(([s, f, p]) => /* @__PURE__ */ (0, Z.jsxs)("div", { children: [
      /* @__PURE__ */ (0, Z.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${s}`,
          disabled: !(s in nn) || !a.length,
          "aria-expanded": s in nn ? ln === s : void 0,
          onClick: () => {
            ln = ln === s ? "" : s, un = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, Z.jsxs)("b", { children: [
              f,
              !(s in nn) && /* @__PURE__ */ (0, Z.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, Z.jsx)("span", { children: p })
          ]
        }
      ),
      ln === s && /* @__PURE__ */ (0, Z.jsx)(DT, { context: t, kind: s, told: bo === s ? un || (n ? l : "") : "" })
    ] }, s)) : /* @__PURE__ */ (0, Z.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, o)) });
  return /* @__PURE__ */ (0, Z.jsxs)(
    so,
    {
      name: "new",
      side: he,
      title: "New",
      kind: "writeup",
      onBack: e,
      banner: sa(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: Cm,
      onTurn: (o) => {
        Cm = o, t.draw();
      },
      below: ({ size: o }) => /* @__PURE__ */ (0, Z.jsxs)(Z.Fragment, { children: [
        o === "full" && (t.now ? u : l) && /* @__PURE__ */ (0, Z.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : l }),
        t.now && (a.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, Z.jsx)("div", { onSubmit: () => {
            String(pe[go] || "").trim() || c1(t);
          }, children: /* @__PURE__ */ (0, Z.jsx)(
            am,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: pe[go] || "",
              disabled: ya,
              onChange: (c) => {
                ya || (ba(go, c), yo = !1, t.draw());
              },
              onSend: () => c1(t),
              to: /* @__PURE__ */ (0, Z.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: m1(t), disabled: ya, onChange: (c) => {
                ba(Ds, c.target.value), t.draw();
              }, children: a.map((c) => /* @__PURE__ */ (0, Z.jsx)("option", { value: c.id, children: c.name }, c.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, Z.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, Z.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, Z.jsx)(_, { onClick: () => t.newProject(), children: "New project" })
        ] }))
      ] }),
      children: [
        /* @__PURE__ */ (0, Z.jsx)("h1", { className: "headline", children: "What do you want done?" }),
        !t.now && /* @__PURE__ */ (0, Z.jsx)("p", { className: "trouble", children: l }),
        /* @__PURE__ */ (0, Z.jsx)("p", { className: "muted", children: "Say it in your own words below, or pick a flow." }),
        /* @__PURE__ */ (0, Z.jsx)("p", { className: "muted", children: "Whatever you choose, anything touching data, money or sign-in still asks you first." }),
        u && /* @__PURE__ */ (0, Z.jsx)("p", { className: "trouble", role: "alert", children: u })
      ]
    }
  );
}
function p1() {
  ln = "", yo = !1, Cm = !1, un = bo = "";
}
var _m = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var q1 = k(qt(), 1);
import { talk as IT } from "../lead-chat.js";
import * as fn from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as GT } from "../design.js";
import { clock as QT } from "../../kit.js";
import { talk as z1 } from "../lead-chat.js";
import { talk as O1 } from "../now-rules.js";
import * as Bt from "../live-rules.js";

// screens/plan/store.js
var Hm = {};
mb(Hm, {
  address: () => Wu,
  answer: () => xt,
  ctx: () => Vt,
  draw: () => K,
  everyList: () => No,
  forget: () => Mm,
  jot: () => Rm,
  jotted: () => Um,
  listOf: () => Pu,
  move: () => Ct,
  on: () => Je,
  pause: () => Fu,
  pick: () => Bs,
  send: () => bt,
  show: () => Bm,
  shut: () => gl,
  stale: () => cn,
  step: () => wo,
  targets: () => Ga,
  toggle: () => Qn,
  ui: () => E,
  where: () => Iu
});
import * as on from "../../api.js";
import { say as BT } from "../../kit.js";
var RT = 3e4, UT = 3e3, Sa = /* @__PURE__ */ new Map(), Dm = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = Dm(), Ms = /* @__PURE__ */ new Map(), Je = "", Vt = null, Am = !1, So = 0, K = () => Vt.draw(), xt = () => Sa.get(Je)?.answer || null, Wu = (t, e) => `#plan/${encodeURIComponent(t)}${e ? `/${encodeURIComponent(e)}` : ""}`;
async function HT(t) {
  Sa.set(t, { ...Sa.get(t), asked: Date.now() });
  try {
    let e = await on.get("live", { project: t });
    Sa.get(t).asked !== -1 && Sa.set(t, { asked: Date.now(), answer: e });
  } catch (e) {
    e instanceof on.Down || Sa.set(t, { asked: Date.now(), answer: { ...Sa.get(t).answer || { builds: null }, problem: e.message } });
  }
  K();
}
function cn(t) {
  let e = Sa.get(t);
  e && Sa.set(t, { ...e, asked: 0 });
}
function Mm() {
  E = Dm(), Je = "", clearTimeout(So), So = 0;
}
function Bm(t, e, a = "") {
  Vt = t, e !== Je && (E = Dm(), Je = e), a !== E.open && (E.open = a, E.edit = null);
  let l = Sa.get(e);
  !Vt.down && Vt.ready && (!l || Date.now() - l.asked >= RT) && HT(e);
  let n = xt(), u = (i) => i === "looking" || i === "planning";
  !So && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (So = setTimeout(() => {
    So = 0, cn(e), K();
  }, UT));
}
function Qn(t) {
  E.open === t ? gl() : tn(Vt, Wu(Je), Wu(Je, t));
}
var gl = () => Ya(Vt, Wu(Je));
function Rm(t) {
  return Ms.has(t) || Ms.set(t, { title: "", label: "" }), Ms.get(t);
}
var Um = (t) => Ms.set(t, { title: "", label: "" });
async function bt(t, e) {
  if (Am) return !1;
  Am = !0;
  let a = Je, l = !1;
  try {
    let n = await on.post(t, { project: a, ...e });
    Sa.set(a, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? e.to : "" }, l = !0;
  } catch (n) {
    E.receipt = { words: n instanceof on.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? e.press : "" }, cn(a);
  }
  return Am = !1, BT(E.receipt.words), K(), l;
}
async function Ct(t, e, a = {}) {
  await bt("live_move", { tickets: t, to: e, ...a }) && (E.picked.clear(), t.includes(E.open) ? gl() : K());
}
var Fu = async (t, e) => {
  try {
    await on.post(e ? "resume" : "pause", t);
  } catch (a) {
    E.receipt = { words: a.message, bad: !0 };
  }
  cn(Je), K();
}, v1 = () => xt().running || [], No = () => [...v1().map((t) => [t.id, t.tickets]), ...xt().builds.map((t) => [t.id, t.tickets]), ["backlog", xt().backlog]], Ga = () => [...v1(), ...xt().builds], Iu = (t) => No().find(([, e]) => e.some((a) => a.id === t))?.[0], Pu = (t) => No().find(([e]) => e === t)?.[1] || [];
function wo(t, e) {
  let a = Iu(t), l = Pu(a), n = l.findIndex((o) => o.id === t), u = n + e;
  if (u < 0 || u >= l.length) return;
  let i = l[e < 0 ? u : u + 1]?.id;
  Ct([t], a, i ? { before: i } : {});
}
function Bs(t, e) {
  e ? E.picked.add(t) : E.picked.delete(t), K();
}

// screens/plan/parts.jsx
var ti = k(U(), 1);
function sn(t, e, a, l) {
  let n = a.filter(Boolean).map(([u, i, o]) => ({ label: u, "data-f": o, run: () => {
    i(), K();
  } }));
  return l ? /* @__PURE__ */ (0, ti.jsxs)(jn, { label: e, items: n, className: "btn", "data-f": t, children: [
    l,
    /* @__PURE__ */ (0, ti.jsx)(Re, {})
  ] }) : /* @__PURE__ */ (0, ti.jsx)(jn, { label: e, items: n, "data-f": t });
}
var Qa = ({ into: t, name: e, f: a, rows: l, onWords: n, ...u }) => /* @__PURE__ */ (0, ti.jsx)(oo, { rows: l, "data-f": a, value: t[e], onChange: (i) => {
  t[e] = i, n ? n() : K();
}, ...u }), xm = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as yl from "../live-rules.js";
var q = k(U(), 1), xT = (t) => (e) => {
  e.dataTransfer.setData("text/plain", `ticket:${t}`), e.dataTransfer.effectAllowed = "move";
}, Lm = (t) => {
  let [e, a] = String(t.dataTransfer.getData("text/plain")).split(":");
  return e === "ticket" ? a : "";
}, g1 = (t) => t?.querySelectorAll(".grip").forEach((e) => e.setAttribute("draggable", "true")), qm = (t, e) => t.currentTarget.parentNode.classList[e ? "add" : "remove"]("drop-here"), y1 = (t) => ({ picked: E.picked.has(t.id), onPick: (e) => Bs(t.id, e), pickLabel: `Select ${t.title}` });
function b1({ t, list: e }) {
  let a = e === "backlog" ? null : xt().builds.find((u) => u.id === e), l = [...Ga().map((u) => [u.name, () => Ct([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => Ct([t.id], "new"), `add:${t.id}:new`]], n = !a && !E.selecting && !t.minutes && (Ga().length ? sn(`add:${t.id}`, `Add ${t.title} to a build`, l, "Add to\u2026") : /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `start:${t.id}`, onClick: () => Ct([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, q.jsx)(
    Ue,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, q.jsx)(La, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [yl.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? yl.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && y1(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? Bs(t.id, !E.picked.has(t.id)) : Qn(t.id);
      },
      draggable: !0,
      onDragStart: xT(t.id),
      onDragOver: (u) => {
        u.preventDefault(), qm(u, !0);
      },
      onDragLeave: (u) => qm(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), qm(u, !1);
        let i = Lm(u);
        i && i !== t.id && Ct([i], e, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), wo(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var qT = { merged: /* @__PURE__ */ (0, q.jsx)(La, { state: "done" }), building: /* @__PURE__ */ (0, q.jsx)(cl, {}), held: /* @__PURE__ */ (0, q.jsx)(sl, {}) };
function S1({ t, b: e }) {
  return /* @__PURE__ */ (0, q.jsx)(
    Ue,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, q.jsx)(La, { state: "paused" }) : qT[t.state] || /* @__PURE__ */ (0, q.jsx)(La, { state: "todo" }),
      why: [yl.state(t, e), yl.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && Qn(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && y1(t),
      current: E.open === t.id,
      onOpen: () => Qn(t.id)
    }
  );
}
var N1 = ({ t }) => !t.tried && /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `right:${t.id}`, onClick: () => bt("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `wrong:${t.id}`, onClick: () => bt("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), w1 = (t) => (e, a, l) => () => {
  E.edit = { ticket: t.id, mode: e, name: a, text: l, was: { title: t.title, text: t.text } }, K();
}, T1 = (t) => Object.entries(yl.LABELS).filter(([e]) => e !== t.type).map(([e, a]) => [`Label: ${a}`, () => bt("live_edit", { ticket: t.id, label: e }), `lb:${e}`]);
function LT(t, e, a) {
  let l = Pu(e), n = l.findIndex((f) => f.id === t.id), u = a ? l.slice(n).map((f) => f.id) : [], i = Ga().filter((f) => f.id !== e), o = a && xt().builds.at(-1) === a, c = [
    ...i.map((f) => [f.name, () => Ct([t.id], f.id), `to:${f.id}`]),
    a && o && l.length > 1 && ["A follow-up build", () => Ct([t.id], "new", { after: e }), "tonext"],
    !a && ["A new build", () => Ct([t.id], "new"), "tonew"],
    a && ["Backlog", () => Ct([t.id], "backlog", { top: !0 }), "toback"]
  ], s = w1(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => Ct([t.id], e, { top: !0 }), "top"],
      n > 0 && ["Move up", () => wo(t.id, -1), "up"],
      n < l.length - 1 && ["Move down", () => wo(t.id, 1), "down"],
      ["Split in two", s("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      a && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => Ct(u, "new", { after: e }), "here"],
      ...T1(t),
      ["Drop", () => bt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `editw:${t.id}`, onClick: s("edit", t.title, t.text), children: "Edit" }),
      sn(`v:${t.id}`, `Move ${t.title}`, c, a ? "Move" : "Add to")
    ] })
  };
}
function jT(t, e) {
  let a = w1(t), l = t.held && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      l,
      /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, q.jsx)(N1, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
        l,
        /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => Fu({ task: t.task }, t.paused), "pause"],
        ["Edit words", a("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `stop:${t.id}`, onClick: () => bt("live_stop", { build: e.id, ticket: t.id }), children: `Stop and move to ${e.follow}` })
    };
  let n = [
    ...Ga().filter((o) => o.id !== e.id).map((o) => [o.name, () => Ct([t.id], o.id), `to:${o.id}`]),
    ["A follow-up build", () => Ct([t.id], "new", { after: e.id }), "tonext"],
    ["Backlog", () => Ct([t.id], "backlog", { top: !0 }), "toback"]
  ], u = e.tickets.findIndex((o) => o.id === t.id), i = e.tickets.slice(u).filter((o) => ["waiting", "new", "held"].includes(o.state)).map((o) => o.id);
  return {
    words: l,
    more: [
      ["Split in two", a("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => Ct(i, "new", { after: e.id }), "here"],
      ...T1(t),
      ["Drop", () => bt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": `editw:${t.id}`, onClick: a("edit", t.title, t.text), children: "Edit" }),
      sn(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function jm(t) {
  let e = xt();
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
function E1({ found: t, project: e, talk: a }) {
  let { t: l, running: n, build: u, key: i, finished: o } = t, c = E.edit?.ticket === l.id, s = o ? { words: /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: yl.state({ ...l, state: "merged" }, o) }), more: [], acts: l.tried ? null : /* @__PURE__ */ (0, q.jsx)(N1, { t: l }) } : n ? jT(l, n) : LT(l, i, u);
  return /* @__PURE__ */ (0, q.jsx)(
    me,
    {
      title: l.title,
      onClose: gl,
      actions: !c && s.more.some(Boolean) ? sn(`m:${l.id}`, `More for ${l.title}`, s.more) : null,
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
        c ? /* @__PURE__ */ (0, q.jsx)(YT, { t: l }) : /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
          /* @__PURE__ */ (0, q.jsx)("p", { children: l.text || "No words yet." }),
          s.words
        ] })
      ] })
    }
  );
}
function YT({ t }) {
  let e = E.edit.mode === "split", a = E.edit;
  return /* @__PURE__ */ (0, q.jsxs)("form", { className: "lp-more", onSubmit: async (n) => {
    n.preventDefault();
    let u = a.name.trim(), i = a.text.trim();
    if (!u || e && !i) {
      E.receipt = { words: e ? "Both parts need a title." : "A ticket needs a title.", bad: !0 }, K();
      return;
    }
    let o = e ? null : { ...u !== a.was.title && { title: u }, ...i !== a.was.text.trim() && { text: i } };
    if (o && !Object.keys(o).length) {
      E.edit = null, K();
      return;
    }
    await bt(e ? "live_split" : "live_edit", { ticket: t.id, ...e ? { first: u, second: i } : o }) && (E.edit = null, K());
  }, children: [
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "First part" : "Title" }),
      /* @__PURE__ */ (0, q.jsx)(Qa, { into: a, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, q.jsx)(Qa, { into: a, name: "text", f: "edit:text", rows: e ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, q.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": "editok", variant: "go", type: "submit", children: e ? "Split" : "Save" }),
      /* @__PURE__ */ (0, q.jsx)(_, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, K();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var w = k(U(), 1);
function Ym({ tickets: t, list: e, none: a }) {
  return /* @__PURE__ */ (0, w.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      ref: g1,
      onDragOver: (l) => l.preventDefault(),
      onDragStart: (l) => {
        if (!l.target.classList?.contains("grip")) return;
        let n = l.target.closest("[data-row]");
        l.dataTransfer.setData("text/plain", `ticket:${n.dataset.row}`), l.dataTransfer.effectAllowed = "move", l.dataTransfer.setDragImage?.(n, 0, 0);
      },
      onDrop: (l) => {
        l.preventDefault();
        let n = Lm(l), u = l.target.closest?.("[data-row]")?.dataset.row;
        n && n !== u && Ct([n], e, u ? { before: u } : {});
      },
      children: t.length ? t.map((l) => /* @__PURE__ */ (0, w.jsx)(b1, { t: l, list: e }, l.id)) : /* @__PURE__ */ (0, w.jsx)("li", { className: "muted", children: a })
    }
  );
}
var To = () => {
  E.panel = null, K();
}, k1 = (t) => /* @__PURE__ */ (0, w.jsx)(_, { "data-f": t, variant: "quiet", onClick: To, children: "Keep it as it is" }), C1 = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([e, a]) => /* @__PURE__ */ (0, w.jsx)(ia, { radio: !0, name: "lp-to", "data-f": `to:${e}`, checked: E.panel.to === e, onChange: () => {
  E.panel.to = e, K();
}, children: a }, e));
function XT({ b: t }) {
  let e = E.panel, a = Bt.plural(t.tickets.length);
  return /* @__PURE__ */ (0, w.jsxs)(ca, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `Nothing has merged. ${a} not started.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${a}, goes` }),
      C1("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await bt("live_cancel", { build: t.id, to: e.to }) && To();
      }, children: "Cancel the build" }),
      k1("keepit")
    ] })
  ] });
}
function VT({ b: t }) {
  let e = E.panel, a = (i) => t.tickets.filter((o) => o.state === i).length, l = a("merged"), n = a("building"), u = t.tickets.length - l - n;
  return /* @__PURE__ */ (0, w.jsxs)(ca, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: l ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: [l ? `${Bt.plural(l)} merged, and stay merged.` : "Nothing has merged.", n ? `${Bt.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${Bt.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${Bt.plural(n + u)}, goes` }),
      C1(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await bt("live_finish", { build: t.id, to: e.to }) && To();
      }, children: l ? "Finish here" : "Cancel the build" }),
      k1("keepit")
    ] })
  ] });
}
function ZT({ b: t }) {
  let e = E.edit;
  return /* @__PURE__ */ (0, w.jsxs)(ca, { onSubmit: async (a) => {
    a.preventDefault(), await bt("live_rename", { build: t.id, name: e.name, outcome: e.outcome }) && (E.edit = null, K());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Qa, { into: e, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, w.jsx)(Qa, { into: e, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, K();
      }, children: "Not now" })
    ] })
  ] });
}
function _1({ b: t }) {
  let e = xt().backlog, a = t.review ? t.review.look : t.look;
  if (!e.length || a === "looking" || a === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, w.jsx)(yt, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, K();
  }, children: "+ Add from the backlog" }) });
  let l = E.picking.ids;
  return /* @__PURE__ */ (0, w.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, w.jsx)("ul", { children: e.map((n) => /* @__PURE__ */ (0, w.jsx)("li", { children: /* @__PURE__ */ (0, w.jsxs)(ia, { "data-f": `p:${n.id}`, checked: l.has(n.id), onChange: (u) => {
      u ? l.add(n.id) : l.delete(n.id), K();
    }, children: [
      /* @__PURE__ */ (0, w.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, w.jsxs)("span", { className: "muted", children: [
        " ",
        Bt.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = e.filter((u) => l.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? Ct(n, t.id) : K();
      }, children: l.size ? `Add ${l.size}` : "Add" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, K();
      }, children: "Not now" })
    ] })
  ] });
}
function A1(t, e) {
  let a = !e && !xt().running?.length, l = () => bt("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `start:${t.id}`, variant: a ? "needs" : void 0, onClick: () => bt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: l, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `plan:${t.id}`, variant: "needs", onClick: l, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `retry:${t.id}`, onClick: l, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", K(), xm(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function D1({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, w.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (e) => {
    e.preventDefault();
    let a = E.words.trim();
    if (!a) {
      xm(`reply:${t.id}`)?.focus();
      return;
    }
    await bt("live_answer", { build: t.id, words: a }) && (E.answering = null, E.words = "", K());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Qa, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var M1 = (t) => () => {
  let e = Vt.kept.design_sets.get(t.design.set);
  e && GT(e, t.design.key);
}, B1 = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], $T = (t, e) => /* @__PURE__ */ (0, w.jsx)(yt, { "data-f": e, onClick: () => {
  location.hash = O1(t);
}, children: "Open its chat" }), KT = "The design is being changed. This build waits for your sign-off.", R1 = (t) => t.redesign && /* @__PURE__ */ (0, w.jsxs)("p", { className: "muted", children: [
  KT,
  " ",
  $T(t.design_chat, `signat:${t.id}`)
] });
function U1({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let e = Ga().filter((a) => a.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, w.jsxs)(ca, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: Bt.redesign(e) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `redo:${t.id}`, onClick: async () => {
        await bt("live_redesign", { build: t.id }) && To();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: To, children: "Keep the design" })
    ] })
  ] });
}
function JT({ b: t }) {
  if (!t.gone?.length) return null;
  let e = Bt.without(t), a = t.gone.length === 1 && xt().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((o) => o.id === t.gone[0].id)), l = async (u) => {
    await bt("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, K());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, w.jsxs)(ca, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(we, {}),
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
      /* @__PURE__ */ (0, w.jsx)(Qa, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, K();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? l(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, K());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `putback:${t.id}`, onClick: () => bt("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => z1(Je, Vt), children: "Talk about it" })
    ] })
  ] });
}
function WT({ b: t }) {
  if (!t.ask) return null;
  let e = t.tickets.filter((l) => l.state === "held"), a = xt().builds[0];
  return /* @__PURE__ */ (0, w.jsxs)(ca, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(we, {}),
      " ",
      `${t.name} takes ${Bt.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `${Bt.plural(e.length)} more than you agreed to: ${e.map((l) => l.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => bt("live_keep", { build: t.id }), children: `Keep, about ${Bt.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `putnext:${t.id}`, onClick: () => Ct(e.map((l) => l.id), a ? a.id : "new", a ? { top: !0 } : { after: t.id }), children: a ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => z1(Je, Vt), children: "Talk about it" })
    ] })
  ] });
}
var FT = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, w.jsx)(we, {});
function H1({ b: t, index: e }) {
  let a = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      !a && /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, w.jsx)(FT, { b: t }),
        " ",
        Bt.status(t, e, QT)
      ] }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, w.jsx)(yt, { "data-f": `design:${t.id}`, onClick: M1(t), children: "Design" }),
        !t.redesign && A1(t, e),
        sn(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          B1(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    a ? /* @__PURE__ */ (0, w.jsx)(ZT, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Bt.reason(t) }),
    R1(t),
    /* @__PURE__ */ (0, w.jsx)(D1, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(U1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(XT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(Ym, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, w.jsx)(_1, { b: t })
  ] });
}
var Gm = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `review:${t.id}`, variant: "go", onClick: () => bt("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function x1({ b: t }) {
  let e = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, a = t.tickets.some((l) => l.state === "merged");
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsx)("span", { className: "lp-count", children: Bt.running(t) }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `restart:${t.id}`, onClick: () => bt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        Gm(t) || ["question", "plan", "failed"].includes(e.look) && A1(e, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, w.jsx)(_, { "data-f": `pause:${t.id}`, onClick: () => Fu({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        sn(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => Fu({ stream: t.stream }, t.paused), `pause:${t.id}`],
          Vt.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = O1(Vt.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", M1(t), `open:${t.id}`],
          B1(t),
          [a ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    e.why && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Bt.reason(e) }),
    R1(t),
    /* @__PURE__ */ (0, w.jsx)(D1, { b: e }),
    /* @__PURE__ */ (0, w.jsx)(U1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(VT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(JT, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, w.jsx)(WT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((l) => /* @__PURE__ */ (0, w.jsx)(S1, { t: l, b: t }, l.id)) }),
    /* @__PURE__ */ (0, w.jsx)(_1, { b: t })
  ] });
}

// screens/plan/screen.jsx
var B = k(U(), 1);
function PT({ project: t }) {
  let e = (0, q1.useReducer)((l) => l + 1, 0)[1], a = Rm(t);
  return /* @__PURE__ */ (0, B.jsxs)("form", { className: "lp-adder", onSubmit: async (l) => {
    l.preventDefault();
    let n = a.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await bt("live_add", { title: n, ...a.label && { label: a.label } }) && (Um(t), K());
  }, children: [
    /* @__PURE__ */ (0, B.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, B.jsx)(Qa, { into: a, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: e }),
      /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, B.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !a.title, children: Object.entries(fn.LABELS).map(([l, n]) => /* @__PURE__ */ (0, B.jsx)(_, { "data-f": `new:${l}`, "aria-pressed": a.label === l, onClick: () => {
      a.label = a.label === l ? "" : l, K();
    }, children: n }, l)) })
  ] });
}
function t2() {
  let t = xt()?.builds ? No().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], e = t.map((n) => n.id), a = e.length ? Iu(e[0]) : "", l = !a || a === "backlog" ? [] : Pu(a).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, B.jsx)(hm, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
    /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "selnew", variant: "go", onClick: () => Ct(e, "new", a === "backlog" ? {} : { after: a }), children: a === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    Ga().filter((n) => e.some((u) => Iu(u) !== n.id)).map((n) => /* @__PURE__ */ (0, B.jsx)(_, { "data-f": `sel-to:${n.id}`, onClick: () => Ct(e, n.id), children: `To ${n.name}` }, n.id)),
    e.some((n) => Iu(n) !== "backlog") && /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "selback", onClick: () => Ct(e, "backlog", { top: !0 }), children: "To backlog" }),
    l.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, B.jsx)(yt, { "data-f": "selallnew", onClick: () => {
      l.forEach((n) => E.picked.add(n.id)), K();
    }, children: `Select all ${l.length} new features` }),
    /* @__PURE__ */ (0, B.jsx)(yt, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), K();
    }, children: "Clear" })
  ] }) });
}
function e2({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, B.jsx)("section", { className: "group", children: t.map((e) => /* @__PURE__ */ (0, B.jsxs)("div", { "data-build": e.id, children: [
    /* @__PURE__ */ (0, B.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${e.id}`, "aria-expanded": E.shown === e.id, onClick: () => {
      E.shown = E.shown === e.id ? "" : e.id, K();
    }, children: `${e.name}, finished. ${e.note}` }),
    E.shown === e.id && /* @__PURE__ */ (0, B.jsx)("ul", { children: e.tickets.map((a) => /* @__PURE__ */ (0, B.jsx)(Ue, { id: a.id, name: a.title, "data-f": `t:${a.id}`, mark: /* @__PURE__ */ (0, B.jsx)(La, { state: "done" }), why: fn.state({ ...a, state: "merged" }, e), tone: "muted", current: E.open === a.id, onOpen: () => Qn(a.id) }, a.id)) })
  ] }, e.id)) }) : null;
}
function a2() {
  let t = xt(), e = t.running || [], a = t.finished || [];
  return !t.builds.length && !e.length && !t.backlog.length && !t.dropped.length && !a.length ? /* @__PURE__ */ (0, B.jsx)(mm, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
    e.map((l) => /* @__PURE__ */ (0, B.jsx)(x1, { b: l }, `running-${l.id}`)),
    t.builds.map((l, n) => /* @__PURE__ */ (0, B.jsx)(H1, { b: l, index: n }, `build-${l.id}`)),
    /* @__PURE__ */ (0, B.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, B.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, B.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, B.jsx)("span", { className: "lp-count", children: `${fn.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, B.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, B.jsx)(Ym, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, B.jsx)(e2, { done: a }, "finished"),
    t.dropped.length > 0 && /* @__PURE__ */ (0, B.jsxs)("section", { className: "group", children: [
      /* @__PURE__ */ (0, B.jsx)("button", { type: "button", className: "group-head", "data-f": "dropped", "aria-expanded": E.dropped, onClick: () => {
        E.dropped = !E.dropped, K();
      }, children: `Dropped, ${t.dropped.length}` }),
      E.dropped && /* @__PURE__ */ (0, B.jsx)("ul", { children: t.dropped.map((l) => /* @__PURE__ */ (0, B.jsxs)("li", { className: "lp-dropped", children: [
        /* @__PURE__ */ (0, B.jsx)("span", { children: l.title }),
        /* @__PURE__ */ (0, B.jsx)(yt, { "data-f": `back:${l.id}`, onClick: () => bt("live_put_back", { ticket: l.id }), children: "Put back" })
      ] }, l.id)) })
    ] }, "dropped")
  ] });
}
function l2() {
  let t = xt(), e = fn.waiting(t.builds, t.running || []);
  return e.length ? /* @__PURE__ */ (0, B.jsxs)(_, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % e.length, K(), document.getElementById("screens")?.querySelector(`[data-build="${e[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, B.jsx)(we, {}),
    ` ${e.length} ${e.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function n2({ project: t, name: e, needs: a }) {
  if (!ml()) return /* @__PURE__ */ (0, B.jsx)("h1", { children: e });
  let l = [...Vt.kept.projects.values()].map((n) => ({
    label: n.name,
    href: Wu(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: a(n.id) ? /* @__PURE__ */ (0, B.jsx)(we, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, B.jsx)("h1", { children: /* @__PURE__ */ (0, B.jsxs)(jn, { label: `Project: ${e}`, items: l, className: "lp-pick", "data-f": "pick", children: [
    e,
    /* @__PURE__ */ (0, B.jsx)(Re, {})
  ] }) });
}
function L1({ project: t, needs: e }) {
  let a = Vt.kept.projects.get(t)?.name || "", l = xt(), n = E.receipt, u = !!l?.builds, i = () => IT(t, Vt), o = u && E.open ? jm(E.open) : null;
  return u && E.open && !o && queueMicrotask(() => {
    E.open && xt()?.builds && !jm(E.open) && gl();
  }), /* @__PURE__ */ (0, B.jsxs)(
    Ke,
    {
      name: `plan:${t}`,
      side: he,
      bar: ja,
      kind: "ticket",
      head: /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
        /* @__PURE__ */ (0, B.jsx)(n2, { project: t, name: a, needs: e }),
        /* @__PURE__ */ (0, B.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, B.jsx)("span", { className: "spacer" }),
        u && (l.builds.length > 0 || l.backlog.length > 0) && /* @__PURE__ */ (0, B.jsx)(yt, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), K();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, B.jsx)(l2, {}),
        /* @__PURE__ */ (0, B.jsx)(_, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: ml() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (Vt.down || n) && /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
        sa(Vt),
        n && /* @__PURE__ */ (0, B.jsxs)(fo, { action: n.press ? /* @__PURE__ */ (0, B.jsx)(yt, { "data-f": "undo", onClick: () => bt("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, B.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, B.jsx)("span", { children: n.words }),
          n.joined && Gm(l?.running?.find((c) => c.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, B.jsx)(t2, {}),
      opened: o ? /* @__PURE__ */ (0, B.jsx)(E1, { found: o, project: a, talk: i }, o.t.id) : null,
      children: [
        l?.problem && /* @__PURE__ */ (0, B.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, B.jsxs)("span", { children: [
          l.problem,
          " ",
          /* @__PURE__ */ (0, B.jsx)(yt, { "data-f": "again", onClick: () => {
            cn(t), K();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, B.jsxs)(B.Fragment, { children: [
          /* @__PURE__ */ (0, B.jsx)(PT, { project: t }),
          /* @__PURE__ */ (0, B.jsx)(a2, {})
        ] }) : !l && /* @__PURE__ */ (0, B.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/settings/screen.jsx
import * as Fm from "../alerts.js";
import * as j from "../settings.js";

// screens/settings/laptop.jsx
var G1 = k(qt(), 1);
import * as Va from "../alerts.js";
import * as ut from "../settings.js";
import * as Eo from "../setup.js";

// screens/settings/parts.jsx
import * as Dt from "../settings.js";
var lt = k(U(), 1), Qm = (...t) => t.filter(Boolean).join(" "), Rs = () => /* @__PURE__ */ (0, lt.jsxs)("span", { className: "unsaved", children: [
  /* @__PURE__ */ (0, lt.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }),
  "not saved"
] }), Xn = (t, e) => Dt.edits.get(t)?.[e] != null, Xa = (t, e) => Xn(t, e) && /* @__PURE__ */ (0, lt.jsx)(Rs, {});
function bl({ scope: t, field: e }) {
  let a = Dt.ui.wrong[t]?.[e];
  return a ? /* @__PURE__ */ (0, lt.jsx)("p", { className: "trouble", role: "alert", id: `why-${e}`, children: a }) : null;
}
var Us = (t, e) => Dt.ui.wrong[t]?.[e] ? { "aria-invalid": "true", "aria-describedby": `why-${e}` } : {}, ze = ({ title: t, id: e, children: a }) => /* @__PURE__ */ (0, lt.jsxs)("section", { className: "lp-part", id: e, children: [
  t && /* @__PURE__ */ (0, lt.jsx)("h3", { children: t }),
  a
] }), Zt = ({ children: t }) => /* @__PURE__ */ (0, lt.jsx)("p", { className: "hint", children: t }), Hs = ({ f: t, id: e, title: a, open: l, unsaved: n }) => /* @__PURE__ */ (0, lt.jsx)("h3", { children: /* @__PURE__ */ (0, lt.jsxs)("button", { type: "button", className: "fold-head", "data-f": t, "aria-expanded": l, onClick: () => Dt.fold(e, l), children: [
  a,
  n && /* @__PURE__ */ (0, lt.jsx)(Rs, {}),
  /* @__PURE__ */ (0, lt.jsx)(Re, {})
] }) }), u2 = (t) => Array.isArray(t) ? t.map((e, a) => e.code ? /* @__PURE__ */ (0, lt.jsx)("code", { children: e.code }, a) : e) : t, xs = ({ field: t, about: e }) => e ? /* @__PURE__ */ (0, lt.jsx)("p", { className: "hint", id: `hint-${t}`, children: u2(e) }) : null;
function Xm({ context: t, scope: e, field: a, short: l, ...n }) {
  let u = Qm(Dt.HINTS[a] && `hint-${a}`, Dt.ui.wrong[e]?.[a] && `why-${a}`);
  return /* @__PURE__ */ (0, lt.jsx)(
    "input",
    {
      type: "text",
      className: Qm("field", l && "short"),
      autoComplete: "off",
      spellCheck: !1,
      "data-f": `${e}${a}`,
      placeholder: Dt.HINTS[a]?.[1],
      ...Us(e, a),
      ...n,
      "aria-describedby": u || void 0,
      value: Dt.valueOf(e, a) ?? "",
      onChange: (i) => Dt.change(e, a, i.target.value),
      onKeyDown: (i) => {
        i.key === "Enter" && !t.down && (i.preventDefault(), Dt.enter(e, a));
      }
    }
  );
}
function ei({ context: t, scope: e, field: a, label: l, about: n = Dt.HINTS[a]?.[0], ...u }) {
  return /* @__PURE__ */ (0, lt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, lt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, lt.jsxs)("span", { className: "label", children: [
        l,
        Xa(e, a)
      ] }),
      /* @__PURE__ */ (0, lt.jsx)(Xm, { context: t, scope: e, field: a, ...u })
    ] }),
    /* @__PURE__ */ (0, lt.jsx)(bl, { scope: e, field: a }),
    /* @__PURE__ */ (0, lt.jsx)(xs, { field: a, about: n })
  ] });
}
function Sl({ scope: t, field: e, label: a, options: l, about: n, now: u = Dt.valueOf(t, e), pick: i = (o) => Dt.change(t, e, o) }) {
  return /* @__PURE__ */ (0, lt.jsxs)("fieldset", { className: "set", ...Us(t, e), children: [
    /* @__PURE__ */ (0, lt.jsxs)("legend", { className: "label", children: [
      a,
      Xa(t, e)
    ] }),
    /* @__PURE__ */ (0, lt.jsx)("div", { className: "segmented", children: l.map(([o, c, s]) => /* @__PURE__ */ (0, lt.jsxs)("label", { children: [
      /* @__PURE__ */ (0, lt.jsx)("input", { type: "radio", name: `${t}${e}`, value: o, checked: o === u, disabled: !!s, "data-f": `${t}${e}${o}`, onChange: () => i(o) }),
      /* @__PURE__ */ (0, lt.jsx)("span", { children: c })
    ] }, o)) }),
    /* @__PURE__ */ (0, lt.jsx)(bl, { scope: t, field: e }),
    [n].flat().filter(Boolean).map((o) => /* @__PURE__ */ (0, lt.jsx)(Zt, { children: o }, o))
  ] });
}
function qs({ scope: t, field: e, options: a, className: l, ...n }) {
  return /* @__PURE__ */ (0, lt.jsx)("select", { className: Qm("field", l), "data-f": `${t}${e}`, ...Us(t, e), ...n, value: Dt.valueOf(t, e) ?? "", onChange: (u) => Dt.change(t, e, u.target.value), children: a.map(([u, i]) => /* @__PURE__ */ (0, lt.jsx)("option", { value: u, children: i }, u)) });
}
function Ls({ scope: t, field: e, label: a, about: l, off: n = !1 }) {
  let u = Dt.valueOf(t, e) === "yes" && !n;
  return /* @__PURE__ */ (0, lt.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, lt.jsxs)(ia, { checked: u, disabled: n, "data-f": `${t}${e}`, hint: l, ...Us(t, e), onChange: () => Dt.change(t, e, u ? "no" : "yes"), children: [
      a,
      Xa(t, e)
    ] }),
    /* @__PURE__ */ (0, lt.jsx)(bl, { scope: t, field: e })
  ] });
}

// screens/settings/laptop.jsx
var A = k(U(), 1), { LAPTOP: St, WORK: j1, USUAL: i2 } = ut;
function o2() {
  let { mode: t } = globalThis;
  return /* @__PURE__ */ (0, A.jsx)(ze, { title: "How ae looks", children: /* @__PURE__ */ (0, A.jsx)(
    Sl,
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
function c2() {
  let { on: t, shut: e, how: a, why: l, still: n, example: u, kinds: i } = Va.shownNow();
  return /* @__PURE__ */ (0, A.jsxs)(ze, { title: "Alerts", children: [
    /* @__PURE__ */ (0, A.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, A.jsx)("p", { className: "label", children: t ? "Alerts are on" : e ? /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
        /* @__PURE__ */ (0, A.jsx)("span", { className: "words-bad", children: "! " }),
        "Alerts are blocked"
      ] }) : "Alerts are off" }),
      /* @__PURE__ */ (0, A.jsx)(Zt, { children: l }),
      e && a === "denied" ? /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
        /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "alertscheck", onClick: Va.check, children: "Check again" }),
        n && /* @__PURE__ */ (0, A.jsx)("p", { className: "hint", role: "status", children: "Checked just now: this browser still blocks them." })
      ] }) : a !== "none" && (t ? /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "alertsoff", onClick: Va.turnOff, children: "Turn them off" }) : /* @__PURE__ */ (0, A.jsx)(_, { variant: "go", "data-f": "alertson", onClick: Va.turnOn, children: "Turn them on" })),
      u && /* @__PURE__ */ (0, A.jsxs)("div", { className: "note-box", role: "status", children: [
        /* @__PURE__ */ (0, A.jsx)("small", { children: "How one looks, from your computer:" }),
        /* @__PURE__ */ (0, A.jsx)("b", { children: "Alerts are on" }),
        /* @__PURE__ */ (0, A.jsx)("span", { children: "This is how one looks." })
      ] })
    ] }),
    t && /* @__PURE__ */ (0, A.jsxs)("fieldset", { className: "set", children: [
      /* @__PURE__ */ (0, A.jsx)("legend", { className: "label", children: "Tell me when" }),
      i.map(({ id: o, name: c, about: s, checked: f }) => /* @__PURE__ */ (0, A.jsx)(ia, { checked: f, "data-f": `alert${o}`, hint: s, onChange: () => Va.flip(o), children: c }, o)),
      /* @__PURE__ */ (0, A.jsx)(Zt, { children: "Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb." })
    ] }),
    /* @__PURE__ */ (0, A.jsx)(Zt, { children: "Saved at once, for this browser only." })
  ] });
}
var s2 = () => /* @__PURE__ */ (0, A.jsxs)("div", { className: "note-box", children: [
  /* @__PURE__ */ (0, A.jsxs)("p", { children: [
    /* @__PURE__ */ (0, A.jsx)("b", { children: Eo.CANT.title }),
    Eo.CANT.what
  ] }),
  /* @__PURE__ */ (0, A.jsxs)("details", { children: [
    /* @__PURE__ */ (0, A.jsx)("summary", { children: Eo.CANT.how }),
    /* @__PURE__ */ (0, A.jsx)("ol", { className: "numbered", children: Eo.CANT.steps.map((t) => /* @__PURE__ */ (0, A.jsx)("li", { children: t }, t)) })
  ] })
] });
function Q1({ context: t }) {
  let { most: e, folder_note: a, screens_note: l } = ut.told.get(St);
  return /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)(o2, {}),
    /* @__PURE__ */ (0, A.jsx)(c2, {}),
    /* @__PURE__ */ (0, A.jsxs)(ze, { title: "This laptop", children: [
      /* @__PURE__ */ (0, A.jsx)(ei, { context: t, scope: St, field: "agents_at_once", label: "Agents at once", about: `Over all projects. ${e} at most.`, inputMode: "numeric", short: !0 }),
      /* @__PURE__ */ (0, A.jsx)(ei, { context: t, scope: St, field: "projects_folder", label: "Projects folder", about: `Where your repos are. A whole path, or one starting with ~.${a ? ` ${a}` : ""}` }),
      l && /* @__PURE__ */ (0, A.jsx)(s2, {})
    ] })
  ] });
}
function f2() {
  let t = !ut.toolOf("codex")?.there, e = t ? "claude,codex" : ut.valueOf(St, "reviewers"), a = ut.valueOf(St, "review_out"), [l, n] = e.split(",").map(ut.labelOf);
  return /* @__PURE__ */ (0, A.jsxs)(ze, { title: "Reviews", children: [
    /* @__PURE__ */ (0, A.jsx)(Sl, { scope: St, field: "reviewers", label: "Reviews by", now: e, options: [["codex,claude", t ? "Codex (not on this laptop)" : ut.labelOf("codex"), t], ["claude,codex", ut.labelOf("claude")]] }),
    /* @__PURE__ */ (0, A.jsx)(
      Sl,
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
function Y1(t, e, a, l) {
  let n = `${t.name}.${e}.${a}`, u = e === "reviews" ? "by level" : i2[t.name]?.[e]?.[a] || "its own", i = [.../* @__PURE__ */ new Set([...t[`${a}s`], ut.told.get(St).values[n]])];
  return /* @__PURE__ */ (0, A.jsx)(
    qs,
    {
      scope: St,
      field: n,
      options: i.map((o) => [o, o === "auto" ? `auto (${u})` : o]),
      "aria-label": `${t.label}, ${l}, ${a}`,
      className: Xn(St, n) ? "edited" : ""
    }
  );
}
function r2() {
  return ut.told.get(St).tools.filter((t) => t.there || t.name !== "codex").map((t) => {
    let e = j1.some(([a]) => (/* @__PURE__ */ new Set([...t.models, ut.told.get(St).values[`${t.name}.${a}.model`]])).size > 1);
    return /* @__PURE__ */ (0, A.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, A.jsx)("h4", { className: "label", children: `${t.label}${t.there ? "" : " (not on this laptop)"}` }),
      /* @__PURE__ */ (0, A.jsxs)("div", { className: "matrix", children: [
        /* @__PURE__ */ (0, A.jsx)("span", { className: "col-head" }),
        /* @__PURE__ */ (0, A.jsx)("span", { className: "col-head", children: e && "model" }),
        /* @__PURE__ */ (0, A.jsx)("span", { className: "col-head", children: "effort" }),
        j1.map(([a, l, n]) => /* @__PURE__ */ (0, A.jsxs)(G1.Fragment, { children: [
          /* @__PURE__ */ (0, A.jsxs)("span", { className: "label", children: [
            l,
            Xa(St, `${t.name}.${a}.model`) || Xa(St, `${t.name}.${a}.effort`)
          ] }),
          e ? Y1(t, a, "model", l) : /* @__PURE__ */ (0, A.jsx)("span", { className: "none" }),
          Y1(t, a, "effort", l),
          ["model", "effort"].map((u) => ut.ui.wrong[St]?.[`${t.name}.${a}.${u}`] && /* @__PURE__ */ (0, A.jsx)("div", { className: "under", children: /* @__PURE__ */ (0, A.jsx)(bl, { scope: St, field: `${t.name}.${a}.${u}` }) }, u)),
          t.name === "claude" && /* @__PURE__ */ (0, A.jsx)("p", { className: "hint under", children: n })
        ] }, a))
      ] }),
      !e && /* @__PURE__ */ (0, A.jsx)(Zt, { children: `ae can't list ${t.label}'s models, so it picks its own.` })
    ] }, t.name);
  });
}
function d2() {
  return /* @__PURE__ */ (0, A.jsx)(ze, { title: "Models and effort", children: ut.chosenThemselves() ? /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)(r2, {}),
    /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "bylevel", onClick: ut.byLevel, children: "Go back to by level" })
  ] }) : /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)("p", { children: "ae picks them by the level of each ticket. Risky work gets the stronger model and more effort." }),
    /* @__PURE__ */ (0, A.jsx)(_, { "data-f": "choosemodels", onClick: ut.chooseMyself, children: "Choose them myself" })
  ] }) });
}
function m2() {
  let t = ut.told.get(St).tools.map((l) => [l, `${l.name}.permissions`]).filter(([, l]) => ut.told.get(St).values[l] !== void 0);
  if (!t.length) return null;
  let e = t.some(([, l]) => Xn(St, l)), a = ut.unfolded.has(St) || e || t.some(([, l]) => ut.ui.wrong[St]?.[l]);
  return /* @__PURE__ */ (0, A.jsxs)(ze, { children: [
    /* @__PURE__ */ (0, A.jsx)(Hs, { f: "terminal", id: St, title: "Only for agents in a terminal", open: a, unsaved: e }),
    !a && /* @__PURE__ */ (0, A.jsx)(Zt, { children: `${t.map(([l]) => l.label).join(" and ")}'s permissions.` }),
    a && /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
      /* @__PURE__ */ (0, A.jsx)(Zt, { children: "No agent of this app goes by these." }),
      t.map(([l, n]) => /* @__PURE__ */ (0, A.jsx)(
        Sl,
        {
          scope: St,
          field: n,
          label: `${l.label}: permissions`,
          options: [["ask", "ask me"], ["auto", "auto"]],
          about: ut.valueOf(St, n) === "auto" ? "It decides what is safe, and asks about the rest." : "It asks before it changes files or runs commands."
        },
        n
      ))
    ] })
  ] });
}
function X1() {
  let t = ut.valueOf(St, "tool");
  return /* @__PURE__ */ (0, A.jsxs)(A.Fragment, { children: [
    /* @__PURE__ */ (0, A.jsx)(f2, {}),
    /* @__PURE__ */ (0, A.jsx)(d2, {}),
    /* @__PURE__ */ (0, A.jsx)(ze, { title: "Leads", children: /* @__PURE__ */ (0, A.jsx)(
      Sl,
      {
        scope: St,
        field: "tool",
        label: "The leads' AI tool",
        options: ut.told.get(St).tools.map((e) => [e.name, `${e.label}${e.there ? "" : " (not on this laptop)"}`, !e.there && e.name !== t]),
        about: ["Leads and builders run on it.", !ut.toolOf(t)?.there && ut.toolOf(t)?.install]
      }
    ) }),
    /* @__PURE__ */ (0, A.jsx)(m2, {})
  ] });
}

// screens/settings/phone.jsx
import { when as h2 } from "../../kit.js";
import * as Nl from "../phone-settings.js";
var V = k(U(), 1), js = (t, e, a, l, n, u) => /* @__PURE__ */ (0, V.jsx)(_, { variant: l, "data-f": e, disabled: !!Nl.ui.busy || t.down, onClick: () => Nl.press(a, u), children: n }), zo = (t) => /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: t });
function Vm(t) {
  let [e, ...a] = t.split(/(?<=\.) +/), l = a.length > 1 && a.pop();
  return /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    /* @__PURE__ */ (0, V.jsxs)("p", { className: "trouble", role: "alert", children: [
      /* @__PURE__ */ (0, V.jsx)("b", { children: e }),
      a.length > 0 && ` ${a.join(" ")}`
    ] }),
    l && /* @__PURE__ */ (0, V.jsx)("p", { children: l })
  ] });
}
function p2({ context: t }) {
  let { said: e, busy: a, failed: l } = Nl.ui, n = l || e.problem, u = (i) => js(t, "phonesetup", "phone_setup", "go", a === "phone_setup" ? "Setting up\u2026" : i);
  return n ? /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    Vm(n),
    u("Try again")
  ] }) : /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    /* @__PURE__ */ (0, V.jsx)("p", { children: "Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet." }),
    /* @__PURE__ */ (0, V.jsx)("p", { children: "This runs, once:" }),
    /* @__PURE__ */ (0, V.jsx)("pre", { children: e.command }),
    zo("It's never opened to the internet: ae doesn't use Funnel."),
    u("Set it up")
  ] });
}
function v2({ rows: t }) {
  let e = t.length + 8, a = t.flatMap((l, n) => [...l].map((u, i) => u === "1" ? `M${i} ${n}h1v1h-1z` : "")).join("");
  return /* @__PURE__ */ (0, V.jsxs)("svg", { className: "qr", viewBox: `-4 -4 ${e} ${e}`, role: "img", "aria-label": "A code for the phone's camera", shapeRendering: "crispEdges", children: [
    /* @__PURE__ */ (0, V.jsx)("rect", { x: "-4", y: "-4", width: e, height: e, fill: "#fff" }),
    /* @__PURE__ */ (0, V.jsx)("path", { fill: "#000", d: a })
  ] });
}
function g2({ context: t }) {
  let { code: e, address: a } = Nl.ui.said;
  return /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    /* @__PURE__ */ (0, V.jsx)("p", { children: "Scan this with the phone's camera." }),
    /* @__PURE__ */ (0, V.jsx)(v2, { rows: e.qr }),
    /* @__PURE__ */ (0, V.jsxs)("p", { className: "muted", children: [
      "Or open ",
      /* @__PURE__ */ (0, V.jsx)("b", { children: a }),
      " on your phone and type"
    ] }),
    /* @__PURE__ */ (0, V.jsx)("p", { className: "codebig", children: e.code }),
    zo("It works once, for 5 minutes."),
    js(t, "phonecancel", "phone_cancel", "quiet", "Cancel")
  ] });
}
var y2 = (t) => new Date(t).toDateString() === (/* @__PURE__ */ new Date()).toDateString(), b2 = (t) => y2(t) ? "Paired today." : `Paired ${new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long" })}.`;
function Zm(t) {
  let e = Nl.ui.said.phones;
  return e.length > 0 && /* @__PURE__ */ (0, V.jsx)("ul", { className: "holdings", children: e.map((a) => /* @__PURE__ */ (0, V.jsxs)("li", { children: [
    /* @__PURE__ */ (0, V.jsxs)("span", { children: [
      /* @__PURE__ */ (0, V.jsx)("b", { children: a.name }),
      " ",
      /* @__PURE__ */ (0, V.jsxs)("span", { className: "muted", children: [
        b2(a.paired),
        " ",
        a.here ? "Here now." : `Last here at ${h2(a.seen)}.`
      ] })
    ] }),
    js(t, `phoneremove${a.id}`, "phone_remove", void 0, "Remove", { id: a.id })
  ] }, a.id)) });
}
function S2({ context: t }) {
  let { said: e, failed: a, removed: l } = Nl.ui, n = e.phones.length > 0, u = (i, o) => js(t, "phonepair", "phone_pair", i, o);
  return e.ran_out ? /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    Zm(t),
    a && Vm(a),
    /* @__PURE__ */ (0, V.jsx)("p", { children: "That code wasn't used in 5 minutes, so it no longer works." }),
    u("go", "Show a new code")
  ] }) : /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    Zm(t) || /* @__PURE__ */ (0, V.jsx)("p", { children: l ? "The phone was removed. It shows nothing of your work any more." : "No phone is paired." }),
    a && Vm(a),
    u(n ? void 0 : "go", n ? "Pair another phone" : "Pair a phone"),
    zo("A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here."),
    zo("Your Mac does the work, so it has to be awake.")
  ] });
}
function V1({ context: t }) {
  let { said: e } = Nl.ui;
  return e ? /* @__PURE__ */ (0, V.jsx)("div", { className: "lp-phone", children: e.code ? /* @__PURE__ */ (0, V.jsx)(g2, { context: t }) : e.ready ? /* @__PURE__ */ (0, V.jsx)(S2, { context: t }) : /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
    /* @__PURE__ */ (0, V.jsx)(p2, { context: t }),
    Zm(t)
  ] }) }) : /* @__PURE__ */ (0, V.jsx)("div", { className: "lp-phone", children: zo("Looking at Tailscale.") });
}

// screens/settings/project.jsx
var Ys = k(qt(), 1);
import * as W1 from "../../api.js";
import * as F1 from "../health.js";
import { homeless as N2, when as w2 } from "../../kit.js";
import * as I1 from "../now-rules.js";
import * as L from "../settings.js";
import { seeing as T2, tried as E2 } from "../../rules.js";
import * as Zn from "../setup.js";
import * as zt from "../work-settings.js";
var g = k(U(), 1), Z1 = "what you said yes to. To change them, tell the lead.", fa = { main: "Main branch", check_command: "Checked with", page_command: "Starts the app", page_address: "Answers at", page_files: "The browser gets", page_setup: "Fetches what it needs", page_data: "Which files are your data", page_listen: "How its command takes the address and port", tickets_repo: "The repo for its tickets" };
function z2({ context: t, id: e, name: a, ask: l, asked: n }) {
  let { ui: u } = zt, i = zt.onIn(e), o = zt.terminal(e), c = o.length === 1, s = t.down || u.going, f = zt.atWork(e), p = (d, h) => u.failed?.id === e && u.failed.part === d && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `${h} ${u.failed.why}` });
  return /* @__PURE__ */ (0, g.jsxs)(ze, { title: "Work", id: "at-work", children: [
    i ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on. " }),
        "Agents build here what you approve."
      ] }),
      u.asking === e ? /* @__PURE__ */ (0, g.jsxs)(ca, { label: "Switch work off?", children: [
        /* @__PURE__ */ (0, g.jsxs)("p", { children: [
          /* @__PURE__ */ (0, g.jsx)("b", { children: `Switch work off in ${a}? ` }),
          f > 0 && `${f === 1 ? "The builder that's at work is" : `The ${f} at work are`} stopped. `,
          "Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again."
        ] }),
        /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "nevermind", onClick: zt.shut, children: "Never mind" }),
          /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoffsure", disabled: s, onClick: () => zt.switchOff(e), children: "Switch it off" })
        ] })
      ] }) : /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "workoff", disabled: s, onClick: () => zt.ask(e), children: "Switch work off" }),
      p("work", "Not switched off."),
      o.length > 0 && /* @__PURE__ */ (0, g.jsx)(Zt, { children: `${zt.names(o)} may still be open in a terminal. ae can't see what ${c ? "it does" : "they do"} there, or stop ${c ? "it" : "them"}: let ${c ? "it" : "them"} finish, or close ${c ? "it" : "them"}.` })
    ] }) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is off. " }),
        "You can talk to the lead, and nothing is built here."
      ] }),
      !n && /* @__PURE__ */ (0, g.jsx)(_, { "data-f": "asklead", disabled: s || !l, onClick: () => zt.askLead(l), children: "Have the lead ask me" })
    ] }),
    /* @__PURE__ */ (0, g.jsxs)("div", { children: [
      /* @__PURE__ */ (0, g.jsxs)(yt, { muted: !0, "data-f": "holds", "aria-expanded": u.holds, onClick: zt.holds, children: [
        "What holds an agent, and what doesn't",
        /* @__PURE__ */ (0, g.jsx)(Re, {})
      ] }),
      u.holds && /* @__PURE__ */ (0, g.jsx)("ul", { className: "bullets", children: zt.held(e).map((d) => /* @__PURE__ */ (0, g.jsx)("li", { children: d }, d)) })
    ] })
  ] });
}
function O2({ context: t, id: e }) {
  let { ui: a } = zt, l = zt.foldersIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(ze, { title: "Folders the lead may read", children: [
    l.length ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(Zt, { children: "Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut." }),
      /* @__PURE__ */ (0, g.jsx)("ul", { className: "holdings", children: l.map((n, u) => /* @__PURE__ */ (0, g.jsxs)("li", { children: [
        /* @__PURE__ */ (0, g.jsx)("code", { children: N2(n) }),
        /* @__PURE__ */ (0, g.jsx)(_, { "data-f": `take${u}`, disabled: t.down || a.going, onClick: () => zt.takeBack(e, n, u), children: "Take it back" })
      ] }, n)) })
    ] }) : /* @__PURE__ */ (0, g.jsx)(Zt, { children: "None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here." }),
    a.failed?.id === e && a.failed.part === "folders" && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `Not taken back. ${a.failed.why}` }),
    a.took?.id === e && !l.includes(a.took.folder) && /* @__PURE__ */ (0, g.jsx)("p", { className: "hint folderhead", tabIndex: -1, role: "status", children: "Taken back. The lead asks again from its next look on. What it has read stays in its conversation." })
  ] });
}
var Oo = (t) => /* @__PURE__ */ (0, g.jsx)("code", { children: t });
function $m(t, e, a, l, n) {
  let u = fa[a], i = `${e}|${a}`, o = L.told.get(e).values[a] ?? "", c = L.ui.editing === i || !!L.ui.wrong[e]?.[a] || Xn(e, a), s = l ?? o, p = l != null && o !== l && (o || a === "check_command") && ["main", "check_command"].includes(a) && (a === "check_command" ? /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved here: ",
    o ? Oo(o) : "nothing",
    ". Used when work is next switched on, if the lead names no check. To change it now, have the lead look again."
  ] }) : /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved for next time: ",
    Oo(o),
    ". It counts once you switch work off and on again, unless the lead names another."
  ] }));
  if (c) {
    let d = L.valueOf(e, a);
    return /* @__PURE__ */ (0, g.jsxs)(Ys.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
      /* @__PURE__ */ (0, g.jsx)("dd", { children: /* @__PURE__ */ (0, g.jsxs)("div", { className: "edit", "data-key": i, children: [
        l != null && s !== d && /* @__PURE__ */ (0, g.jsxs)("small", { children: [
          "Now: ",
          s ? Oo(s) : "nothing"
        ] }),
        a === "main" ? /* @__PURE__ */ (0, g.jsx)(Jm, { id: e }) : /* @__PURE__ */ (0, g.jsx)(Xm, { context: t, scope: e, field: a, "aria-label": u }),
        /* @__PURE__ */ (0, g.jsx)(bl, { scope: e, field: a }),
        /* @__PURE__ */ (0, g.jsx)(xs, { field: a, about: L.HINTS[a][0] }),
        Xa(e, a),
        /* @__PURE__ */ (0, g.jsx)(yt, { "data-f": `cancel${i}`, onClick: () => L.cancel(e, a), children: "Cancel" })
      ] }) })
    ] }, a);
  }
  return /* @__PURE__ */ (0, g.jsxs)(Ys.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
    /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
      /* @__PURE__ */ (0, g.jsxs)("div", { className: "value", children: [
        s ? Oo(s) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
        /* @__PURE__ */ (0, g.jsx)(yt, { "data-f": `change${i}`, "aria-label": `Change: ${u}`, onClick: () => L.opens(e, a), children: "Change" })
      ] }),
      n,
      p
    ] })
  ] }, a);
}
var Vn = (t, e, a) => /* @__PURE__ */ (0, g.jsxs)(Ys.Fragment, { children: [
  /* @__PURE__ */ (0, g.jsx)("dt", { children: t }),
  /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
    e ? Oo(e) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
    a
  ] })
] }, t);
function Jm({ id: t }) {
  let e = L.told.get(t), a = ["hint-main", L.ui.wrong[t]?.main && "why-main"].filter(Boolean).join(" ");
  return /* @__PURE__ */ (0, g.jsx)(qs, { scope: t, field: "main", options: (e.branches.length ? e.branches : [e.values.main]).map((l) => [l, l]), "aria-label": fa.main, "aria-describedby": a });
}
function k2({ context: t, see: e }) {
  let a = Zn.pictureUrl(e, t.draw);
  return a ? /* @__PURE__ */ (0, g.jsx)("figure", { className: "shot small-shot", children: /* @__PURE__ */ (0, g.jsx)("img", { src: a, width: e.width, height: e.height, alt: "Picture of the app" }) }) : /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: Zn.noPicture(a) });
}
function C2(t, e) {
  let a = L.told.get(e), l = L.onIn(e), n = l || L.lastYes(e), u = L.askedOf(e), i = L.leadOf(e, n), o = { tell: t.tell }, c = () => Zn.tell(o, i, "Please look at how the project is set up again."), s = (x, O, M, at) => /* @__PURE__ */ (0, g.jsx)(_, { "data-f": x, variant: M, disabled: t.down || !i, onClick: O, children: at }), f = (x, O) => s("openchat", () => {
    location.hash = I1.talk(u?.conversation || n.outcome.see?.planning || n.conversation);
  }, O, x);
  if (u) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      "The lead has found how. ",
      /* @__PURE__ */ (0, g.jsx)("b", { children: "It waits for your yes." })
    ] }),
    f("Read and answer", "needs")
  ] });
  if (!n) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once." }),
    s("setup", () => Zn.tell(o, i, "I'd like to set this project up. Look up how it's run and checked, and ask me."), void 0, "Set it up now")
  ] });
  let { about: p, outcome: d } = n, h = T2(n), b = E2(n), T = d.see || {}, R = l && p.page_command && /* @__PURE__ */ (0, g.jsx)(Zt, { children: `Its app's command, address, files and fetch command are ${Z1}` });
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
      s("tryagain", () => t.tell(() => W1.post("retry", { decision: n.id, part: "try" })), void 0, "Try again")
    ] })
  ] });
  let m = { passed: "Passed", failed: "Didn't pass when ae tried it", anyway: "Didn't pass, and you said to go on" }[b], r = p.own?.length > 0 && /* @__PURE__ */ (0, g.jsx)("small", { children: `${p.own.join(", ")} is your own data.` }), v = !a.why_not, y = v && L.valueOf(e, "stays") === "yes" && !a.gone, C = () => p.page_command ? l || !v ? [
    Vn(fa.page_command, p.page_command),
    Vn(fa.page_address, p.page_address),
    Vn(fa.page_files, p.page_files, r),
    Vn(fa.page_setup, p.page_setup, l && /* @__PURE__ */ (0, g.jsx)("small", { children: `These four are ${Z1}` }))
  ] : L.APP.map((x) => $m(t, e, x, null)) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: "The app" }),
    /* @__PURE__ */ (0, g.jsx)("dd", { children: a.values?.page_command ? "Run as set under More settings." : "No screen yet. ae asks when the first one appears." })
  ] });
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    v && /* @__PURE__ */ (0, g.jsx)(Zt, { children: l ? "Work is on: ae goes by what you said yes to." : "Work is off, so no yes counts. Lines with Change are what's saved here, and the others are from your last yes." }),
    /* @__PURE__ */ (0, g.jsxs)("dl", { className: "pairs", children: [
      y ? $m(t, e, "main", l ? p.into : null) : Vn(fa.main, p.into),
      p.setup && Vn("Gets a copy ready", p.setup),
      v ? $m(t, e, "check_command", l ? p.checks : null, l && p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })) : Vn(fa.check_command, p.checks, p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })),
      C()
    ] }),
    h === "cant" ? /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "No agent can look at it on this laptop. " }),
      "Planning goes on."
    ] }) : h === "passed" && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(k2, { context: t, see: T }),
      /* @__PURE__ */ (0, g.jsx)(Zt, { children: `Seen ${w2(T.at)}. ae looks again each time planning starts.` })
    ] }),
    /* @__PURE__ */ (0, g.jsx)("div", { children: s("lookagain", c, void 0, "Have the lead look again") })
  ] });
}
function _2({ context: t, id: e }) {
  let a = L.told.get(e), l = L.moreFields(e), n = L.onIn(e) || L.lastYes(e), u = L.valueOf(e, "stays") === "yes", i = l.some((f) => Xn(e, f)), o = L.unfolded.has(e) || i || l.some((f) => L.ui.wrong[e]?.[f]), c = l.includes("check_command") ? "Its check command, how its app is run, and what's only for a terminal." : l.includes("page_command") ? "How its app is run, and what's only for a terminal." : "Pictures for a walkthrough, and what's only for a terminal.", s = (f) => /* @__PURE__ */ (0, g.jsx)(ei, { context: t, scope: e, field: f, label: fa[f] }, f);
  return /* @__PURE__ */ (0, g.jsxs)(ze, { id: "at-more", children: [
    /* @__PURE__ */ (0, g.jsx)(Hs, { f: `${e}more`, id: e, title: "More settings", open: o, unsaved: i }),
    !o && /* @__PURE__ */ (0, g.jsx)(Zt, { children: c }),
    o && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      l.includes("main") && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            fa.main,
            Xa(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(Jm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(bl, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(xs, { field: "main", about: L.HINTS.main[0] })
      ] }),
      l.includes("check_command") && s("check_command"),
      l.includes("page_command") && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        /* @__PURE__ */ (0, g.jsx)("h4", { children: "How its app is run" }),
        /* @__PURE__ */ (0, g.jsx)(Zt, { children: "Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these." }),
        L.APP.map(s)
      ] }),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "For a walkthrough's pictures" }),
      s("page_data"),
      s("page_listen"),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "Only for agents in a terminal" }),
      /* @__PURE__ */ (0, g.jsx)(Zt, { children: "No agent of this app goes by these." }),
      /* @__PURE__ */ (0, g.jsx)(Ls, { scope: e, field: "install_dependencies", label: "Install dependencies in each new worktree", about: n?.about.setup ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        "This app gets its copies ready with ",
        /* @__PURE__ */ (0, g.jsx)("code", { children: n.about.setup }),
        "."
      ] }) : "This app uses the command that you say yes to." }),
      /* @__PURE__ */ (0, g.jsx)(Ls, { scope: e, field: "copy_env_files", label: "Copy .env files into each new worktree", about: "This app never does: they stay out of an agent's folder." }),
      /* @__PURE__ */ (0, g.jsx)(
        Ls,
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
var Km = (t, e) => /* @__PURE__ */ (0, g.jsx)(yt, { "data-f": `jump${t}`, onClick: () => document.querySelector(`#at-${t}`)?.scrollIntoView({ block: "start" }), children: e }), $1 = ({ id: t }) => /* @__PURE__ */ (0, g.jsx)(ze, { children: /* @__PURE__ */ (0, g.jsx)("p", { children: /* @__PURE__ */ (0, g.jsx)(yt, { "data-f": "tohealth", onClick: () => {
  location.hash = F1.address(t);
}, children: "Health: tests, time and old folders \u203A" }) }) });
function K1(t, e, a) {
  let l = L.onIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    (!a.why_not || l) && /* @__PURE__ */ (0, g.jsx)(z2, { context: t, id: e, name: L.nameOf(e), ask: L.leadOf(e, l), asked: !!L.askedOf(e) }),
    /* @__PURE__ */ (0, g.jsx)(O2, { context: t, id: e })
  ] });
}
var J1 = (t, e) => /* @__PURE__ */ (0, g.jsx)(ze, { title: "How it's set up", id: "at-setup", children: C2(t, e) });
function P1({ context: t, id: e }) {
  let a = L.told.get(e);
  if (!a) return /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: L.ui.trouble || "Looking at it." });
  if (a.why_not) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: a.why_not }),
    /* @__PURE__ */ (0, g.jsx)($1, { id: e }),
    K1(t, e, a),
    J1(t, e)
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
      Km("work", "Work"),
      Km("setup", "How it's set up"),
      Km("more", "More settings")
    ] }),
    /* @__PURE__ */ (0, g.jsxs)(ze, { children: [
      /* @__PURE__ */ (0, g.jsx)(Sl, { scope: e, field: "stays", label: "Its work", options: [["yes", "stays on this laptop"], ["no", a.on_github ? "goes to GitHub" : "may be pushed", !a.may_leave]], about: !a.may_leave && "It has no copy anywhere else." }),
      a.gone && l && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            fa.main,
            Xa(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)(Jm, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(bl, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(Zt, { children: /* @__PURE__ */ (0, g.jsx)("b", { children: `It was ${a.gone}, which isn't there any more. Choose where finished work goes.` }) })
      ] }),
      /* @__PURE__ */ (0, g.jsx)(
        Sl,
        {
          scope: e,
          field: "tickets",
          label: "Its tickets",
          options: [["files", "files on this laptop", !a.has_gh && n], ["github", "GitHub Issues", !a.has_gh]],
          about: [!a.has_gh && "GitHub Issues need gh, which isn't on this laptop or doesn't run.", "Tickets it has now stay where they are. It counts at once."]
        }
      ),
      n && /* @__PURE__ */ (0, g.jsx)(ei, { context: t, scope: e, field: "tickets_repo", label: fa.tickets_repo })
    ] }),
    /* @__PURE__ */ (0, g.jsx)($1, { id: e }),
    K1(t, e, a),
    J1(t, e),
    /* @__PURE__ */ (0, g.jsx)(_2, { context: t, id: e })
  ] });
}

// screens/settings/screen.jsx
var H = k(U(), 1), { LAPTOP: ai, LIST: Im } = j, tb = (t, e) => `${Im}/${t}${e ? `/${encodeURIComponent(e)}` : ""}`, eb = (t) => /* @__PURE__ */ (0, H.jsx)("ul", { children: t.map((e, a) => /* @__PURE__ */ (0, H.jsxs)("li", { children: [
  e.what,
  e.now && /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
    ": ",
    /* @__PURE__ */ (0, H.jsx)("span", { className: "muted", children: e.was }),
    " \u2192 ",
    /* @__PURE__ */ (0, H.jsx)("b", { children: e.now })
  ] })
] }, a)) }), Gs = (t) => j.narrow() && t.length > 1 ? /* @__PURE__ */ (0, H.jsxs)("details", { open: j.ui.listOpen, onToggle: (e) => {
  j.ui.listOpen = e.target.open;
}, children: [
  /* @__PURE__ */ (0, H.jsx)("summary", { children: `${t.length} changes` }),
  eb(t)
] }) : eb(t), Wm = (t) => /* @__PURE__ */ (0, H.jsx)("p", { className: "trouble", role: "alert", children: t });
function A2(t) {
  let { asking: e, saved: a, saving: l, trouble: n, failed: u, wrong: i, elsewhere: o } = j.ui, c = t.down;
  if (e) {
    let [h, ...b] = e.question.split(`
`).sort((R, m) => m.endsWith("?") - R.endsWith("?")), T = j.pending();
    return /* @__PURE__ */ (0, H.jsx)("div", { className: "savebar", role: "group", "aria-label": h, children: /* @__PURE__ */ (0, H.jsxs)("div", { className: "confirm", children: [
      /* @__PURE__ */ (0, H.jsx)("h3", { tabIndex: -1, children: `${j.nameOf(e.scope)}: ${h}` }),
      b.map((R) => /* @__PURE__ */ (0, H.jsx)("p", { children: R }, R)),
      a && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Already saved:" }),
        Gs(a.list)
      ] }),
      T.length > 0 && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Yes saves:" }),
        Gs(T)
      ] }),
      /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, H.jsx)(_, { variant: "needs", "data-f": "agree", disabled: c, onClick: j.agree, children: "Yes, and save" }),
        /* @__PURE__ */ (0, H.jsx)(_, { "data-f": "goback", onClick: j.goBack, children: "No, go back" })
      ] })
    ] }) });
  }
  let s = j.pending(), f = Object.values(i).reduce((h, b) => h + Object.keys(b).length, 0);
  if (!s.length && !a && !n && !u && !o.size) return null;
  let p = Object.keys(i).filter((h) => i[h].tickets?.includes("Change this once")).map(j.nameOf), d = c || u || n || o.size > 0 || f > 0 || s.length > 0;
  return /* @__PURE__ */ (0, H.jsx)("div", { className: "savebar", children: /* @__PURE__ */ (0, H.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, H.jsxs)("div", { className: "said", children: [
      a && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        /* @__PURE__ */ (0, H.jsxs)("p", { children: [
          /* @__PURE__ */ (0, H.jsx)("b", { children: "Saved." }),
          ` ${j.whenItCounts(a.list)} ${j.besides(a.list)}`,
          " ",
          /* @__PURE__ */ (0, H.jsx)(yt, { "data-f": "closesaved", onClick: j.closeSaved, children: "Close" })
        ] }),
        Gs(a.list)
      ] }),
      d && /* @__PURE__ */ (0, H.jsxs)("div", { children: [
        c && Wm("ae isn't running. What you changed stays here, and can be saved once it's back."),
        u && !c && Wm(`Not saved. ${u}`),
        n && !c && Wm(`ae couldn't read them. ${n}`),
        [...o].map(([h, b]) => /* @__PURE__ */ (0, H.jsxs)("p", { className: "trouble", role: "alert", children: [
          `${h === ai ? "" : `${j.nameOf(h)}: `}${b} `,
          /* @__PURE__ */ (0, H.jsx)(yt, { "data-f": `read${h}`, onClick: () => j.readAgain(h), children: "Read them again" })
        ] }, h)),
        f > 0 && /* @__PURE__ */ (0, H.jsx)("p", { className: "trouble", children: p.length ? `Not saved. ${p.join(" and ")}: its tickets can't move yet. Why is under \u201CIts tickets\u201D.` : "Not saved. Put right what's marked, and save again." }),
        s.length > 0 && /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
          /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "Not saved yet:" }),
          Gs(s)
        ] })
      ] })
    ] }),
    s.length > 0 && /* @__PURE__ */ (0, H.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, H.jsx)(_, { variant: "quiet", "data-f": "putback", disabled: l, onClick: j.putBack, children: "Put it back" }),
      /* @__PURE__ */ (0, H.jsx)(_, { variant: "go", "data-f": "savesettings", disabled: l || c || o.size > 0, onClick: () => j.save(), children: l ? "Saving..." : "Save" })
    ] })
  ] }) });
}
var ab = (t) => [...j.edits].some(([e, a]) => e === ai && Object.keys(a).some((l) => (/^(projects_folder|agents_at_once)$/.test(l) ? "general" : "tools") === t));
function D2(t) {
  if (t === "general") return Fm.trouble() ? `Light or dark, ${Fm.trouble()}, this laptop` : "Light or dark, alerts, this laptop";
  if (t === "phone") return "Use ae from your phone";
  if (!j.told.get(ai)) return "";
  let a = j.toolOf("codex")?.there ? j.valueOf(ai, "reviewers").split(",")[0] : "claude";
  return `${j.labelOf(j.valueOf(ai, "tool"))} builds, ${j.labelOf(a)} reviews`;
}
function M2(t, e) {
  return e.id === "projects" ? t.down && !j.told.has(e.project) ? /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "ae isn't running." }) : /* @__PURE__ */ (0, H.jsx)(P1, { context: t, id: e.project }) : e.id === "phone" ? /* @__PURE__ */ (0, H.jsx)(V1, { context: t }) : j.told.get(ai) ? e.id === "tools" ? /* @__PURE__ */ (0, H.jsx)(X1, {}) : /* @__PURE__ */ (0, H.jsx)(Q1, { context: t }) : /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: t.down ? "ae isn't running." : j.ui.trouble || "Looking at what's on this laptop." });
}
function lb({ context: t, at: e, back: a }) {
  let l = [...t.kept.projects.values()], n = () => Ya(t, Im), u = A2(t), i = (c, s, f, p, d, h) => /* @__PURE__ */ (0, H.jsx)(
    Ue,
    {
      id: c,
      name: f,
      why: d ? `${p ? `${p} \xB7 ` : ""}not saved` : p,
      tone: "muted",
      "data-f": s,
      mark: d ? /* @__PURE__ */ (0, H.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }) : void 0,
      current: h === location.hash,
      onOpen: () => tn(t, Im, h)
    },
    c
  ), o = null;
  if (e.id) {
    let c = e.id !== "projects" || t.kept.projects.has(e.project), s = e.id === "projects" ? j.nameOf(e.project) : j.SECTIONS[e.id], f = e.id === "projects" ? j.edits.has(e.project) : ab(e.id);
    o = /* @__PURE__ */ (0, H.jsx)(me, { label: s || "Settings", title: /* @__PURE__ */ (0, H.jsx)("span", { tabIndex: -1, "data-f": "setitle", children: s || "Settings" }), aside: f && /* @__PURE__ */ (0, H.jsx)(Rs, {}), onClose: n, foot: u, children: /* @__PURE__ */ (0, H.jsx)("div", { className: "lp-form", "data-f": `settings:${e.id}/${e.project}`, inert: j.ui.saving, children: c ? M2(t, e) : t.ready && /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "This project isn't here." }) }) }, `${e.id}/${e.project}`);
  }
  return /* @__PURE__ */ (0, H.jsxs)(
    Ke,
    {
      name: "settings",
      side: he,
      kind: "settings",
      usual: "half",
      banner: sa(t),
      opened: o,
      foot: !o && u,
      head: /* @__PURE__ */ (0, H.jsxs)(H.Fragment, { children: [
        /* @__PURE__ */ (0, H.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "setback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, H.jsx)("h1", { tabIndex: -1, children: "Settings" })
      ] }),
      children: [
        /* @__PURE__ */ (0, H.jsx)(Te, { title: "This laptop", children: Object.entries(j.SECTIONS).map(([c, s]) => i(c, `sec:${c}`, s, D2(c), ab(c), tb(c))) }),
        /* @__PURE__ */ (0, H.jsx)(Te, { title: "Projects", children: l.map((c) => i(`project:${c.id}`, `set${c.id}`, c.name, j.standing(c.id), j.edits.has(c.id), tb("projects", c.id))) }),
        !l.length && t.ready && /* @__PURE__ */ (0, H.jsx)("p", { className: "muted", children: "There are no projects yet." })
      ]
    }
  );
}

// screens/index.jsx
var Na = k(U(), 1);
import * as nb from "../settings.js";
var B2 = ["now", "chats", "decided", "health", "new", "plan", "settings"], Iz = _m, Pz = cn, rn = null;
function tO(t, e) {
  if (rn && rn.host !== t && (rn.root.unmount(), rn = null), !t) return;
  rn ||= { host: t, root: (0, Pm.createRoot)(t) };
  let a = dl(() => e(ks));
  globalThis.redraw.around(t, () => (0, Xs.flushSync)(() => rn.root.render(/* @__PURE__ */ (0, Na.jsx)("div", { className: "app", children: /* @__PURE__ */ (0, Na.jsx)(P0, { view: a }) })))), t.querySelector("header h1")?.setAttribute("tabindex", "-1"), ub(t);
}
var ub = (t) => t.dispatchEvent?.(new CustomEvent("redraw:done", { bubbles: !0 }));
function eO(t, e) {
  return t[e] ? (globalThis.redraw.around(rn.host, () => (0, Xs.flushSync)(t[e])), ub(rn.host), !0) : !1;
}
var li = null, Qs = null, ko = "";
function aO(t, e, a) {
  let l = B2.includes(e.view) ? e.view : "";
  if (li || (li = document.getElementById("screens")), l !== ko && (ko === "plan" && (Mm(), document.body.classList.remove("selecting")), ko === "decided" && a1(), ko === "new" && p1(), ko = l), li.hidden = !l, !l && !Qs) return;
  Qs || (Qs = (0, Pm.createRoot)(li)), l === "plan" && Bm(t, e.project, e.open);
  let n = l && /* @__PURE__ */ (0, Na.jsx)("div", { className: "app", children: l === "now" ? /* @__PURE__ */ (0, Na.jsx)(I0, { context: t, view: a.now }) : l === "chats" ? /* @__PURE__ */ (0, Na.jsx)(e1, { context: t, view: a.chats }) : l === "plan" ? /* @__PURE__ */ (0, Na.jsx)(L1, { project: e.project, needs: a.needs }) : l === "health" ? /* @__PURE__ */ (0, Na.jsx)(o1, { context: t, at: e, back: a.back }) : l === "decided" ? /* @__PURE__ */ (0, Na.jsx)(l1, { context: t, at: e }) : l === "settings" ? /* @__PURE__ */ (0, Na.jsx)(lb, { context: t, at: e, back: a.settingsBack }) : /* @__PURE__ */ (0, Na.jsx)(h1, { context: t, back: a.newBack }) });
  globalThis.redraw.around(li, () => (0, Xs.flushSync)(() => Qs.render(n || null)));
}
function lO(t, e) {
  let { ui: a } = Hm;
  if (e.view === "plan") {
    if (a.edit || a.panel || a.picking || a.answering) a.edit = a.panel = a.picking = a.answering = null;
    else if (a.open) {
      gl();
      return;
    } else if (a.picked.size) a.picked.clear();
    else return;
    t.draw();
    return;
  }
  if (e.view === "settings") {
    if (nb.shutAsk()) return;
    if (!e.id) {
      location.hash = "#now";
      return;
    }
  }
  li?.querySelector(".pane .head .back")?.click?.();
}
export {
  B2 as VIEWS,
  eO as again,
  tO as chat,
  aO as draw,
  lO as escape,
  Iz as focusNew,
  Pz as stale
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
