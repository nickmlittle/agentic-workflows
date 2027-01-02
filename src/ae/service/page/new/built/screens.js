var ub = Object.create;
var Xs = Object.defineProperty;
var ib = Object.getOwnPropertyDescriptor;
var ob = Object.getOwnPropertyNames;
var cb = Object.getPrototypeOf, sb = Object.prototype.hasOwnProperty;
var ba = (t, e) => () => {
  try {
    return e || t((e = { exports: {} }).exports, e), e.exports;
  } catch (a) {
    throw e = 0, a;
  }
}, fb = (t, e) => {
  for (var a in e)
    Xs(t, a, { get: e[a], enumerable: !0 });
}, rb = (t, e, a, l) => {
  if (e && typeof e == "object" || typeof e == "function")
    for (let n of ob(e))
      !sb.call(t, n) && n !== a && Xs(t, n, { get: () => e[n], enumerable: !(l = ib(e, n)) || l.enumerable });
  return t;
};
var O = (t, e, a) => (a = t != null ? ub(cb(t)) : {}, rb(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  e || !t || !t.__esModule ? Xs(a, "default", { value: t, enumerable: !0 }) : a,
  t
));

// node_modules/react/cjs/react.production.js
var hh = ba((Q) => {
  "use strict";
  var $s = /* @__PURE__ */ Symbol.for("react.transitional.element"), db = /* @__PURE__ */ Symbol.for("react.portal"), mb = /* @__PURE__ */ Symbol.for("react.fragment"), hb = /* @__PURE__ */ Symbol.for("react.strict_mode"), pb = /* @__PURE__ */ Symbol.for("react.profiler"), vb = /* @__PURE__ */ Symbol.for("react.consumer"), gb = /* @__PURE__ */ Symbol.for("react.context"), yb = /* @__PURE__ */ Symbol.for("react.forward_ref"), bb = /* @__PURE__ */ Symbol.for("react.suspense"), Sb = /* @__PURE__ */ Symbol.for("react.memo"), ih = /* @__PURE__ */ Symbol.for("react.lazy"), Nb = /* @__PURE__ */ Symbol.for("react.activity"), wb = /* @__PURE__ */ Symbol.for("react.view_transition"), ah = Symbol.iterator;
  function Tb(t) {
    return t === null || typeof t != "object" ? null : (t = ah && t[ah] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var oh = {
    isMounted: function() {
      return !1;
    },
    enqueueForceUpdate: function() {
    },
    enqueueReplaceState: function() {
    },
    enqueueSetState: function() {
    }
  }, ch = Object.assign, sh = {};
  function Vn(t, e, a) {
    this.props = t, this.context = e, this.refs = sh, this.updater = a || oh;
  }
  Vn.prototype.isReactComponent = {};
  Vn.prototype.setState = function(t, e) {
    if (typeof t != "object" && typeof t != "function" && t != null)
      throw Error(
        "takes an object of state variables to update or a function which returns an object of state variables."
      );
    this.updater.enqueueSetState(this, t, e, "setState");
  };
  Vn.prototype.forceUpdate = function(t) {
    this.updater.enqueueForceUpdate(this, t, "forceUpdate");
  };
  function fh() {
  }
  fh.prototype = Vn.prototype;
  function Ks(t, e, a) {
    this.props = t, this.context = e, this.refs = sh, this.updater = a || oh;
  }
  var Js = Ks.prototype = new fh();
  Js.constructor = Ks;
  ch(Js, Vn.prototype);
  Js.isPureReactComponent = !0;
  var lh = Array.isArray;
  function Zs() {
  }
  var St = { H: null, A: null, T: null, S: null }, rh = Object.prototype.hasOwnProperty;
  function Ws(t, e, a) {
    var l = a.ref;
    return {
      $$typeof: $s,
      type: t,
      key: e,
      ref: l !== void 0 ? l : null,
      props: a
    };
  }
  function Eb(t, e) {
    return Ws(t.type, e, t.props);
  }
  function Fs(t) {
    return typeof t == "object" && t !== null && t.$$typeof === $s;
  }
  function zb(t) {
    var e = { "=": "=0", ":": "=2" };
    return "$" + t.replace(/[=:]/g, function(a) {
      return e[a];
    });
  }
  var nh = /\/+/g;
  function Vs(t, e) {
    return typeof t == "object" && t !== null && t.key != null ? zb("" + t.key) : e.toString(36);
  }
  function Ob(t) {
    switch (t.status) {
      case "fulfilled":
        return t.value;
      case "rejected":
        throw t.reason;
      default:
        switch (typeof t.status == "string" ? t.then(Zs, Zs) : (t.status = "pending", t.then(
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
  function Xn(t, e, a, l, n) {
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
            case $s:
            case db:
              i = !0;
              break;
            case ih:
              return i = t._init, Xn(
                i(t._payload),
                e,
                a,
                l,
                n
              );
          }
      }
    if (i)
      return n = n(t), i = l === "" ? "." + Vs(t, 0) : l, lh(n) ? (a = "", i != null && (a = i.replace(nh, "$&/") + "/"), Xn(n, e, a, "", function(s) {
        return s;
      })) : n != null && (Fs(n) && (n = Eb(
        n,
        a + (n.key == null || t && t.key === n.key ? "" : ("" + n.key).replace(
          nh,
          "$&/"
        ) + "/") + i
      )), e.push(n)), 1;
    i = 0;
    var o = l === "" ? "." : l + ":";
    if (lh(t))
      for (var c = 0; c < t.length; c++)
        l = t[c], u = o + Vs(l, c), i += Xn(
          l,
          e,
          a,
          u,
          n
        );
    else if (c = Tb(t), typeof c == "function")
      for (t = c.call(t), c = 0; !(l = t.next()).done; )
        l = l.value, u = o + Vs(l, c++), i += Xn(
          l,
          e,
          a,
          u,
          n
        );
    else if (u === "object") {
      if (typeof t.then == "function")
        return Xn(
          Ob(t),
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
  function Oo(t, e, a) {
    if (t == null) return t;
    var l = [], n = 0;
    return Xn(t, l, "", "", function(u) {
      return e.call(a, u, n++);
    }), l;
  }
  function kb(t) {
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
  var uh = typeof reportError == "function" ? reportError : function(t) {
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
  function dh(t) {
    var e = St.T, a = {};
    a.types = e !== null ? e.types : null, St.T = a;
    try {
      var l = t(), n = St.S;
      n !== null && n(a, l), typeof l == "object" && l !== null && typeof l.then == "function" && l.then(Zs, uh);
    } catch (u) {
      uh(u);
    } finally {
      e !== null && a.types !== null && (e.types = a.types), St.T = e;
    }
  }
  function mh(t) {
    var e = St.T;
    if (e !== null) {
      var a = e.types;
      a === null ? e.types = [t] : a.indexOf(t) === -1 && a.push(t);
    } else dh(mh.bind(null, t));
  }
  var Cb = {
    map: Oo,
    forEach: function(t, e, a) {
      Oo(
        t,
        function() {
          e.apply(this, arguments);
        },
        a
      );
    },
    count: function(t) {
      var e = 0;
      return Oo(t, function() {
        e++;
      }), e;
    },
    toArray: function(t) {
      return Oo(t, function(e) {
        return e;
      }) || [];
    },
    only: function(t) {
      if (!Fs(t))
        throw Error(
          "React.Children.only expected to receive a single React element child."
        );
      return t;
    }
  };
  Q.Activity = Nb;
  Q.Children = Cb;
  Q.Component = Vn;
  Q.Fragment = mb;
  Q.Profiler = pb;
  Q.PureComponent = Ks;
  Q.StrictMode = hb;
  Q.Suspense = bb;
  Q.ViewTransition = wb;
  Q.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = St;
  Q.__COMPILER_RUNTIME = {
    __proto__: null,
    c: function(t) {
      return St.H.useMemoCache(t);
    }
  };
  Q.addTransitionType = mh;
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
    var l = ch({}, t.props), n = t.key;
    if (e != null)
      for (u in e.key !== void 0 && (n = "" + e.key), e)
        !rh.call(e, u) || u === "key" || u === "__self" || u === "__source" || u === "ref" && e.ref === void 0 || (l[u] = e[u]);
    var u = arguments.length - 2;
    if (u === 1) l.children = a;
    else if (1 < u) {
      for (var i = Array(u), o = 0; o < u; o++)
        i[o] = arguments[o + 2];
      l.children = i;
    }
    return Ws(t.type, n, l);
  };
  Q.createContext = function(t) {
    return t = {
      $$typeof: gb,
      _currentValue: t,
      _currentValue2: t,
      _threadCount: 0,
      Provider: null,
      Consumer: null
    }, t.Provider = t, t.Consumer = {
      $$typeof: vb,
      _context: t
    }, t;
  };
  Q.createElement = function(t, e, a) {
    var l, n = {}, u = null;
    if (e != null)
      for (l in e.key !== void 0 && (u = "" + e.key), e)
        rh.call(e, l) && l !== "key" && l !== "__self" && l !== "__source" && (n[l] = e[l]);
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
    return Ws(t, u, n);
  };
  Q.createRef = function() {
    return { current: null };
  };
  Q.forwardRef = function(t) {
    return { $$typeof: yb, render: t };
  };
  Q.isValidElement = Fs;
  Q.lazy = function(t) {
    return {
      $$typeof: ih,
      _payload: { _status: -1, _result: t },
      _init: kb
    };
  };
  Q.memo = function(t, e) {
    return {
      $$typeof: Sb,
      type: t,
      compare: e === void 0 ? null : e
    };
  };
  Q.startTransition = dh;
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
var jt = ba((B2, ph) => {
  "use strict";
  ph.exports = hh();
});

// node_modules/react-dom/cjs/react-dom.production.js
var yh = ba((ne) => {
  "use strict";
  var _b = jt();
  function gh(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function yl() {
  }
  var me = {
    d: {
      f: yl,
      r: function() {
        throw Error(gh(522));
      },
      D: yl,
      C: yl,
      L: yl,
      m: yl,
      X: yl,
      S: yl,
      M: yl
    },
    p: 0,
    findDOMNode: null
  }, Ab = /* @__PURE__ */ Symbol.for("react.portal"), Db = /* @__PURE__ */ Symbol.for("react.recoverable"), vh = /* @__PURE__ */ Symbol.for("react.optimistic_key");
  function Mb(t, e, a) {
    var l = 3 < arguments.length && arguments[3] !== void 0 ? arguments[3] : null;
    return {
      $$typeof: Ab,
      key: l == null ? null : l === vh ? vh : "" + l,
      children: t,
      containerInfo: e,
      implementation: a
    };
  }
  var ai = _b.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
  function ko(t, e) {
    if (t === "font") return "";
    if (typeof e == "string")
      return e === "use-credentials" ? e : "";
  }
  ne.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE = me;
  ne.browser = function(t) {
    return { $$typeof: Db, _reason: t };
  };
  ne.createPortal = function(t, e) {
    var a = 2 < arguments.length && arguments[2] !== void 0 ? arguments[2] : null;
    if (!e || e.nodeType !== 1 && e.nodeType !== 9 && e.nodeType !== 11)
      throw Error(gh(299));
    return Mb(t, e, null, a);
  };
  ne.flushSync = function(t) {
    var e = ai.T, a = me.p;
    try {
      if (ai.T = null, me.p = 2, t) return t();
    } finally {
      ai.T = e, me.p = a, me.d.f();
    }
  };
  ne.preconnect = function(t, e) {
    typeof t == "string" && (e ? (e = e.crossOrigin, e = typeof e == "string" ? e === "use-credentials" ? e : "" : void 0) : e = null, me.d.C(t, e));
  };
  ne.prefetchDNS = function(t) {
    typeof t == "string" && me.d.D(t);
  };
  ne.preinit = function(t, e) {
    if (typeof t == "string" && e && typeof e.as == "string") {
      var a = e.as, l = ko(a, e.crossOrigin), n = typeof e.integrity == "string" ? e.integrity : void 0, u = typeof e.fetchPriority == "string" ? e.fetchPriority : void 0;
      a === "style" ? me.d.S(
        t,
        typeof e.precedence == "string" ? e.precedence : void 0,
        {
          crossOrigin: l,
          integrity: n,
          fetchPriority: u
        }
      ) : a === "script" && me.d.X(t, {
        crossOrigin: l,
        integrity: n,
        fetchPriority: u,
        nonce: typeof e.nonce == "string" ? e.nonce : void 0
      });
    }
  };
  ne.preinitModule = function(t, e) {
    if (typeof t == "string")
      if (typeof e == "object" && e !== null) {
        if (e.as == null || e.as === "script") {
          var a = ko(
            e.as,
            e.crossOrigin
          );
          me.d.M(t, {
            crossOrigin: a,
            integrity: typeof e.integrity == "string" ? e.integrity : void 0,
            nonce: typeof e.nonce == "string" ? e.nonce : void 0,
            fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
          });
        }
      } else e == null && me.d.M(t);
  };
  ne.preload = function(t, e) {
    if (typeof t == "string" && typeof e == "object" && e !== null && typeof e.as == "string") {
      var a = e.as, l = ko(a, e.crossOrigin);
      me.d.L(t, a, {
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
  ne.preloadModule = function(t, e) {
    if (typeof t == "string")
      if (e) {
        var a = ko(e.as, e.crossOrigin);
        me.d.m(t, {
          as: typeof e.as == "string" && e.as !== "script" ? e.as : void 0,
          crossOrigin: a,
          integrity: typeof e.integrity == "string" ? e.integrity : void 0,
          nonce: typeof e.nonce == "string" ? e.nonce : void 0,
          fetchPriority: typeof e.fetchPriority == "string" ? e.fetchPriority : void 0
        });
      } else me.d.m(t);
  };
  ne.requestFormReset = function(t) {
    me.d.r(t);
  };
  ne.unstable_batchedUpdates = function(t, e) {
    return t(e);
  };
  ne.useFormState = function(t, e, a) {
    return ai.H.useFormState(t, e, a);
  };
  ne.useFormStatus = function() {
    return ai.H.useHostTransitionStatus();
  };
  ne.version = "19.3.1";
});

// node_modules/react-dom/index.js
var Co = ba((U2, Sh) => {
  "use strict";
  function bh() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(bh);
      } catch (t) {
        console.error(t);
      }
  }
  bh(), Sh.exports = yh();
});

// node_modules/scheduler/cjs/scheduler.production.js
var Ah = ba((Ct) => {
  "use strict";
  function Ps(t, e) {
    var a = t.length;
    t.push(e);
    t: for (; 0 < a; ) {
      var l = a - 1 >>> 1, n = t[l];
      if (0 < _o(n, e))
        t[l] = e, t[a] = n, a = l;
      else break t;
    }
  }
  function Sa(t) {
    return t.length === 0 ? null : t[0];
  }
  function Do(t) {
    if (t.length === 0) return null;
    var e = t[0], a = t.pop();
    if (a !== e) {
      t[0] = a;
      t: for (var l = 0, n = t.length, u = n >>> 1; l < u; ) {
        var i = 2 * (l + 1) - 1, o = t[i], c = i + 1, s = t[c];
        if (0 > _o(o, a))
          c < n && 0 > _o(s, o) ? (t[l] = s, t[c] = a, l = c) : (t[l] = o, t[i] = a, l = i);
        else if (c < n && 0 > _o(s, a))
          t[l] = s, t[c] = a, l = c;
        else break t;
      }
    }
    return e;
  }
  function _o(t, e) {
    var a = t.sortIndex - e.sortIndex;
    return a !== 0 ? a : t.id - e.id;
  }
  Ct.unstable_now = void 0;
  typeof performance == "object" && typeof performance.now == "function" ? (Nh = performance, Ct.unstable_now = function() {
    return Nh.now();
  }) : (Is = Date, wh = Is.now(), Ct.unstable_now = function() {
    return Is.now() - wh;
  });
  var Nh, Is, wh, Xa = [], bl = [], Bb = 1, Ze = null, ue = 3, tf = !1, li = !1, ni = !1, ef = !1, zh = typeof setTimeout == "function" ? setTimeout : null, Oh = typeof clearTimeout == "function" ? clearTimeout : null, Th = typeof setImmediate < "u" ? setImmediate : null;
  function Ao(t) {
    for (var e = Sa(bl); e !== null; ) {
      if (e.callback === null) Do(bl);
      else if (e.startTime <= t)
        Do(bl), e.sortIndex = e.expirationTime, Ps(Xa, e);
      else break;
      e = Sa(bl);
    }
  }
  function af(t) {
    if (ni = !1, Ao(t), !li)
      if (Sa(Xa) !== null)
        li = !0, Zn || (Zn = !0, ii());
      else {
        var e = Sa(bl);
        e !== null && lf(af, e.startTime - t);
      }
  }
  var Zn = !1, ui = -1, kh = 5, Ch = -1;
  function _h() {
    return ef ? !0 : !(Ct.unstable_now() - Ch < kh);
  }
  function Eh() {
    if (ef = !1, Zn) {
      var t = Ct.unstable_now();
      Ch = t;
      var e = !0;
      try {
        t: {
          li = !1, ni && (ni = !1, Oh(ui), ui = -1), tf = !0;
          var a = ue;
          try {
            e: {
              for (Ao(t), Ze = Sa(Xa); Ze !== null && !(Ze.expirationTime > t && _h()); ) {
                var l = Ze.callback;
                if (typeof l == "function") {
                  Ze.callback = null, ue = Ze.priorityLevel;
                  var n = l(
                    Ze.expirationTime <= t
                  );
                  if (t = Ct.unstable_now(), typeof n == "function") {
                    Ze.callback = n, Ao(t), e = !0;
                    break e;
                  }
                  Ze === Sa(Xa) && Do(Xa), Ao(t);
                } else Do(Xa);
                Ze = Sa(Xa);
              }
              if (Ze !== null) e = !0;
              else {
                var u = Sa(bl);
                u !== null && lf(
                  af,
                  u.startTime - t
                ), e = !1;
              }
            }
            break t;
          } finally {
            Ze = null, ue = a, tf = !1;
          }
          e = void 0;
        }
      } finally {
        e ? ii() : Zn = !1;
      }
    }
  }
  var ii;
  typeof Th == "function" ? ii = function() {
    Th(Eh);
  } : ii = function() {
    zh(Eh, 0);
  };
  var H2, x2;
  function lf(t, e) {
    ui = zh(function() {
      t(Ct.unstable_now());
    }, e);
  }
  Ct.unstable_IdlePriority = 5;
  Ct.unstable_ImmediatePriority = 1;
  Ct.unstable_LowPriority = 4;
  Ct.unstable_NormalPriority = 3;
  Ct.unstable_Profiling = null;
  Ct.unstable_UserBlockingPriority = 2;
  Ct.unstable_cancelCallback = function(t) {
    t.callback = null;
  };
  Ct.unstable_forceFrameRate = function(t) {
    0 > t || 125 < t ? console.error(
      "forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"
    ) : kh = 0 < t ? Math.floor(1e3 / t) : 5;
  };
  Ct.unstable_getCurrentPriorityLevel = function() {
    return ue;
  };
  Ct.unstable_next = function(t) {
    switch (ue) {
      case 1:
      case 2:
      case 3:
        var e = 3;
        break;
      default:
        e = ue;
    }
    var a = ue;
    ue = e;
    try {
      return t();
    } finally {
      ue = a;
    }
  };
  Ct.unstable_requestPaint = function() {
    ef = !0;
  };
  Ct.unstable_runWithPriority = function(t, e) {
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
    var a = ue;
    ue = t;
    try {
      return e();
    } finally {
      ue = a;
    }
  };
  Ct.unstable_scheduleCallback = function(t, e, a) {
    var l = Ct.unstable_now();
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
      id: Bb++,
      callback: e,
      priorityLevel: t,
      startTime: a,
      expirationTime: n,
      sortIndex: -1
    }, a > l ? (t.sortIndex = a, Ps(bl, t), Sa(Xa) === null && t === Sa(bl) && (ni ? (Oh(ui), ui = -1) : ni = !0, lf(af, a - l))) : (t.sortIndex = n, Ps(Xa, t), li || tf || (li = !0, Zn || (Zn = !0, ii()))), t;
  };
  Ct.unstable_shouldYield = _h;
  Ct.unstable_wrapCallback = function(t) {
    var e = ue;
    return function() {
      var a = ue;
      ue = e;
      try {
        return t.apply(this, arguments);
      } finally {
        ue = a;
      }
    };
  };
});

// node_modules/scheduler/index.js
var Mh = ba((L2, Dh) => {
  "use strict";
  Dh.exports = Ah();
});

// node_modules/react-dom/cjs/react-dom-client.production.js
var y0 = ba((ds) => {
  "use strict";
  var Qt = Mh(), gv = jt(), Rb = Co();
  function N(t) {
    var e = "https://react.dev/errors/" + t;
    if (1 < arguments.length) {
      e += "?args[]=" + encodeURIComponent(arguments[1]);
      for (var a = 2; a < arguments.length; a++)
        e += "&args[]=" + encodeURIComponent(arguments[a]);
    }
    return "Minified React error #" + t + "; visit " + e + " for the full message or use the non-minified dev environment for full errors and additional helpful warnings.";
  }
  function yv(t) {
    return !(!t || t.nodeType !== 1 && t.nodeType !== 9 && t.nodeType !== 11);
  }
  function $i(t) {
    for (var e = t, a = e; a && !a.alternate; )
      e = a, (e.flags & 4098) !== 0 && (t = e.return), a = e.return;
    for (; e.return; ) e = e.return;
    return e.tag === 3 ? t : null;
  }
  function bv(t) {
    if (t.tag === 13) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Sv(t) {
    if (t.tag === 31) {
      var e = t.memoizedState;
      if (e === null && (t = t.alternate, t !== null && (e = t.memoizedState)), e !== null) return e.dehydrated;
    }
    return null;
  }
  function Bh(t) {
    if ($i(t) !== t)
      throw Error(N(188));
  }
  function Ub(t) {
    var e = t.alternate;
    if (!e) {
      if (e = $i(t), e === null) throw Error(N(188));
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
          if (u === a) return Bh(n), t;
          if (u === l) return Bh(n), e;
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
  function Nv(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t;
    for (t = t.child; t !== null; ) {
      if (e = Nv(t), e !== null) return e;
      t = t.sibling;
    }
    return null;
  }
  function ke(t, e, a, l, n, u) {
    for (; t !== null; ) {
      if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && a(t, l, n, u) || (t.tag !== 22 || t.memoizedState === null) && (e || t.tag !== 5 && t.tag !== 27) && ke(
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
  function _n(t) {
    for (t = t.return; t !== null; ) {
      if (t.tag === 3 || t.tag === 5 || t.tag === 27) return t;
      t = t.return;
    }
    return null;
  }
  function Rh(t) {
    var e = !1;
    for (t = t.return; t !== null && (t.tag === 4 && (e = !0), !(t.tag === 3 || t.tag === 5 || t.tag === 27)); )
      t = t.return;
    return e;
  }
  function wv(t) {
    var e = [null, null], a = _n(t);
    return a === null || Tv(
      e,
      t,
      a.child,
      { foundSelf: !1 }
    ), e;
  }
  function Tv(t, e, a, l) {
    for (; a !== null; ) {
      if (a === e) l.foundSelf = !0;
      else if (a.tag === 5 || a.tag === 27 || a.tag === 6) {
        if (l.foundSelf) return t[1] = a, !0;
        t[0] = a;
      } else if ((a.tag !== 22 || a.memoizedState === null) && Tv(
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
  function Gt(t) {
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
  var Pn = null, Hf = null;
  function Hb(t, e, a) {
    return t === a ? !0 : t === e ? (Pn = t, !0) : !1;
  }
  function xb(t, e, a) {
    return t === a ? (Hf = t, !1) : t === e ? (Hf !== null && (Pn = t), !0) : !1;
  }
  function Uh(t) {
    if (t === null) return null;
    do
      t = t === null ? null : t.return;
    while (t && t.tag !== 5 && t.tag !== 27 && t.tag !== 3);
    return t || null;
  }
  function xf(t, e, a) {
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
  var vt = Object.assign, qb = /* @__PURE__ */ Symbol.for("react.element"), Mo = /* @__PURE__ */ Symbol.for("react.transitional.element"), mi = /* @__PURE__ */ Symbol.for("react.portal"), tu = /* @__PURE__ */ Symbol.for("react.fragment"), Ev = /* @__PURE__ */ Symbol.for("react.strict_mode"), qf = /* @__PURE__ */ Symbol.for("react.profiler"), zv = /* @__PURE__ */ Symbol.for("react.consumer"), Oa = /* @__PURE__ */ Symbol.for("react.context"), $r = /* @__PURE__ */ Symbol.for("react.forward_ref"), Lf = /* @__PURE__ */ Symbol.for("react.suspense"), jf = /* @__PURE__ */ Symbol.for("react.suspense_list"), Kr = /* @__PURE__ */ Symbol.for("react.memo"), Tl = /* @__PURE__ */ Symbol.for("react.lazy"), Yf = /* @__PURE__ */ Symbol.for("react.activity"), Lb = /* @__PURE__ */ Symbol.for("react.legacy_hidden"), jb = /* @__PURE__ */ Symbol.for("react.memo_cache_sentinel"), Gf = /* @__PURE__ */ Symbol.for("react.view_transition"), Yb = /* @__PURE__ */ Symbol.for("react.recoverable"), Hh = Symbol.iterator;
  function oi(t) {
    return t === null || typeof t != "object" ? null : (t = Hh && t[Hh] || t["@@iterator"], typeof t == "function" ? t : null);
  }
  var Gb = /* @__PURE__ */ Symbol.for("react.client.reference");
  function Qf(t) {
    if (t == null) return null;
    if (typeof t == "function")
      return t.$$typeof === Gb ? null : t.displayName || t.name || null;
    if (typeof t == "string") return t;
    switch (t) {
      case tu:
        return "Fragment";
      case qf:
        return "Profiler";
      case Ev:
        return "StrictMode";
      case Lf:
        return "Suspense";
      case jf:
        return "SuspenseList";
      case Yf:
        return "Activity";
      case Gf:
        return "ViewTransition";
    }
    if (typeof t == "object")
      switch (t.$$typeof) {
        case mi:
          return "Portal";
        case Oa:
          return t.displayName || "Context";
        case zv:
          return (t._context.displayName || "Context") + ".Consumer";
        case $r:
          var e = t.render;
          return t = t.displayName, t || (t = e.displayName || e.name || "", t = t !== "" ? "ForwardRef(" + t + ")" : "ForwardRef"), t;
        case Kr:
          return e = t.displayName || null, e !== null ? e : Qf(t.type) || "Memo";
        case Tl:
          e = t._payload, t = t._init;
          try {
            return Qf(t(e));
          } catch {
          }
      }
    return null;
  }
  var hi = Array.isArray, G = gv.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, it = Rb.__DOM_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE, vn = {
    pending: !1,
    data: null,
    method: null,
    action: null
  }, Xf = [], eu = -1;
  function Ba(t) {
    return { current: t };
  }
  function Pt(t) {
    0 > eu || (t.current = Xf[eu], Xf[eu] = null, eu--);
  }
  function Tt(t, e) {
    eu++, Xf[eu] = t.current, t.current = e;
  }
  var Aa = Ba(null), Di = Ba(null), Ml = Ba(null), yc = Ba(null);
  function bc(t, e) {
    switch (Tt(Ml, e), Tt(Di, t), Tt(Aa, null), e.nodeType) {
      case 9:
      case 11:
        t = (t = e.documentElement) && (t = t.namespaceURI) ? Wp(t) : 0;
        break;
      default:
        if (t = e.tagName, e = e.namespaceURI)
          e = Wp(e), t = $y(e, t);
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
    Pt(Aa), Tt(Aa, t);
  }
  function Nu() {
    Pt(Aa), Pt(Di), Pt(Ml);
  }
  function Vf(t) {
    var e = t.memoizedState;
    e !== null && (Du._currentValue = e.memoizedState, Tt(yc, t)), e = Aa.current;
    var a = $y(e, t.type);
    e !== a && (Tt(Di, t), Tt(Aa, a));
  }
  function Sc(t) {
    Di.current === t && (Pt(Aa), Pt(Di)), yc.current === t && (Pt(yc), Du._currentValue = vn);
  }
  var nf, xh;
  function Nl(t) {
    if (nf === void 0)
      try {
        throw Error();
      } catch (a) {
        var e = a.stack.trim().match(/\n( *(at )?)/);
        nf = e && e[1] || "", xh = -1 < a.stack.indexOf(`
    at`) ? " (<anonymous>)" : -1 < a.stack.indexOf("@") ? "@unknown:0:0" : "";
      }
    return `
` + nf + t + xh;
  }
  var uf = !1;
  function of(t, e) {
    if (!t || uf) return "";
    uf = !0;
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
      uf = !1, Error.prepareStackTrace = a;
    }
    return (a = t ? t.displayName || t.name : "") ? Nl(a) : "";
  }
  function Qb(t, e) {
    switch (t.tag) {
      case 26:
      case 27:
      case 5:
        return Nl(t.type);
      case 16:
        return Nl("Lazy");
      case 13:
        return t.child !== e && e !== null ? Nl("Suspense Fallback") : Nl("Suspense");
      case 19:
        return Nl("SuspenseList");
      case 0:
      case 15:
        return of(t.type, !1);
      case 11:
        return of(t.type.render, !1);
      case 1:
        return of(t.type, !0);
      case 31:
        return Nl("Activity");
      case 30:
        return Nl("ViewTransition");
      default:
        return "";
    }
  }
  function qh(t) {
    try {
      var e = "", a = null;
      do
        e += Qb(t, a), a = t, t = t.return;
      while (t);
      return e;
    } catch (l) {
      return `
Error generating stack: ` + l.message + `
` + l.stack;
    }
  }
  var Zf = Object.prototype.hasOwnProperty, Jr = Qt.unstable_scheduleCallback, cf = Qt.unstable_cancelCallback, Xb = Qt.unstable_shouldYield, Vb = Qt.unstable_requestPaint, xe = Qt.unstable_now, Zb = Qt.unstable_getCurrentPriorityLevel, Ov = Qt.unstable_ImmediatePriority, kv = Qt.unstable_UserBlockingPriority, Nc = Qt.unstable_NormalPriority, $b = Qt.unstable_LowPriority, Cv = Qt.unstable_IdlePriority, Kb = Qt.log, Jb = Qt.unstable_setDisableYieldValue, Ki = null, qe = null;
  function Ol(t) {
    if (typeof Kb == "function" && Jb(t), qe && typeof qe.setStrictMode == "function")
      try {
        qe.setStrictMode(Ki, t);
      } catch {
      }
  }
  var Le = Math.clz32 ? Math.clz32 : Ib, Wb = Math.log, Fb = Math.LN2;
  function Ib(t) {
    return t >>>= 0, t === 0 ? 32 : 31 - (Wb(t) / Fb | 0) | 0;
  }
  var Bo = 256, Ro = 262144, Uo = 4194304;
  function rn(t) {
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
  function $c(t, e, a) {
    var l = t.pendingLanes;
    if (l === 0) return 0;
    var n = 0, u = t.suspendedLanes, i = t.pingedLanes;
    t = t.warmLanes;
    var o = l & 134217727;
    return o !== 0 ? (l = o & ~u, l !== 0 ? n = rn(l) : (i &= o, i !== 0 ? n = rn(i) : a || (a = o & ~t, a !== 0 && (n = rn(a))))) : (o = l & ~u, o !== 0 ? n = rn(o) : i !== 0 ? n = rn(i) : a || (a = l & ~t, a !== 0 && (n = rn(a)))), n === 0 ? 0 : e !== 0 && e !== n && (e & u) === 0 && (u = n & -n, a = e & -e, u >= a || u === 32 && (a & 4194048) !== 0) ? e : n;
  }
  function Ji(t, e) {
    return (t.pendingLanes & ~(t.suspendedLanes & ~t.pingedLanes) & e) === 0;
  }
  function _v(t, e) {
    (e & 8) !== 0 && (e |= e & 32);
    var a = t.entangledLanes;
    if (a !== 0)
      for (t = t.entanglements, a &= e; 0 < a; ) {
        var l = 31 - Le(a), n = 1 << l;
        e |= t[l], a &= ~n;
      }
    return e;
  }
  function Pb(t, e) {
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
  function Av() {
    var t = Uo;
    return Uo <<= 1, (Uo & 62914560) === 0 && (Uo = 4194304), t;
  }
  function sf(t) {
    for (var e = [], a = 0; 31 > a; a++) e.push(t);
    return e;
  }
  function Wi(t, e) {
    t.pendingLanes |= e, e !== 268435456 && (t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0);
  }
  function tS(t, e, a, l, n, u) {
    var i = t.pendingLanes;
    t.pendingLanes = a, t.suspendedLanes = 0, t.pingedLanes = 0, t.warmLanes = 0, t.expiredLanes &= a, t.entangledLanes &= a, t.errorRecoveryDisabledLanes &= a, t.shellSuspendCounter = 0;
    var o = t.entanglements, c = t.expirationTimes, s = t.hiddenUpdates;
    for (a = i & ~a; 0 < a; ) {
      var f = 31 - Le(a), p = 1 << f;
      o[f] = 0, c[f] = -1;
      var d = s[f];
      if (d !== null)
        for (s[f] = null, f = 0; f < d.length; f++) {
          var h = d[f];
          h !== null && (h.lane &= -536870913);
        }
      a &= ~p;
    }
    l !== 0 && Dv(t, l, 0), u !== 0 && n === 0 && t.tag !== 0 && (t.suspendedLanes |= u & ~(i & ~e));
  }
  function Dv(t, e, a) {
    t.pendingLanes |= e, t.suspendedLanes &= ~e;
    var l = 31 - Le(e);
    t.entangledLanes |= e, t.entanglements[l] = t.entanglements[l] | 1073741824 | a & 261930;
  }
  function Mv(t, e) {
    var a = t.entangledLanes |= e;
    for (t = t.entanglements; a; ) {
      var l = 31 - Le(a), n = 1 << l;
      n & e | t[l] & e && (t[l] |= e), a &= ~n;
    }
  }
  function Bv(t, e) {
    var a = e & -e;
    return a = (a & 42) !== 0 ? 1 : Wr(a), (a & (t.suspendedLanes | e)) !== 0 ? 0 : a;
  }
  function Wr(t) {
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
  function Fr(t) {
    return t &= -t, 2 < t ? 8 < t ? (t & 134217727) !== 0 ? 32 : 268435456 : 8 : 2;
  }
  function Rv() {
    var t = it.p;
    return t !== 0 ? t : (t = window.event, t === void 0 ? 32 : p0(t.type));
  }
  function Lh(t, e) {
    var a = it.p;
    try {
      return it.p = t, e();
    } finally {
      it.p = a;
    }
  }
  var ll = Math.random().toString(36).slice(2), Ft = "__reactFiber$" + ll, Ce = "__reactProps$" + ll, Ru = "__reactContainer$" + ll, jh = "__reactEvents$" + ll, eS = "__reactListeners$" + ll, aS = "__reactHandles$" + ll, Yh = "__reactResources$" + ll, Fi = "__reactMarker$" + ll, wc = "__reactLoad$" + ll;
  function Kc(t) {
    delete t[Ft], delete t[Ce], delete t[eS], delete t[aS];
  }
  function hn(t) {
    var e;
    if (e = t[Ft]) return e;
    for (var a = t.parentNode; a; ) {
      if (e = a[Ru] || a[Ft]) {
        if (a = e.alternate, e.child !== null || a !== null && a.child !== null)
          for (t = nv(t); t !== null; ) {
            if (a = t[Ft]) return a;
            t = nv(t);
          }
        return e;
      }
      t = a, a = t.parentNode;
    }
    return null;
  }
  function Uu(t) {
    if (t = t[Ft] || t[Ru]) {
      var e = t.tag;
      if (e === 5 || e === 6 || e === 13 || e === 31 || e === 26 || e === 27 || e === 3)
        return t;
    }
    return null;
  }
  function pi(t) {
    var e = t.tag;
    if (e === 5 || e === 26 || e === 27 || e === 6) return t.stateNode;
    throw Error(N(33));
  }
  function ru(t) {
    var e = t[Yh];
    return e || (e = t[Yh] = { hoistableStyles: /* @__PURE__ */ new Map(), hoistableScripts: /* @__PURE__ */ new Map() }), e;
  }
  function Kt(t) {
    t[Fi] = !0;
  }
  function Uv(t) {
    t[wc] = void 0;
  }
  var Hv = /* @__PURE__ */ new Set(), xv = {};
  function An(t, e) {
    wu(t, e), wu(t + "Capture", e);
  }
  function wu(t, e) {
    for (xv[t] = e, t = 0; t < e.length; t++)
      Hv.add(e[t]);
  }
  var lS = RegExp(
    "^[:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD][:A-Z_a-z\\u00C0-\\u00D6\\u00D8-\\u00F6\\u00F8-\\u02FF\\u0370-\\u037D\\u037F-\\u1FFF\\u200C-\\u200D\\u2070-\\u218F\\u2C00-\\u2FEF\\u3001-\\uD7FF\\uF900-\\uFDCF\\uFDF0-\\uFFFD\\-.0-9\\u00B7\\u0300-\\u036F\\u203F-\\u2040]*$"
  ), Gh = {}, Qh = {};
  function nS(t) {
    return Zf.call(Qh, t) ? !0 : Zf.call(Gh, t) ? !1 : lS.test(t) ? Qh[t] = !0 : (Gh[t] = !0, !1);
  }
  var nt = !1;
  function Xh() {
    var t = nt;
    return nt = !1, t;
  }
  function Po(t, e, a) {
    if (nS(e))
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
  function Ho(t, e, a) {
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
  function Va(t, e, a, l) {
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
  function Be(t) {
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
  function qv(t) {
    var e = t.type;
    return (t = t.nodeName) && t.toLowerCase() === "input" && (e === "checkbox" || e === "radio");
  }
  function uS(t, e, a) {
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
  function $f(t) {
    if (!t._valueTracker) {
      var e = qv(t) ? "checked" : "value";
      t._valueTracker = uS(
        t,
        e,
        "" + t[e]
      );
    }
  }
  function Lv(t) {
    if (!t) return !1;
    var e = t._valueTracker;
    if (!e) return !0;
    var a = e.getValue(), l = "";
    return t && (l = qv(t) ? t.checked ? "true" : "false" : t.value), t = l, t !== a ? (e.setValue(t), !0) : !1;
  }
  var iS = /[\n"\\]/g;
  function Fe(t) {
    return t.replace(
      iS,
      function(e) {
        return "\\" + e.charCodeAt(0).toString(16) + " ";
      }
    );
  }
  function Kf(t, e, a, l, n, u, i, o) {
    t.name = "", i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" ? t.type = i : t.removeAttribute("type"), e != null ? i === "number" ? (e === 0 && t.value === "" || t.value != e) && (t.value = "" + Be(e)) : t.value !== "" + Be(e) && (t.value = "" + Be(e)) : i !== "submit" && i !== "reset" || t.removeAttribute("value"), e != null ? i === "number" && t.value == e ? ff(t, Be(t.value)) : ff(t, Be(e)) : a != null ? ff(t, Be(a)) : l != null && t.removeAttribute("value"), n == null && u != null && (t.defaultChecked = !!u), n != null && (t.checked = n && typeof n != "function" && typeof n != "symbol"), o != null && typeof o != "function" && typeof o != "symbol" && typeof o != "boolean" ? t.name = "" + Be(o) : t.removeAttribute("name");
  }
  function jv(t, e, a, l, n, u, i, o) {
    if (u != null && typeof u != "function" && typeof u != "symbol" && typeof u != "boolean" && (t.type = u), e != null || a != null) {
      if (!(u !== "submit" && u !== "reset" || e != null)) {
        $f(t);
        return;
      }
      a = a != null ? "" + Be(a) : "", e = e != null ? "" + Be(e) : a, o || e === t.value || (t.value = e), t.defaultValue = e;
    }
    l = l ?? n, l = typeof l != "function" && typeof l != "symbol" && !!l, t.checked = o ? t.checked : !!l, t.defaultChecked = !!l, i != null && typeof i != "function" && typeof i != "symbol" && typeof i != "boolean" && (t.name = i), $f(t);
  }
  function ff(t, e) {
    t.defaultValue !== "" + e && (t.defaultValue = "" + e);
  }
  function du(t, e, a, l) {
    if (t = t.options, e) {
      e = {};
      for (var n = 0; n < a.length; n++)
        e["$" + a[n]] = !0;
      for (a = 0; a < t.length; a++)
        n = e.hasOwnProperty("$" + t[a].value), t[a].selected !== n && (t[a].selected = n), n && l && (t[a].defaultSelected = !0);
    } else {
      for (a = "" + Be(a), e = null, n = 0; n < t.length; n++) {
        if (t[n].value === a) {
          t[n].selected = !0, l && (t[n].defaultSelected = !0);
          return;
        }
        e !== null || t[n].disabled || (e = t[n]);
      }
      e !== null && (e.selected = !0);
    }
  }
  function Yv(t, e, a) {
    if (e != null && (e = "" + Be(e), e !== t.value && (t.value = e), a == null)) {
      t.defaultValue !== e && (t.defaultValue = e);
      return;
    }
    t.defaultValue = a != null ? "" + Be(a) : "";
  }
  function Gv(t, e, a, l) {
    if (e == null) {
      if (l != null) {
        if (a != null) throw Error(N(92));
        if (hi(l)) {
          if (1 < l.length) throw Error(N(93));
          l = l[0];
        }
        a = l;
      }
      a == null && (a = ""), e = a;
    }
    a = Be(e), t.defaultValue = a, l = t.textContent, l === a && l !== "" && l !== null && (t.value = l), $f(t);
  }
  function Tu(t, e) {
    if (e) {
      var a = t.firstChild;
      if (a && a === t.lastChild && a.nodeType === 3) {
        a.nodeValue = e;
        return;
      }
    }
    t.textContent = e;
  }
  var oS = new Set(
    "animationIterationCount aspectRatio borderImageOutset borderImageSlice borderImageWidth boxFlex boxFlexGroup boxOrdinalGroup columnCount columns flex flexGrow flexPositive flexShrink flexNegative flexOrder gridArea gridRow gridRowEnd gridRowSpan gridRowStart gridColumn gridColumnEnd gridColumnSpan gridColumnStart fontWeight lineClamp lineHeight opacity order orphans scale tabSize widows zIndex zoom fillOpacity floodOpacity stopOpacity strokeDasharray strokeDashoffset strokeMiterlimit strokeOpacity strokeWidth MozAnimationIterationCount MozBoxFlex MozBoxFlexGroup MozLineClamp msAnimationIterationCount msFlex msZoom msFlexGrow msFlexNegative msFlexOrder msFlexPositive msFlexShrink msGridColumn msGridColumnSpan msGridRow msGridRowSpan WebkitAnimationIterationCount WebkitBoxFlex WebKitBoxFlexGroup WebkitBoxOrdinalGroup WebkitColumnCount WebkitColumns WebkitFlex WebkitFlexGrow WebkitFlexPositive WebkitFlexShrink WebkitLineClamp".split(
      " "
    )
  );
  function Vh(t, e, a) {
    var l = e.indexOf("--") === 0;
    a == null || typeof a == "boolean" || a === "" ? l ? t.setProperty(e, "") : e === "float" ? t.cssFloat = "" : t[e] = "" : l ? t.setProperty(e, a) : typeof a != "number" || a === 0 || oS.has(e) ? e === "float" ? t.cssFloat = a : t[e] = ("" + a).trim() : t[e] = a + "px";
  }
  function Qv(t, e, a) {
    if (e != null && typeof e != "object")
      throw Error(N(62));
    if (t = t.style, a != null) {
      for (var l in a)
        !a.hasOwnProperty(l) || e != null && e.hasOwnProperty(l) || (l.indexOf("--") === 0 ? t.setProperty(l, "") : l === "float" ? t.cssFloat = "" : t[l] = "", nt = !0);
      for (var n in e)
        l = e[n], e.hasOwnProperty(n) && a[n] !== l && (Vh(t, n, l), nt = !0);
    } else
      for (var u in e)
        e.hasOwnProperty(u) && Vh(t, u, e[u]);
  }
  function Ir(t) {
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
  var cS = /* @__PURE__ */ new Map([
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
  ]), sS = /^[\u0000-\u001F ]*j[\r\n\t]*a[\r\n\t]*v[\r\n\t]*a[\r\n\t]*s[\r\n\t]*c[\r\n\t]*r[\r\n\t]*i[\r\n\t]*p[\r\n\t]*t[\r\n\t]*:/i;
  function tc(t) {
    return sS.test("" + t) ? "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')" : t;
  }
  function ka() {
  }
  var Jf = null;
  function Pr(t) {
    return t = t.target || t.srcElement || window, t.correspondingUseElement && (t = t.correspondingUseElement), t.nodeType === 3 ? t.parentNode : t;
  }
  var au = null, mu = null;
  function Zh(t) {
    var e = Uu(t);
    if (e && (t = e.stateNode)) {
      var a = t[Ce] || null;
      t: switch (t = e.stateNode, e.type) {
        case "input":
          if (Kf(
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
              'input[name="' + Fe(
                "" + e
              ) + '"][type="radio"]'
            ), e = 0; e < a.length; e++) {
              var l = a[e];
              if (l !== t && l.form === t.form) {
                var n = l[Ce] || null;
                if (!n) throw Error(N(90));
                Kf(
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
              l = a[e], l.form === t.form && Lv(l);
          }
          break t;
        case "textarea":
          Yv(t, a.value, a.defaultValue);
          break t;
        case "select":
          e = a.value, e != null && du(t, !!a.multiple, e, !1);
      }
    }
  }
  var rf = !1;
  function Xv(t, e, a) {
    if (rf) return t(e, a);
    rf = !0;
    try {
      var l = t(e);
      return l;
    } finally {
      if (rf = !1, (au !== null || mu !== null) && (cs(), au && (e = au, t = mu, mu = au = null, Zh(e), t)))
        for (e = 0; e < t.length; e++) Zh(t[e]);
    }
  }
  function Mi(t, e) {
    var a = t.stateNode;
    if (a === null) return null;
    var l = a[Ce] || null;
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
  var Fa = !(typeof window > "u" || typeof window.document > "u" || typeof window.document.createElement > "u"), Wf = !1;
  if (Fa)
    try {
      $n = {}, Object.defineProperty($n, "passive", {
        get: function() {
          Wf = !0;
        }
      }), window.addEventListener("test", $n, $n), window.removeEventListener("test", $n, $n);
    } catch {
      Wf = !1;
    }
  var $n, kl = null, td = null, ec = null;
  function Vv() {
    if (ec) return ec;
    var t, e = td, a = e.length, l, n = "value" in kl ? kl.value : kl.textContent, u = n.length;
    for (t = 0; t < a && e[t] === n[t]; t++) ;
    var i = a - t;
    for (l = 1; l <= i && e[a - l] === n[u - l]; l++) ;
    return ec = n.slice(t, 1 < l ? 1 - l : void 0);
  }
  function ac(t) {
    var e = t.keyCode;
    return "charCode" in t ? (t = t.charCode, t === 0 && e === 13 && (t = 13)) : t = e, t === 10 && (t = 13), 32 <= t || t === 13 ? t : 0;
  }
  function xo() {
    return !0;
  }
  function $h() {
    return !1;
  }
  function ge(t) {
    function e(a, l, n, u, i) {
      this._reactName = a, this._targetInst = n, this.type = l, this.nativeEvent = u, this.target = i, this.currentTarget = null;
      for (var o in t)
        t.hasOwnProperty(o) && (a = t[o], this[o] = a ? a(u) : u[o]);
      return this.isDefaultPrevented = (u.defaultPrevented != null ? u.defaultPrevented : u.returnValue === !1) ? xo : $h, this.isPropagationStopped = $h, this;
    }
    return vt(e.prototype, {
      preventDefault: function() {
        this.defaultPrevented = !0;
        var a = this.nativeEvent;
        a && (a.preventDefault ? a.preventDefault() : typeof a.returnValue != "unknown" && (a.returnValue = !1), this.isDefaultPrevented = xo);
      },
      stopPropagation: function() {
        var a = this.nativeEvent;
        a && (a.stopPropagation ? a.stopPropagation() : typeof a.cancelBubble != "unknown" && (a.cancelBubble = !0), this.isPropagationStopped = xo);
      },
      persist: function() {
      },
      isPersistent: xo
    }), e;
  }
  var $l = {
    eventPhase: 0,
    bubbles: 0,
    cancelable: 0,
    timeStamp: function(t) {
      return t.timeStamp || Date.now();
    },
    defaultPrevented: 0,
    isTrusted: 0
  }, Jc = ge($l), Ii = vt({}, $l, { view: 0, detail: 0 }), fS = ge(Ii), df, mf, ci, Wc = vt({}, Ii, {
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
    getModifierState: ed,
    button: 0,
    buttons: 0,
    relatedTarget: function(t) {
      return t.relatedTarget === void 0 ? t.fromElement === t.srcElement ? t.toElement : t.fromElement : t.relatedTarget;
    },
    movementX: function(t) {
      return "movementX" in t ? t.movementX : (t !== ci && (ci && t.type === "mousemove" ? (df = t.screenX - ci.screenX, mf = t.screenY - ci.screenY) : mf = df = 0, ci = t), df);
    },
    movementY: function(t) {
      return "movementY" in t ? t.movementY : mf;
    }
  }), Kh = ge(Wc), rS = vt({}, Wc, { dataTransfer: 0 }), dS = ge(rS), mS = vt({}, Ii, { relatedTarget: 0 }), hf = ge(mS), hS = vt({}, $l, {
    animationName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), pS = ge(hS), vS = vt({}, $l, {
    clipboardData: function(t) {
      return "clipboardData" in t ? t.clipboardData : window.clipboardData;
    }
  }), gS = ge(vS), yS = vt({}, $l, { data: 0 }), Jh = ge(yS), bS = {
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
  }, SS = {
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
  }, NS = {
    Alt: "altKey",
    Control: "ctrlKey",
    Meta: "metaKey",
    Shift: "shiftKey"
  };
  function wS(t) {
    var e = this.nativeEvent;
    return e.getModifierState ? e.getModifierState(t) : (t = NS[t]) ? !!e[t] : !1;
  }
  function ed() {
    return wS;
  }
  var TS = vt({}, Ii, {
    key: function(t) {
      if (t.key) {
        var e = bS[t.key] || t.key;
        if (e !== "Unidentified") return e;
      }
      return t.type === "keypress" ? (t = ac(t), t === 13 ? "Enter" : String.fromCharCode(t)) : t.type === "keydown" || t.type === "keyup" ? SS[t.keyCode] || "Unidentified" : "";
    },
    code: 0,
    location: 0,
    ctrlKey: 0,
    shiftKey: 0,
    altKey: 0,
    metaKey: 0,
    repeat: 0,
    locale: 0,
    getModifierState: ed,
    charCode: function(t) {
      return t.type === "keypress" ? ac(t) : 0;
    },
    keyCode: function(t) {
      return t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    },
    which: function(t) {
      return t.type === "keypress" ? ac(t) : t.type === "keydown" || t.type === "keyup" ? t.keyCode : 0;
    }
  }), ES = ge(TS), zS = vt({}, Wc, {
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
  }), Wh = ge(zS), OS = vt({}, $l, { submitter: 0 }), kS = ge(OS), CS = vt({}, Ii, {
    touches: 0,
    targetTouches: 0,
    changedTouches: 0,
    altKey: 0,
    metaKey: 0,
    ctrlKey: 0,
    shiftKey: 0,
    getModifierState: ed
  }), _S = ge(CS), AS = vt({}, $l, {
    propertyName: 0,
    elapsedTime: 0,
    pseudoElement: 0
  }), DS = ge(AS), MS = vt({}, Wc, {
    deltaX: function(t) {
      return "deltaX" in t ? t.deltaX : "wheelDeltaX" in t ? -t.wheelDeltaX : 0;
    },
    deltaY: function(t) {
      return "deltaY" in t ? t.deltaY : "wheelDeltaY" in t ? -t.wheelDeltaY : "wheelDelta" in t ? -t.wheelDelta : 0;
    },
    deltaZ: 0,
    deltaMode: 0
  }), BS = ge(MS), RS = vt({}, $l, {
    newState: 0,
    oldState: 0,
    source: 0
  }), US = ge(RS), HS = [9, 13, 27, 32], ad = Fa && "CompositionEvent" in window, yi = null;
  Fa && "documentMode" in document && (yi = document.documentMode);
  var xS = Fa && "TextEvent" in window && !yi, Zv = Fa && (!ad || yi && 8 < yi && 11 >= yi), Fh = " ", Ih = !1;
  function $v(t, e) {
    switch (t) {
      case "keyup":
        return HS.indexOf(e.keyCode) !== -1;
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
  function Kv(t) {
    return t = t.detail, typeof t == "object" && "data" in t ? t.data : null;
  }
  var lu = !1;
  function qS(t, e) {
    switch (t) {
      case "compositionend":
        return Kv(e);
      case "keypress":
        return e.which !== 32 ? null : (Ih = !0, Fh);
      case "textInput":
        return t = e.data, t === Fh && Ih ? null : t;
      default:
        return null;
    }
  }
  function LS(t, e) {
    if (lu)
      return t === "compositionend" || !ad && $v(t, e) ? (t = Vv(), ec = td = kl = null, lu = !1, t) : null;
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
        return Zv && e.locale !== "ko" ? null : e.data;
      default:
        return null;
    }
  }
  var jS = {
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
  function Ph(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e === "input" ? !!jS[t.type] : e === "textarea";
  }
  function Jv(t, e, a, l) {
    au ? mu ? mu.push(l) : mu = [l] : au = l, e = Xc(e, "onChange"), 0 < e.length && (a = new Jc(
      "onChange",
      "change",
      null,
      a,
      l
    ), t.push({ event: a, listeners: e }));
  }
  var bi = null, Bi = null;
  function YS(t) {
    Xy(t, 0);
  }
  function Fc(t) {
    var e = pi(t);
    if (Lv(e)) return t;
  }
  function tp(t, e) {
    if (t === "change") return e;
  }
  var Wv = !1;
  Fa && (Fa ? (Lo = "oninput" in document, Lo || (pf = document.createElement("div"), pf.setAttribute("oninput", "return;"), Lo = typeof pf.oninput == "function"), qo = Lo) : qo = !1, Wv = qo && (!document.documentMode || 9 < document.documentMode));
  var qo, Lo, pf;
  function ep() {
    bi && (bi.detachEvent("onpropertychange", Fv), Bi = bi = null);
  }
  function Fv(t) {
    if (t.propertyName === "value" && Fc(Bi)) {
      var e = [];
      Jv(
        e,
        Bi,
        t,
        Pr(t)
      ), Xv(YS, e);
    }
  }
  function GS(t, e, a) {
    t === "focusin" ? (ep(), bi = e, Bi = a, bi.attachEvent("onpropertychange", Fv)) : t === "focusout" && ep();
  }
  function QS(t) {
    if (t === "selectionchange" || t === "keyup" || t === "keydown")
      return Fc(Bi);
  }
  function XS(t, e) {
    if (t === "click") return Fc(e);
  }
  function VS(t, e) {
    if (t === "input" || t === "change")
      return Fc(e);
  }
  function ZS(t, e) {
    return t === e && (t !== 0 || 1 / t === 1 / e) || t !== t && e !== e;
  }
  var Ye = typeof Object.is == "function" ? Object.is : ZS;
  function Ri(t, e) {
    if (Ye(t, e)) return !0;
    if (typeof t != "object" || t === null || typeof e != "object" || e === null)
      return !1;
    var a = Object.keys(t), l = Object.keys(e);
    if (a.length !== l.length) return !1;
    for (l = 0; l < a.length; l++) {
      var n = a[l];
      if (!Zf.call(e, n) || !Ye(t[n], e[n]))
        return !1;
    }
    return !0;
  }
  function Ff(t) {
    if (t = t || (typeof document < "u" ? document : void 0), typeof t > "u") return null;
    try {
      return t.activeElement || t.body;
    } catch {
      return t.body;
    }
  }
  function ap(t) {
    for (; t && t.firstChild; ) t = t.firstChild;
    return t;
  }
  function lp(t, e) {
    var a = ap(t);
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
      a = ap(a);
    }
  }
  function Iv(t, e) {
    return t && e ? t === e ? !0 : t && t.nodeType === 3 ? !1 : e && e.nodeType === 3 ? Iv(t, e.parentNode) : "contains" in t ? t.contains(e) : t.compareDocumentPosition ? !!(t.compareDocumentPosition(e) & 16) : !1 : !1;
  }
  function Pv(t) {
    t = t != null && t.ownerDocument != null && t.ownerDocument.defaultView != null ? t.ownerDocument.defaultView : window;
    for (var e = Ff(t.document); e instanceof t.HTMLIFrameElement; ) {
      try {
        var a = typeof e.contentWindow.location.href == "string";
      } catch {
        a = !1;
      }
      if (a) t = e.contentWindow;
      else break;
      e = Ff(t.document);
    }
    return e;
  }
  function ld(t) {
    var e = t && t.nodeName && t.nodeName.toLowerCase();
    return e && (e === "input" && (t.type === "text" || t.type === "search" || t.type === "tel" || t.type === "url" || t.type === "password") || e === "textarea" || t.contentEditable === "true");
  }
  var $S = Fa && "documentMode" in document && 11 >= document.documentMode, nu = null, If = null, Si = null, Pf = !1;
  function np(t, e, a) {
    var l = a.window === a ? a.document : a.nodeType === 9 ? a : a.ownerDocument;
    Pf || nu == null || nu !== Ff(l) || (l = nu, "selectionStart" in l && ld(l) ? l = { start: l.selectionStart, end: l.selectionEnd } : (l = (l.ownerDocument && l.ownerDocument.defaultView || window).getSelection(), l = {
      anchorNode: l.anchorNode,
      anchorOffset: l.anchorOffset,
      focusNode: l.focusNode,
      focusOffset: l.focusOffset
    }), Si && Ri(Si, l) || (Si = l, l = Xc(If, "onSelect"), 0 < l.length && (e = new Jc(
      "onSelect",
      "select",
      null,
      e,
      a
    ), t.push({ event: e, listeners: l }), e.target = nu)));
  }
  function sn(t, e) {
    var a = {};
    return a[t.toLowerCase()] = e.toLowerCase(), a["Webkit" + t] = "webkit" + e, a["Moz" + t] = "moz" + e, a;
  }
  var uu = {
    animationend: sn("Animation", "AnimationEnd"),
    animationiteration: sn("Animation", "AnimationIteration"),
    animationstart: sn("Animation", "AnimationStart"),
    transitionrun: sn("Transition", "TransitionRun"),
    transitionstart: sn("Transition", "TransitionStart"),
    transitioncancel: sn("Transition", "TransitionCancel"),
    transitionend: sn("Transition", "TransitionEnd")
  }, vf = {}, tg = {};
  Fa && (tg = document.createElement("div").style, "AnimationEvent" in window || (delete uu.animationend.animation, delete uu.animationiteration.animation, delete uu.animationstart.animation), "TransitionEvent" in window || delete uu.transitionend.transition);
  function Dn(t) {
    if (vf[t]) return vf[t];
    if (!uu[t]) return t;
    var e = uu[t], a;
    for (a in e)
      if (e.hasOwnProperty(a) && a in tg)
        return vf[t] = e[a];
    return t;
  }
  var eg = Dn("animationend"), ag = Dn("animationiteration"), lg = Dn("animationstart"), KS = Dn("transitionrun"), JS = Dn("transitionstart"), WS = Dn("transitioncancel"), ng = Dn("transitionend"), ug = /* @__PURE__ */ new Map(), tr = "abort auxClick beforeToggle cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error fullscreenChange fullscreenError gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(
    " "
  );
  tr.push("scrollEnd");
  function da(t, e) {
    ug.set(t, e), An(e, [t]);
  }
  var FS = 0;
  function Ia(t, e) {
    if (t.name != null && t.name !== "auto") return t.name;
    if (e.autoName !== null) return e.autoName;
    t = ra.identifierPrefix;
    var a = FS++;
    return t = "_" + t + "t_" + a.toString(32) + "_", e.autoName = t;
  }
  function up(t) {
    if (t == null || typeof t == "string")
      return t;
    var e = null, a = Su;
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
  function nl(t, e) {
    return t = up(t), e = up(e), e == null ? t === "auto" ? null : t : e === "auto" ? null : e;
  }
  var Tc = typeof reportError == "function" ? reportError : function(t) {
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
  }, Ke = [], iu = 0, nd = 0;
  function Ic() {
    for (var t = iu, e = nd = iu = 0; e < t; ) {
      var a = Ke[e];
      Ke[e++] = null;
      var l = Ke[e];
      Ke[e++] = null;
      var n = Ke[e];
      Ke[e++] = null;
      var u = Ke[e];
      if (Ke[e++] = null, l !== null && n !== null) {
        var i = l.pending;
        i === null ? n.next = n : (n.next = i.next, i.next = n), l.pending = n;
      }
      u !== 0 && ig(a, n, u);
    }
  }
  function Pc(t, e, a, l) {
    Ke[iu++] = t, Ke[iu++] = e, Ke[iu++] = a, Ke[iu++] = l, nd |= l, t.lanes |= l, t = t.alternate, t !== null && (t.lanes |= l);
  }
  function ud(t, e, a, l) {
    return Pc(t, e, a, l), Ec(t);
  }
  function Mn(t, e) {
    return Pc(t, null, null, e), Ec(t);
  }
  function ig(t, e, a) {
    t.lanes |= a;
    var l = t.alternate;
    l !== null && (l.lanes |= a);
    for (var n = !1, u = t.return; u !== null; )
      u.childLanes |= a, l = u.alternate, l !== null && (l.childLanes |= a), u.tag === 22 && (t = u.stateNode, t === null || t._visibility & 1 || (n = !0)), t = u, u = u.return;
    return t.tag === 3 ? (u = t.stateNode, n && e !== null && (n = 31 - Le(a), t = u.hiddenUpdates, l = t[n], l === null ? t[n] = [e] : l.push(e), e.lane = a | 536870912), u) : null;
  }
  function Ec(t) {
    if (50 < Ai)
      throw Ai = 0, dc = null, Error(N(185));
    for (var e = t.return; e !== null; )
      t = e, e = t.return;
    return t.tag === 3 ? t.stateNode : null;
  }
  var ou = {};
  function IS(t, e, a, l) {
    this.tag = t, this.key = a, this.sibling = this.child = this.return = this.stateNode = this.type = this.elementType = null, this.index = 0, this.refCleanup = this.ref = null, this.pendingProps = e, this.dependencies = this.memoizedState = this.updateQueue = this.memoizedProps = null, this.mode = l, this.subtreeFlags = this.flags = 0, this.deletions = null, this.childLanes = this.lanes = 0, this.alternate = null;
  }
  function ze(t, e, a, l) {
    return new IS(t, e, a, l);
  }
  function id(t) {
    return t = t.prototype, !(!t || !t.isReactComponent);
  }
  function Ja(t, e) {
    var a = t.alternate;
    return a === null ? (a = ze(
      t.tag,
      e,
      t.key,
      t.mode
    ), a.elementType = t.elementType, a.type = t.type, a.stateNode = t.stateNode, a.alternate = t, t.alternate = a) : (a.pendingProps = e, a.type = t.type, a.flags = 0, a.subtreeFlags = 0, a.deletions = null), a.flags = t.flags & 1206910976, a.childLanes = t.childLanes, a.lanes = t.lanes, a.child = t.child, a.memoizedProps = t.memoizedProps, a.memoizedState = t.memoizedState, a.updateQueue = t.updateQueue, e = t.dependencies, a.dependencies = e === null ? null : { lanes: e.lanes, firstContext: e.firstContext }, a.sibling = t.sibling, a.index = t.index, a.ref = t.ref, a.refCleanup = t.refCleanup, a;
  }
  function og(t, e) {
    t.flags &= 1206910978;
    var a = t.alternate;
    return a === null ? (t.childLanes = 0, t.lanes = e, t.child = null, t.subtreeFlags = 0, t.memoizedProps = null, t.memoizedState = null, t.updateQueue = null, t.dependencies = null, t.stateNode = null) : (t.childLanes = a.childLanes, t.lanes = a.lanes, t.child = a.child, t.subtreeFlags = 0, t.deletions = null, t.memoizedProps = a.memoizedProps, t.memoizedState = a.memoizedState, t.updateQueue = a.updateQueue, t.type = a.type, e = a.dependencies, t.dependencies = e === null ? null : {
      lanes: e.lanes,
      firstContext: e.firstContext
    }), t;
  }
  function lc(t, e, a, l, n, u) {
    var i = 0;
    if (l = t, typeof l == "function") id(l) && (i = 1);
    else if (typeof l == "string")
      i = Ew(
        t,
        a,
        Aa.current
      ) ? 26 : t === "html" || t === "head" || t === "body" ? 27 : 5;
    else
      t: switch (l) {
        case Yf:
          return t = ze(31, a, e, n), t.elementType = Yf, t.lanes = u, t;
        case tu:
          return gn(a.children, n, u, e);
        case Ev:
          i = 8, n |= 24;
          break;
        case qf:
          return t = ze(12, a, e, n | 2), t.elementType = qf, t.lanes = u, t;
        case Lf:
          return t = ze(13, a, e, n), t.elementType = Lf, t.lanes = u, t;
        case jf:
          return t = ze(19, a, e, n), t.elementType = jf, t.lanes = u, t;
        case Lb:
        case Gf:
          return t = n | 32, t = ze(30, a, e, t), t.elementType = Gf, t.lanes = u, t.stateNode = {
            autoName: null,
            paired: null,
            clones: null,
            ref: null
          }, t;
        default:
          if (typeof l == "object" && l !== null)
            switch (l.$$typeof) {
              case Oa:
                i = 10;
                break t;
              case zv:
                i = 9;
                break t;
              case $r:
                i = 11;
                break t;
              case Kr:
                i = 14;
                break t;
              case Tl:
                i = 16, l = null;
                break t;
            }
          i = 29, a = Error(
            N(130, t === null ? "null" : typeof t, "")
          ), l = null;
      }
    return e = ze(i, a, e, n), e.elementType = t, e.type = l, e.lanes = u, e;
  }
  function gn(t, e, a, l) {
    return t = ze(7, t, l, e), t.lanes = a, t;
  }
  function gf(t, e, a) {
    return t = ze(6, t, null, e), t.lanes = a, t;
  }
  function cg(t) {
    var e = ze(18, null, null, 0);
    return e.stateNode = t, e;
  }
  function yf(t, e, a) {
    return e = ze(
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
  var ip = /* @__PURE__ */ new WeakMap();
  function Ie(t, e) {
    if (typeof t == "object" && t !== null) {
      var a = ip.get(t);
      return a !== void 0 ? a : (e = {
        value: t,
        source: e,
        stack: qh(e)
      }, ip.set(t, e), e);
    }
    return {
      value: t,
      source: e,
      stack: qh(e)
    };
  }
  var cu = [], su = 0, zc = null, Ui = 0, Je = [], We = 0, Gl = null, Ca = 1, _a = "";
  function $a(t, e) {
    cu[su++] = Ui, cu[su++] = zc, zc = t, Ui = e;
  }
  function sg(t, e, a) {
    Je[We++] = Ca, Je[We++] = _a, Je[We++] = Gl, Gl = t;
    var l = Ca;
    t = _a;
    var n = 32 - Le(l) - 1;
    l &= ~(1 << n), a += 1;
    var u = 32 - Le(e) + n;
    if (30 < u) {
      var i = n - n % 5;
      u = (l & (1 << i) - 1).toString(32), l >>= i, n -= i, Ca = 1 << 32 - Le(e) + n | a << n | l, _a = u + t;
    } else
      Ca = 1 << u | a << n | l, _a = t;
  }
  function ts(t) {
    t.return !== null && ($a(t, 1), sg(t, 1, 0));
  }
  function od(t) {
    for (; t === zc; )
      zc = cu[--su], cu[su] = null, Ui = cu[--su], cu[su] = null;
    for (; t === Gl; )
      Gl = Je[--We], Je[We] = null, _a = Je[--We], Je[We] = null, Ca = Je[--We], Je[We] = null;
  }
  function fg(t, e) {
    Je[We++] = Ca, Je[We++] = _a, Je[We++] = Gl, Ca = e.id, _a = e.overflow, Gl = t;
  }
  var Jt = null, wt = null, K = !1, Bl = null, Pe = !1, er = Error(N(519));
  function Ql(t) {
    var e = Error(
      N(
        418,
        1 < arguments.length && arguments[1] !== void 0 && arguments[1] ? "text" : "HTML",
        ""
      )
    );
    throw Hi(Ie(e, t)), er;
  }
  function op(t) {
    var e = t.stateNode, a = t.type, l = t.memoizedProps;
    switch (e[Ft] = t, e[Ce] = l, a) {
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
        for (a = 0; a < ji.length; a++)
          F(ji[a], e);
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
        F("invalid", e), jv(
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
        F("invalid", e), Gv(e, l.value, l.defaultValue, l.children);
    }
    a = l.children, typeof a != "string" && typeof a != "number" && typeof a != "bigint" || e.textContent === "" + a || l.suppressHydrationWarning === !0 || Zy(e.textContent, a) ? (l.popover != null && (F("beforetoggle", e), F("toggle", e)), l.onScroll != null && F("scroll", e), l.onScrollEnd != null && F("scrollend", e), l.onClick != null && (e.onclick = ka), e = !0) : e = !1, e || Ql(t, !0);
  }
  function Oc(t) {
    for (Jt = t.return; Jt; )
      switch (Jt.tag) {
        case 5:
        case 31:
        case 13:
          Pe = !1;
          return;
        case 27:
        case 3:
          Pe = !0;
          return;
        default:
          Jt = Jt.return;
      }
  }
  function Kn(t) {
    if (t !== Jt) return !1;
    if (!K) return Oc(t), K = !0, !1;
    var e = t.tag, a;
    if ((a = e !== 3 && e !== 27) && ((a = e === 5) && (a = t.type, a = !(a !== "form" && a !== "button") || Lr(t.type, t.memoizedProps)), a = !a), a && wt && Ql(t), Oc(t), e === 13) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      wt = lv(t);
    } else if (e === 31) {
      if (t = t.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(317));
      wt = lv(t);
    } else
      e === 27 ? (e = wt, Kl(t.type) ? (t = Qr, Qr = null, wt = t) : wt = e) : wt = Jt ? ta(t.stateNode.nextSibling) : null;
    return !0;
  }
  function Nn() {
    wt = Jt = null, K = !1;
  }
  function bf() {
    var t = Bl;
    return t !== null && (Te === null ? Te = t : Te.push.apply(
      Te,
      t
    ), Bl = null), t;
  }
  function Hi(t) {
    Bl === null ? Bl = [t] : Bl.push(t);
  }
  var ar = Ba(null), Bn = null, Ka = null;
  function Cl(t, e, a) {
    Tt(ar, e._currentValue), e._currentValue = a;
  }
  function Wa(t) {
    t._currentValue = ar.current, Pt(ar);
  }
  function nc(t, e, a) {
    for (; t !== null; ) {
      var l = t.alternate;
      if ((t.childLanes & e) !== e ? (t.childLanes |= e, l !== null && (l.childLanes |= e)) : l !== null && (l.childLanes & e) !== e && (l.childLanes |= e), t === a) break;
      t = t.return;
    }
  }
  function lr(t, e, a, l) {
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
              u.lanes |= a, o = u.alternate, o !== null && (o.lanes |= a), nc(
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
        i.lanes |= a, u = i.alternate, u !== null && (u.lanes |= a), nc(i, a, t), i = null;
      } else
        n.tag === 13 && n.memoizedState !== null && n.memoizedState.dehydrated === null ? (n.lanes |= a, i = n.alternate, i !== null && (i.lanes |= a), nc(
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
  function wn(t, e, a, l) {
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
          Ye(n.pendingProps.value, i.value) || (t !== null ? t.push(o) : t = [o]);
        }
      } else if (n === yc.current) {
        if (i = n.alternate, i === null) throw Error(N(387));
        i.memoizedState.memoizedState !== n.memoizedState.memoizedState && (t !== null ? t.push(Du) : t = [Du]);
      }
      n = n.return;
    }
    return t !== null && lr(
      e,
      t,
      a,
      l
    ), e.flags |= 262144, t !== null;
  }
  function kc(t) {
    for (t = t.firstContext; t !== null; ) {
      if (!Ye(
        t.context._currentValue,
        t.memoizedValue
      ))
        return !0;
      t = t.next;
    }
    return !1;
  }
  function Tn(t) {
    Bn = t, Ka = null, t = t.dependencies, t !== null && (t.firstContext = null);
  }
  function It(t) {
    return rg(Bn, t);
  }
  function jo(t, e) {
    return Bn === null && Tn(t), rg(t, e);
  }
  function rg(t, e) {
    var a = e._currentValue;
    if (e = { context: e, memoizedValue: a, next: null }, Ka === null) {
      if (t === null) throw Error(N(308));
      Ka = e, t.dependencies = { lanes: 0, firstContext: e }, t.flags |= 524288;
    } else Ka = Ka.next = e;
    return a;
  }
  var PS = typeof AbortController < "u" ? AbortController : function() {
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
  }, tN = Qt.unstable_scheduleCallback, eN = Qt.unstable_NormalPriority, qt = {
    $$typeof: Oa,
    Consumer: null,
    Provider: null,
    _currentValue: null,
    _currentValue2: null,
    _threadCount: 0
  };
  function cd() {
    return {
      controller: new PS(),
      data: /* @__PURE__ */ new Map(),
      refCount: 0
    };
  }
  function Pi(t) {
    t.refCount--, t.refCount === 0 && tN(eN, function() {
      t.controller.abort();
    });
  }
  function cp(t, e) {
    if ((t.pendingLanes & 4194048) !== 0) {
      var a = t.transitionTypes;
      for (a === null && (a = t.transitionTypes = []), t = 0; t < e.length; t++) {
        var l = e[t];
        a.indexOf(l) === -1 && a.push(l);
      }
    }
  }
  var vi = null;
  function aN(t) {
    var e = t.transitionTypes;
    return t.transitionTypes = null, e;
  }
  var Ni = null, nr = 0, En = 0, hu = null;
  function lN(t, e) {
    if (Ni === null) {
      var a = Ni = [];
      nr = 0, En = Hd(), hu = {
        status: "pending",
        value: void 0,
        then: function(l) {
          a.push(l);
        }
      };
    }
    return nr++, e.then(sp, sp), e;
  }
  function sp() {
    if (--nr === 0 && (vi = null, Ni !== null)) {
      hu !== null && (hu.status = "fulfilled");
      var t = Ni;
      Ni = null, En = 0, hu = null;
      for (var e = 0; e < t.length; e++) (0, t[e])();
    }
  }
  function nN(t, e) {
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
  var fp = G.S;
  G.S = function(t, e) {
    if (_y = xe(), typeof e == "object" && e !== null && typeof e.then == "function" && lN(t, e), vi !== null)
      for (var a = Cu; a !== null; )
        cp(a, vi), a = a.next;
    if (a = t.types, a !== null) {
      for (var l = Cu; l !== null; )
        cp(l, a), l = l.next;
      if (En !== 0) {
        l = vi, l === null && (l = vi = []);
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.indexOf(u) === -1 && l.push(u);
        }
      }
    }
    fp !== null && fp(t, e);
  };
  var yn = Ba(null);
  function sd() {
    var t = yn.current;
    return t !== null ? t : pt.pooledCache;
  }
  function uc(t, e) {
    e === null ? Tt(yn, yn.current) : Tt(yn, e.pool);
  }
  function dg() {
    var t = sd();
    return t === null ? null : { parent: qt._currentValue, pool: t };
  }
  var Hu = Error(N(460)), fd = Error(N(474)), es = Error(N(542)), Cc = { then: function() {
  } };
  function rp(t) {
    return t = t.status, t === "fulfilled" || t === "rejected";
  }
  function mg(t, e, a) {
    switch (a = t[a], a === void 0 ? t.push(e) : a !== e && (e.then(ka, ka), e = a), e.status) {
      case "fulfilled":
        return e.value;
      case "rejected":
        throw t = e.reason, mp(t), t === void 0 && !("reason" in e) ? Error(N(600)) : t;
      default:
        if (typeof e.status == "string") e.then(ka, ka);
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
            throw t = e.reason, mp(t), t;
        }
        throw bn = e, Hu;
    }
  }
  function dn(t) {
    try {
      var e = t._init;
      return e(t._payload);
    } catch (a) {
      throw a !== null && typeof a == "object" && typeof a.then == "function" ? (bn = a, Hu) : a;
    }
  }
  var bn = null;
  function dp() {
    if (bn === null) throw Error(N(459));
    var t = bn;
    return bn = null, t;
  }
  function mp(t) {
    if (t === Hu || t === es)
      throw Error(N(483));
  }
  var pu = null, xi = 0;
  function Yo(t) {
    var e = xi;
    return xi += 1, pu === null && (pu = []), mg(pu, t, e);
  }
  function Sl(t, e) {
    e = e.props.ref, t.ref = e !== void 0 ? e : null;
  }
  function Go(t, e) {
    throw e.$$typeof === qb ? Error(N(525)) : (t = Object.prototype.toString.call(e), Error(
      N(
        31,
        t === "[object Object]" ? "object with keys {" + Object.keys(e).join(", ") + "}" : t
      )
    ));
  }
  function hg(t) {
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
      return m = Ja(m, r), m.index = 0, m.sibling = null, m;
    }
    function u(m, r, v) {
      return m.index = v, t ? (v = m.alternate, v !== null ? (v = v.index, v < r ? (m.flags |= 2, r) : v) : (m.flags |= 134217730, r)) : (m.flags |= 1048576, r);
    }
    function i(m) {
      return t && m.alternate === null && (m.flags |= 134217730), m;
    }
    function o(m, r, v, y) {
      return r === null || r.tag !== 6 ? (r = gf(v, m.mode, y), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function c(m, r, v, y) {
      var k = v.type;
      return k === tu ? (m = f(
        m,
        r,
        v.props.children,
        y,
        v.key
      ), Sl(m, v), m) : r !== null && (r.elementType === k || typeof k == "object" && k !== null && k.$$typeof === Tl && dn(k) === r.type) ? (r = n(r, v.props), Sl(r, v), r.return = m, r) : (r = lc(
        v.type,
        v.key,
        v.props,
        null,
        m.mode,
        y
      ), Sl(r, v), r.return = m, r);
    }
    function s(m, r, v, y) {
      return r === null || r.tag !== 4 || r.stateNode.containerInfo !== v.containerInfo || r.stateNode.implementation !== v.implementation ? (r = yf(v, m.mode, y), r.return = m, r) : (r = n(r, v.children || []), r.return = m, r);
    }
    function f(m, r, v, y, k) {
      return r === null || r.tag !== 7 ? (r = gn(
        v,
        m.mode,
        y,
        k
      ), r.return = m, r) : (r = n(r, v), r.return = m, r);
    }
    function p(m, r, v) {
      if (typeof r == "string" && r !== "" || typeof r == "number" || typeof r == "bigint")
        return r = gf(
          "" + r,
          m.mode,
          v
        ), r.return = m, r;
      if (typeof r == "object" && r !== null) {
        switch (r.$$typeof) {
          case Mo:
            return v = lc(
              r.type,
              r.key,
              r.props,
              null,
              m.mode,
              v
            ), Sl(v, r), v.return = m, v;
          case mi:
            return r = yf(
              r,
              m.mode,
              v
            ), r.return = m, r;
          case Tl:
            return r = dn(r), p(m, r, v);
        }
        if (hi(r) || oi(r))
          return r = gn(
            r,
            m.mode,
            v,
            null
          ), r.return = m, r;
        if (typeof r.then == "function")
          return p(m, Yo(r), v);
        if (r.$$typeof === Oa)
          return p(
            m,
            jo(m, r),
            v
          );
        Go(m, r);
      }
      return null;
    }
    function d(m, r, v, y) {
      var k = r !== null ? r.key : null;
      if (typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint")
        return k !== null ? null : o(m, r, "" + v, y);
      if (typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Mo:
            return v.key === k ? c(m, r, v, y) : null;
          case mi:
            return v.key === k ? s(m, r, v, y) : null;
          case Tl:
            return v = dn(v), d(m, r, v, y);
        }
        if (hi(v) || oi(v))
          return k !== null ? null : f(m, r, v, y, null);
        if (typeof v.then == "function")
          return d(
            m,
            r,
            Yo(v),
            y
          );
        if (v.$$typeof === Oa)
          return d(
            m,
            r,
            jo(m, v),
            y
          );
        Go(m, v);
      }
      return null;
    }
    function h(m, r, v, y, k) {
      if (typeof y == "string" && y !== "" || typeof y == "number" || typeof y == "bigint")
        return m = m.get(v) || null, o(r, m, "" + y, k);
      if (typeof y == "object" && y !== null) {
        switch (y.$$typeof) {
          case Mo:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, c(r, m, y, k);
          case mi:
            return m = m.get(
              y.key === null ? v : y.key
            ) || null, s(r, m, y, k);
          case Tl:
            return y = dn(y), h(
              m,
              r,
              v,
              y,
              k
            );
        }
        if (hi(y) || oi(y))
          return m = m.get(v) || null, f(r, m, y, k, null);
        if (typeof y.then == "function")
          return h(
            m,
            r,
            v,
            Yo(y),
            k
          );
        if (y.$$typeof === Oa)
          return h(
            m,
            r,
            v,
            jo(r, y),
            k
          );
        Go(r, y);
      }
      return null;
    }
    function b(m, r, v, y) {
      for (var k = null, H = null, B = r, A = r = 0, ft = null; B !== null && A < v.length; A++) {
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
        t && B && D.alternate === null && e(m, B), r = u(D, r, A), H === null ? k = D : H.sibling = D, H = D, B = ft;
      }
      if (A === v.length)
        return a(m, B), K && $a(m, A), k;
      if (B === null) {
        for (; A < v.length; A++)
          B = p(m, v[A], y), B !== null && (r = u(
            B,
            r,
            A
          ), H === null ? k = B : H.sibling = B, H = B);
        return K && $a(m, A), k;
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
        ), H === null ? k = ft : H.sibling = ft, H = ft);
      return t && B.forEach(function(tt) {
        return e(m, tt);
      }), K && $a(m, A), k;
    }
    function T(m, r, v, y) {
      if (v == null) throw Error(N(151));
      for (var k = null, H = null, B = r, A = r = 0, ft = null, D = v.next(); B !== null && !D.done; A++, D = v.next()) {
        B.index > A ? (ft = B, B = null) : ft = B.sibling;
        var tt = d(m, B, D.value, y);
        if (tt === null) {
          B === null && (B = ft);
          break;
        }
        t && B && tt.alternate === null && e(m, B), r = u(tt, r, A), H === null ? k = tt : H.sibling = tt, H = tt, B = ft;
      }
      if (D.done)
        return a(m, B), K && $a(m, A), k;
      if (B === null) {
        for (; !D.done; A++, D = v.next())
          D = p(m, D.value, y), D !== null && (r = u(D, r, A), H === null ? k = D : H.sibling = D, H = D);
        return K && $a(m, A), k;
      }
      for (B = l(B); !D.done; A++, D = v.next())
        D = h(B, m, A, D.value, y), D !== null && (t && (ft = D.alternate, ft !== null && B.delete(
          ft.key === null ? A : ft.key
        )), r = u(D, r, A), H === null ? k = D : H.sibling = D, H = D);
      return t && B.forEach(function(re) {
        return e(m, re);
      }), K && $a(m, A), k;
    }
    function U(m, r, v, y) {
      if (typeof v == "object" && v !== null && v.type === tu && v.key === null && v.props.ref === void 0 && (v = v.props.children), typeof v == "object" && v !== null) {
        switch (v.$$typeof) {
          case Mo:
            t: {
              for (var k = v.key; r !== null; ) {
                if (r.key === k) {
                  if (k = v.type, k === tu) {
                    if (r.tag === 7) {
                      a(
                        m,
                        r.sibling
                      ), y = n(
                        r,
                        v.props.children
                      ), Sl(y, v), y.return = m, m = y;
                      break t;
                    }
                  } else if (r.elementType === k || typeof k == "object" && k !== null && k.$$typeof === Tl && dn(k) === r.type) {
                    a(
                      m,
                      r.sibling
                    ), y = n(r, v.props), Sl(y, v), y.return = m, m = y;
                    break t;
                  }
                  a(m, r);
                  break;
                } else e(m, r);
                r = r.sibling;
              }
              v.type === tu ? (y = gn(
                v.props.children,
                m.mode,
                y,
                v.key
              ), Sl(y, v), y.return = m, m = y) : (y = lc(
                v.type,
                v.key,
                v.props,
                null,
                m.mode,
                y
              ), Sl(y, v), y.return = m, m = y);
            }
            return i(m);
          case mi:
            t: {
              for (k = v.key; r !== null; ) {
                if (r.key === k)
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
              y = yf(v, m.mode, y), y.return = m, m = y;
            }
            return i(m);
          case Tl:
            return v = dn(v), U(
              m,
              r,
              v,
              y
            );
        }
        if (hi(v))
          return b(
            m,
            r,
            v,
            y
          );
        if (oi(v)) {
          if (k = oi(v), typeof k != "function") throw Error(N(150));
          return v = k.call(v), T(
            m,
            r,
            v,
            y
          );
        }
        if (typeof v.then == "function")
          return U(
            m,
            r,
            Yo(v),
            y
          );
        if (v.$$typeof === Oa)
          return U(
            m,
            r,
            jo(m, v),
            y
          );
        Go(m, v);
      }
      return typeof v == "string" && v !== "" || typeof v == "number" || typeof v == "bigint" ? (v = "" + v, r !== null && r.tag === 6 ? (a(m, r.sibling), y = n(r, v), y.return = m, m = y) : (a(m, r), y = gf(v, m.mode, y), y.return = m, m = y), i(m)) : a(m, r);
    }
    return function(m, r, v, y) {
      try {
        xi = 0;
        var k = U(
          m,
          r,
          v,
          y
        );
        return pu = null, k;
      } catch (B) {
        if (B === Hu || B === es) throw B;
        var H = ze(29, B, null, m.mode);
        return H.lanes = y, H.return = m, H;
      }
    };
  }
  var zn = hg(!0), pg = hg(!1), El = !1;
  function rd(t) {
    t.updateQueue = {
      baseState: t.memoizedState,
      firstBaseUpdate: null,
      lastBaseUpdate: null,
      shared: { pending: null, lanes: 0, hiddenCallbacks: null },
      callbacks: null
    };
  }
  function ur(t, e) {
    t = t.updateQueue, e.updateQueue === t && (e.updateQueue = {
      baseState: t.baseState,
      firstBaseUpdate: t.firstBaseUpdate,
      lastBaseUpdate: t.lastBaseUpdate,
      shared: t.shared,
      callbacks: null
    });
  }
  function Rl(t) {
    return { lane: t, tag: 0, payload: null, callback: null, next: null };
  }
  function Ul(t, e, a) {
    var l = t.updateQueue;
    if (l === null) return null;
    if (l = l.shared, (ut & 2) !== 0) {
      var n = l.pending;
      return n === null ? e.next = e : (e.next = n.next, n.next = e), l.pending = e, e = Ec(t), ig(t, null, a), e;
    }
    return Pc(t, l, e, a), Ec(t);
  }
  function wi(t, e, a) {
    if (e = e.updateQueue, e !== null && (e = e.shared, (a & 4194048) !== 0)) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Mv(t, a);
    }
  }
  function Sf(t, e) {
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
  var ir = !1;
  function Ti() {
    if (ir) {
      var t = hu;
      if (t !== null) throw t;
    }
  }
  function Ei(t, e, a, l) {
    ir = !1;
    var n = t.updateQueue;
    El = !1;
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
          d !== 0 && d === En && (ir = !0), f !== null && (f = f.next = {
            lane: 0,
            tag: o.tag,
            payload: o.payload,
            callback: null,
            next: null
          });
          t: {
            var b = t, T = o;
            d = e;
            var U = a;
            switch (T.tag) {
              case 1:
                if (b = T.payload, typeof b == "function") {
                  p = b.call(U, p, d);
                  break t;
                }
                p = b;
                break t;
              case 3:
                b.flags = b.flags & -65537 | 128;
              case 0:
                if (b = T.payload, d = typeof b == "function" ? b.call(U, p, d) : b, d == null) break t;
                p = vt({}, p, d);
                break t;
              case 2:
                El = !0;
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
      f === null && (c = p), n.baseState = c, n.firstBaseUpdate = s, n.lastBaseUpdate = f, u === null && (n.shared.lanes = 0), Zl |= i, t.lanes = i, t.memoizedState = p;
    }
  }
  function vg(t, e) {
    if (typeof t != "function")
      throw Error(N(191, t));
    t.call(e);
  }
  function gg(t, e) {
    var a = t.callbacks;
    if (a !== null)
      for (t.callbacks = null, t = 0; t < a.length; t++)
        vg(a[t], e);
  }
  var Xl = Ba(null), _c = Ba(0);
  function hp(t, e) {
    t = al, Tt(_c, t), Tt(Xl, e), al = t | e.baseLanes;
  }
  function or() {
    Tt(_c, al), Tt(Xl, Xl.current);
  }
  function dd() {
    al = _c.current, Pt(Xl), Pt(_c);
  }
  var ae = Ba(null), ie = null;
  function Hl(t) {
    var e = t.alternate;
    Tt(te, te.current & 1), Tt(ae, t), ie === null && (e === null || Xl.current !== null || e.memoizedState !== null) && (ie = t);
  }
  function cr(t) {
    Tt(te, te.current), Tt(ae, t), ie === null && (ie = t);
  }
  function yg(t) {
    t.tag === 22 ? (Tt(te, te.current), Tt(ae, t), ie === null && (ie = t)) : xl();
  }
  function xl() {
    Tt(te, te.current), Tt(ae, ae.current);
  }
  function Re(t) {
    Pt(ae), ie === t && (ie = null), Pt(te);
  }
  var te = Ba(0);
  function qi(t, e) {
    Tt(ae, ae.current), Tt(te, e);
  }
  function md(t) {
    Pt(te), Pt(ae), ie === t && (ie = null);
  }
  function Ac(t) {
    for (var e = t; e !== null; ) {
      if (e.tag === 13) {
        var a = e.memoizedState;
        if (a !== null && (a = a.dehydrated, a === null || Gr(a) || jd(a)))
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
  var Pa = 0, Z = null, ht = null, xt = null, Dc = !1, vu = !1, On = !1, Mc = 0, Li = 0, gu = null, uN = 0;
  function Bt() {
    throw Error(N(321));
  }
  function hd(t, e) {
    if (e === null) return !1;
    for (var a = 0; a < e.length && a < t.length; a++)
      if (!Ye(t[a], e[a])) return !1;
    return !0;
  }
  function pd(t, e, a, l, n, u) {
    return Pa = u, Z = e, e.memoizedState = null, e.updateQueue = null, e.lanes = 0, G.H = t === null || t.memoizedState === null ? Jg : Wg, On = !1, u = a(l, n), On = !1, vu && (u = Sg(
      e,
      a,
      l,
      n
    )), bg(t), u;
  }
  function bg(t) {
    G.H = Bc;
    var e = ht !== null && ht.next !== null;
    if (Pa = 0, xt = ht = Z = null, Dc = !1, Li = 0, gu = null, e) throw Error(N(300));
    t === null || Lt || (t = t.dependencies, t !== null && kc(t) && (Lt = !0));
  }
  function Sg(t, e, a, l) {
    Z = t;
    var n = 0;
    do {
      if (vu && (gu = null), Li = 0, vu = !1, 25 <= n) throw Error(N(301));
      if (n += 1, xt = ht = null, t.updateQueue != null) {
        var u = t.updateQueue;
        u.lastEffect = null, u.events = null, u.stores = null, u.memoCache != null && (u.memoCache.index = 0);
      }
      G.H = mN, u = e(a, l);
    } while (vu);
    return u;
  }
  function iN() {
    var t = G.H, e = t.useState()[0];
    return e = typeof e.then == "function" ? to(e) : e, t = t.useState()[0], (ht !== null ? ht.memoizedState : null) !== t && (Z.flags |= 1024), e;
  }
  function vd() {
    var t = Mc !== 0;
    return Mc = 0, t;
  }
  function gd(t, e, a) {
    e.updateQueue = t.updateQueue, e.flags &= -2053, t.lanes &= ~a;
  }
  function yd(t) {
    if (Dc) {
      for (t = t.memoizedState; t !== null; ) {
        var e = t.queue;
        e !== null && (e.pending = null), t = t.next;
      }
      Dc = !1;
    }
    Pa = 0, xt = ht = Z = null, vu = !1, Li = Mc = 0, gu = null;
  }
  function ve() {
    var t = {
      memoizedState: null,
      baseState: null,
      baseQueue: null,
      queue: null,
      next: null
    };
    return xt === null ? Z.memoizedState = xt = t : xt = xt.next = t, xt;
  }
  function Ut() {
    if (ht === null) {
      var t = Z.alternate;
      t = t !== null ? t.memoizedState : null;
    } else t = ht.next;
    var e = xt === null ? Z.memoizedState : xt.next;
    if (e !== null)
      xt = e, ht = t;
    else {
      if (t === null)
        throw Z.alternate === null ? Error(N(467)) : Error(N(310));
      ht = t, t = {
        memoizedState: ht.memoizedState,
        baseState: ht.baseState,
        baseQueue: ht.baseQueue,
        queue: ht.queue,
        next: null
      }, xt === null ? Z.memoizedState = xt = t : xt = xt.next = t;
    }
    return xt;
  }
  function as() {
    return { lastEffect: null, events: null, stores: null, memoCache: null };
  }
  function to(t) {
    var e = Li;
    return Li += 1, gu === null && (gu = []), t = mg(gu, t, e), e = Z, (xt === null ? e.memoizedState : xt.next) === null && (e = e.alternate, G.H = e === null || e.memoizedState === null ? Jg : Wg), t;
  }
  function ls(t) {
    if (t !== null && typeof t == "object") {
      if (typeof t.then == "function") return to(t);
      if (t.$$typeof === Yb) return;
      if (t.$$typeof === Oa) return It(t);
    }
    throw Error(N(438, String(t)));
  }
  function bd(t) {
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
    if (e == null && (e = { data: [], index: 0 }), a === null && (a = as(), Z.updateQueue = a), a.memoCache = e, a = e.data[e.index], a === void 0)
      for (a = e.data[e.index] = Array(t), l = 0; l < t; l++)
        a[l] = jb;
    return e.index++, a;
  }
  function tl(t, e) {
    return typeof e == "function" ? e(t) : e;
  }
  function ic(t) {
    var e = Ut();
    return Sd(e, ht, t);
  }
  function Sd(t, e, a) {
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
        if (p !== s.lane ? (P & p) === p : (Pa & p) === p) {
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
            }), p === En && (f = !0);
          else if ((Pa & d) === d) {
            s = s.next, d === En && (f = !0);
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
            }, c === null ? (o = c = p, i = u) : c = c.next = p, Z.lanes |= d, Zl |= d;
          p = s.action, On && a(u, p), u = s.hasEagerState ? s.eagerState : a(u, p);
        } else
          d = {
            lane: p,
            revertLane: s.revertLane,
            gesture: s.gesture,
            action: s.action,
            hasEagerState: s.hasEagerState,
            eagerState: s.eagerState,
            next: null
          }, c === null ? (o = c = d, i = u) : c = c.next = d, Z.lanes |= p, Zl |= p;
        s = s.next;
      } while (s !== null && s !== e);
      if (c === null ? i = u : c.next = o, !Ye(u, t.memoizedState) && (Lt = !0, f && (a = hu, a !== null)))
        throw a;
      t.memoizedState = u, t.baseState = i, t.baseQueue = c, l.lastRenderedState = u;
    }
    return n === null && (l.lanes = 0), [t.memoizedState, l.dispatch];
  }
  function Nf(t) {
    var e = Ut(), a = e.queue;
    if (a === null) throw Error(N(311));
    a.lastRenderedReducer = t;
    var l = a.dispatch, n = a.pending, u = e.memoizedState;
    if (n !== null) {
      a.pending = null;
      var i = n = n.next;
      do
        u = t(u, i.action), i = i.next;
      while (i !== n);
      Ye(u, e.memoizedState) || (Lt = !0), e.memoizedState = u, e.baseQueue === null && (e.baseState = u), a.lastRenderedState = u;
    }
    return [u, l];
  }
  function Ng(t, e, a) {
    var l = Z, n = Ut(), u = K;
    if (u) {
      if (a === void 0) throw Error(N(407));
      a = a();
    } else a = e();
    var i = !Ye(
      (ht || n).memoizedState,
      a
    );
    if (i && (n.memoizedState = a, Lt = !0), n = n.queue, Nd(Eg.bind(null, l, n, t), [
      t
    ]), t = n.getSnapshot !== e || i || xt !== null && (xt.memoizedState.tag & 1) !== 0, Eu(
      t ? 9 : 8,
      { destroy: void 0 },
      Tg.bind(null, l, n, a, e),
      null
    ), t) {
      if (l.flags |= 2048, pt === null) throw Error(N(349));
      u || (Pa & 127) !== 0 || wg(l, e, a);
    }
    return a;
  }
  function wg(t, e, a) {
    t.flags |= 16384, t = { getSnapshot: e, value: a }, e = Z.updateQueue, e === null ? (e = as(), Z.updateQueue = e, e.stores = [t]) : (a = e.stores, a === null ? e.stores = [t] : a.push(t));
  }
  function Tg(t, e, a, l) {
    e.value = a, e.getSnapshot = l, zg(e) && Og(t);
  }
  function Eg(t, e, a) {
    return a(function() {
      zg(e) && Og(t);
    });
  }
  function zg(t) {
    var e = t.getSnapshot;
    t = t.value;
    try {
      var a = e();
      return !Ye(t, a);
    } catch {
      return !0;
    }
  }
  function Og(t) {
    var e = Mn(t, 2);
    e !== null && Oe(e, t, 2);
  }
  function sr(t) {
    var e = ve();
    if (typeof t == "function") {
      var a = t;
      if (t = a(), On) {
        Ol(!0);
        try {
          a();
        } finally {
          Ol(!1);
        }
      }
    }
    return e.memoizedState = e.baseState = t, e.queue = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: tl,
      lastRenderedState: t
    }, e;
  }
  function kg(t, e, a, l) {
    return t.baseState = a, Sd(
      t,
      ht,
      typeof l == "function" ? l : tl
    );
  }
  function oN(t, e, a, l, n) {
    if (us(t)) throw Error(N(485));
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
      G.T !== null ? a(!0) : u.isTransition = !1, l(u), a = e.pending, a === null ? (u.next = e.pending = u, Cg(e, u)) : (u.next = a.next, e.pending = a.next = u);
    }
  }
  function Cg(t, e) {
    var a = e.action, l = e.payload, n = t.state;
    if (e.isTransition) {
      var u = G.T, i = {};
      i.types = u !== null ? u.types : null, G.T = i;
      try {
        var o = a(n, l), c = G.S;
        c !== null && c(i, o), pp(t, e, o);
      } catch (s) {
        fr(t, e, s);
      } finally {
        u !== null && i.types !== null && (u.types = i.types), G.T = u;
      }
    } else
      try {
        u = a(n, l), pp(t, e, u);
      } catch (s) {
        fr(t, e, s);
      }
  }
  function pp(t, e, a) {
    a !== null && typeof a == "object" && typeof a.then == "function" ? a.then(
      function(l) {
        vp(t, e, l);
      },
      function(l) {
        return fr(t, e, l);
      }
    ) : vp(t, e, a);
  }
  function vp(t, e, a) {
    e.status = "fulfilled", e.value = a, _g(e), t.state = a, e = t.pending, e !== null && (a = e.next, a === e ? t.pending = null : (a = a.next, e.next = a, Cg(t, a)));
  }
  function fr(t, e, a) {
    var l = t.pending;
    if (t.pending = null, l !== null) {
      l = l.next;
      do
        e.status = "rejected", e.reason = a, _g(e), e = e.next;
      while (e !== l);
    }
    t.action = null;
  }
  function _g(t) {
    t = t.listeners;
    for (var e = 0; e < t.length; e++) (0, t[e])();
  }
  function Ag(t, e) {
    return e;
  }
  function gp(t, e) {
    if (K) {
      var a = pt.formState;
      if (a !== null) {
        t: {
          var l = Z;
          if (K) {
            if (wt) {
              e: {
                for (var n = wt, u = Pe; n.nodeType !== 8; ) {
                  if (!u) {
                    n = null;
                    break e;
                  }
                  if (n = ta(
                    n.nextSibling
                  ), n === null) {
                    n = null;
                    break e;
                  }
                }
                u = n.data, n = u === "F!" || u === "F" ? n : null;
              }
              if (n) {
                wt = ta(
                  n.nextSibling
                ), l = n.data === "F!";
                break t;
              }
            }
            Ql(l);
          }
          l = !1;
        }
        l && (e = a[0]);
      }
    }
    return a = ve(), a.memoizedState = a.baseState = e, l = {
      pending: null,
      lanes: 0,
      dispatch: null,
      lastRenderedReducer: Ag,
      lastRenderedState: e
    }, a.queue = l, a = Zg.bind(
      null,
      Z,
      l
    ), l.dispatch = a, l = sr(!1), u = zd.bind(
      null,
      Z,
      !1,
      l.queue
    ), l = ve(), n = {
      state: e,
      dispatch: null,
      action: t,
      pending: null
    }, l.queue = n, a = oN.bind(
      null,
      Z,
      n,
      u,
      a
    ), n.dispatch = a, l.memoizedState = t, [e, a, !1];
  }
  function yp(t) {
    var e = Ut();
    return Dg(e, ht, t);
  }
  function Dg(t, e, a) {
    if (e = Sd(
      t,
      e,
      Ag
    )[0], t = ic(tl)[0], typeof e == "object" && e !== null && typeof e.then == "function")
      try {
        var l = to(e);
      } catch (i) {
        throw i === Hu ? es : i;
      }
    else l = e;
    e = Ut();
    var n = e.queue, u = n.dispatch;
    return a !== e.memoizedState && (Z.flags |= 2048, Eu(
      9,
      { destroy: void 0 },
      cN.bind(null, n, a),
      null
    )), [l, u, t];
  }
  function cN(t, e) {
    t.action = e;
  }
  function bp(t) {
    var e = Ut(), a = ht;
    if (a !== null)
      return Dg(e, a, t);
    Ut(), e = e.memoizedState, a = Ut();
    var l = a.queue.dispatch;
    return a.memoizedState = t, [e, l, !1];
  }
  function Eu(t, e, a, l) {
    return t = { tag: t, create: a, deps: l, inst: e, next: null }, e = Z.updateQueue, e === null && (e = as(), Z.updateQueue = e), a = e.lastEffect, a === null ? e.lastEffect = t.next = t : (l = a.next, a.next = t, t.next = l, e.lastEffect = t), t;
  }
  function Mg() {
    return Ut().memoizedState;
  }
  function oc(t, e, a, l) {
    var n = ve();
    Z.flags |= t, n.memoizedState = Eu(
      1 | e,
      { destroy: void 0 },
      a,
      l === void 0 ? null : l
    );
  }
  function ns(t, e, a, l) {
    var n = Ut();
    l = l === void 0 ? null : l;
    var u = n.memoizedState.inst;
    ht !== null && l !== null && hd(l, ht.memoizedState.deps) ? n.memoizedState = Eu(e, u, a, l) : (Z.flags |= t, n.memoizedState = Eu(
      1 | e,
      u,
      a,
      l
    ));
  }
  function Sp(t, e) {
    oc(8390656, 8, t, e);
  }
  function Nd(t, e) {
    ns(2048, 8, t, e);
  }
  function sN(t) {
    Z.flags |= 4;
    var e = Z.updateQueue;
    if (e === null)
      e = as(), Z.updateQueue = e, e.events = [t];
    else {
      var a = e.events;
      a === null ? e.events = [t] : a.push(t);
    }
  }
  function Bg(t) {
    var e = Ut().memoizedState;
    return sN({ ref: e, nextImpl: t }), function() {
      if ((ut & 2) !== 0) throw Error(N(440));
      return e.impl.apply(void 0, arguments);
    };
  }
  function Rg(t, e) {
    return ns(4, 2, t, e);
  }
  function Ug(t, e) {
    return ns(4, 4, t, e);
  }
  function Hg(t, e) {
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
  function xg(t, e, a) {
    a = a != null ? a.concat([t]) : null, ns(4, 4, Hg.bind(null, e, t), a);
  }
  function wd() {
  }
  function qg(t, e) {
    var a = Ut();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    return e !== null && hd(e, l[1]) ? l[0] : (a.memoizedState = [t, e], t);
  }
  function Lg(t, e) {
    var a = Ut();
    e = e === void 0 ? null : e;
    var l = a.memoizedState;
    if (e !== null && hd(e, l[1]))
      return l[0];
    if (l = t(), On) {
      Ol(!0);
      try {
        t();
      } finally {
        Ol(!1);
      }
    }
    return a.memoizedState = [l, e], l;
  }
  function Td(t, e, a) {
    return a === void 0 || (Pa & 1073741824) !== 0 && (P & 261930) === 0 ? t.memoizedState = e : (t.memoizedState = a, t = Dy(), Z.lanes |= t, Zl |= t, a);
  }
  function jg(t, e, a, l) {
    return Ye(a, e) ? a : Xl.current !== null ? (t = Td(t, a, l), Ye(t, e) || (Lt = !0), t) : (Pa & 106) === 0 || (Pa & 1073741824) !== 0 && (P & 261930) === 0 ? (Lt = !0, t.memoizedState = a) : (t = Dy(), Z.lanes |= t, Zl |= t, e);
  }
  function Yg(t, e, a, l, n) {
    var u = it.p;
    it.p = u !== 0 && 8 > u ? u : 8;
    var i = G.T, o = {};
    o.types = i !== null ? i.types : null, G.T = o, zd(t, !1, e, a);
    try {
      var c = n(), s = G.S;
      if (s !== null && s(o, c), c !== null && typeof c == "object" && typeof c.then == "function") {
        var f = nN(
          c,
          l
        );
        zi(
          t,
          e,
          f,
          je(t)
        );
      } else
        zi(
          t,
          e,
          l,
          je(t)
        );
    } catch (p) {
      zi(
        t,
        e,
        { then: function() {
        }, status: "rejected", reason: p },
        je()
      );
    } finally {
      it.p = u, i !== null && o.types !== null && (i.types = o.types), G.T = i;
    }
  }
  function fN() {
  }
  function rr(t, e, a, l) {
    if (t.tag !== 5) throw Error(N(476));
    var n = Gg(t).queue;
    Yg(
      t,
      n,
      e,
      vn,
      a === null ? fN : function() {
        return Qg(t), a(l);
      }
    );
  }
  function Gg(t) {
    var e = t.memoizedState;
    if (e !== null) return e;
    e = {
      memoizedState: vn,
      baseState: vn,
      baseQueue: null,
      queue: {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: tl,
        lastRenderedState: vn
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
        lastRenderedReducer: tl,
        lastRenderedState: a
      },
      next: null
    }, t.memoizedState = e, t = t.alternate, t !== null && (t.memoizedState = e), e;
  }
  function Qg(t) {
    var e = Gg(t);
    e.next === null && (e = t.alternate.memoizedState), zi(
      t,
      e.next.queue,
      {},
      je()
    );
  }
  function Ed() {
    return It(Du);
  }
  function Xg() {
    return Ut().memoizedState;
  }
  function Vg() {
    return Ut().memoizedState;
  }
  function rN(t) {
    for (var e = t.return; e !== null; ) {
      switch (e.tag) {
        case 24:
        case 3:
          var a = je();
          t = Rl(a);
          var l = Ul(e, t, a);
          l !== null && (Oe(l, e, a), wi(l, e, a)), e = { cache: cd() }, t.payload = e;
          return;
      }
      e = e.return;
    }
  }
  function dN(t, e, a) {
    var l = je();
    a = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, us(t) ? $g(e, a) : (a = ud(t, e, a, l), a !== null && (Oe(a, t, l), Kg(a, e, l)));
  }
  function Zg(t, e, a) {
    var l = je();
    zi(t, e, a, l);
  }
  function zi(t, e, a, l) {
    var n = {
      lane: l,
      revertLane: 0,
      gesture: null,
      action: a,
      hasEagerState: !1,
      eagerState: null,
      next: null
    };
    if (us(t)) $g(e, n);
    else {
      var u = t.alternate;
      if (t.lanes === 0 && (u === null || u.lanes === 0) && (u = e.lastRenderedReducer, u !== null))
        try {
          var i = e.lastRenderedState, o = u(i, a);
          if (n.hasEagerState = !0, n.eagerState = o, Ye(o, i))
            return Pc(t, e, n, 0), pt === null && Ic(), !1;
        } catch {
        }
      if (a = ud(t, e, n, l), a !== null)
        return Oe(a, t, l), Kg(a, e, l), !0;
    }
    return !1;
  }
  function zd(t, e, a, l) {
    if (l = {
      lane: 2,
      revertLane: Hd(),
      gesture: null,
      action: l,
      hasEagerState: !1,
      eagerState: null,
      next: null
    }, us(t)) {
      if (e) throw Error(N(479));
    } else
      e = ud(
        t,
        a,
        l,
        2
      ), e !== null && Oe(e, t, 2);
  }
  function us(t) {
    var e = t.alternate;
    return t === Z || e !== null && e === Z;
  }
  function $g(t, e) {
    vu = Dc = !0;
    var a = t.pending;
    a === null ? e.next = e : (e.next = a.next, a.next = e), t.pending = e;
  }
  function Kg(t, e, a) {
    if ((a & 4194048) !== 0) {
      var l = e.lanes;
      l &= t.pendingLanes, a |= l, e.lanes = a, Mv(t, a);
    }
  }
  var Bc = {
    readContext: It,
    use: ls,
    useCallback: Bt,
    useContext: Bt,
    useEffect: Bt,
    useImperativeHandle: Bt,
    useLayoutEffect: Bt,
    useInsertionEffect: Bt,
    useMemo: Bt,
    useReducer: Bt,
    useRef: Bt,
    useState: Bt,
    useDebugValue: Bt,
    useDeferredValue: Bt,
    useTransition: Bt,
    useSyncExternalStore: Bt,
    useId: Bt,
    useHostTransitionStatus: Bt,
    useFormState: Bt,
    useActionState: Bt,
    useOptimistic: Bt,
    useMemoCache: Bt,
    useCacheRefresh: Bt,
    useEffectEvent: Bt
  }, Jg = {
    readContext: It,
    use: ls,
    useCallback: function(t, e) {
      return ve().memoizedState = [
        t,
        e === void 0 ? null : e
      ], t;
    },
    useContext: It,
    useEffect: Sp,
    useImperativeHandle: function(t, e, a) {
      a = a != null ? a.concat([t]) : null, oc(
        4194308,
        4,
        Hg.bind(null, e, t),
        a
      );
    },
    useLayoutEffect: function(t, e) {
      return oc(4194308, 4, t, e);
    },
    useInsertionEffect: function(t, e) {
      oc(4, 2, t, e);
    },
    useMemo: function(t, e) {
      var a = ve();
      e = e === void 0 ? null : e;
      var l = t();
      if (On) {
        Ol(!0);
        try {
          t();
        } finally {
          Ol(!1);
        }
      }
      return a.memoizedState = [l, e], l;
    },
    useReducer: function(t, e, a) {
      var l = ve();
      if (a !== void 0) {
        var n = a(e);
        if (On) {
          Ol(!0);
          try {
            a(e);
          } finally {
            Ol(!1);
          }
        }
      } else n = e;
      return l.memoizedState = l.baseState = n, t = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: t,
        lastRenderedState: n
      }, l.queue = t, t = t.dispatch = dN.bind(
        null,
        Z,
        t
      ), [l.memoizedState, t];
    },
    useRef: function(t) {
      var e = ve();
      return t = { current: t }, e.memoizedState = t;
    },
    useState: function(t) {
      t = sr(t);
      var e = t.queue, a = Zg.bind(null, Z, e);
      return e.dispatch = a, [t.memoizedState, a];
    },
    useDebugValue: wd,
    useDeferredValue: function(t, e) {
      var a = ve();
      return Td(a, t, e);
    },
    useTransition: function() {
      var t = sr(!1);
      return t = Yg.bind(
        null,
        Z,
        t.queue,
        !0,
        !1
      ), ve().memoizedState = t, [!1, t];
    },
    useSyncExternalStore: function(t, e, a) {
      var l = Z, n = ve();
      if (K) {
        if (a === void 0)
          throw Error(N(407));
        a = a();
      } else {
        if (a = e(), pt === null)
          throw Error(N(349));
        (P & 127) !== 0 || wg(l, e, a);
      }
      n.memoizedState = a;
      var u = { value: a, getSnapshot: e };
      return n.queue = u, Sp(Eg.bind(null, l, u, t), [
        t
      ]), l.flags |= 2048, Eu(
        9,
        { destroy: void 0 },
        Tg.bind(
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
      var t = ve(), e = pt.identifierPrefix;
      if (K) {
        var a = _a, l = Ca;
        a = (l & ~(1 << 32 - Le(l) - 1)).toString(32) + a, e = "_" + e + "R_" + a, a = Mc++, 0 < a && (e += "H" + a.toString(32)), e += "_";
      } else
        a = uN++, e = "_" + e + "r_" + a.toString(32) + "_";
      return t.memoizedState = e;
    },
    useHostTransitionStatus: Ed,
    useFormState: gp,
    useActionState: gp,
    useOptimistic: function(t) {
      var e = ve();
      e.memoizedState = e.baseState = t;
      var a = {
        pending: null,
        lanes: 0,
        dispatch: null,
        lastRenderedReducer: null,
        lastRenderedState: null
      };
      return e.queue = a, e = zd.bind(
        null,
        Z,
        !0,
        a
      ), a.dispatch = e, [t, e];
    },
    useMemoCache: bd,
    useCacheRefresh: function() {
      return ve().memoizedState = rN.bind(
        null,
        Z
      );
    },
    useEffectEvent: function(t) {
      var e = ve(), a = { impl: t };
      return e.memoizedState = a, function() {
        if ((ut & 2) !== 0)
          throw Error(N(440));
        return a.impl.apply(void 0, arguments);
      };
    }
  }, Wg = {
    readContext: It,
    use: ls,
    useCallback: qg,
    useContext: It,
    useEffect: Nd,
    useImperativeHandle: xg,
    useInsertionEffect: Rg,
    useLayoutEffect: Ug,
    useMemo: Lg,
    useReducer: ic,
    useRef: Mg,
    useState: function() {
      return ic(tl);
    },
    useDebugValue: wd,
    useDeferredValue: function(t, e) {
      var a = Ut();
      return jg(
        a,
        ht.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = ic(tl)[0], e = Ut().memoizedState;
      return [
        typeof t == "boolean" ? t : to(t),
        e
      ];
    },
    useSyncExternalStore: Ng,
    useId: Xg,
    useHostTransitionStatus: Ed,
    useFormState: yp,
    useActionState: yp,
    useOptimistic: function(t, e) {
      var a = Ut();
      return kg(a, ht, t, e);
    },
    useMemoCache: bd,
    useCacheRefresh: Vg,
    useEffectEvent: Bg
  }, mN = {
    readContext: It,
    use: ls,
    useCallback: qg,
    useContext: It,
    useEffect: Nd,
    useImperativeHandle: xg,
    useInsertionEffect: Rg,
    useLayoutEffect: Ug,
    useMemo: Lg,
    useReducer: Nf,
    useRef: Mg,
    useState: function() {
      return Nf(tl);
    },
    useDebugValue: wd,
    useDeferredValue: function(t, e) {
      var a = Ut();
      return ht === null ? Td(a, t, e) : jg(
        a,
        ht.memoizedState,
        t,
        e
      );
    },
    useTransition: function() {
      var t = Nf(tl)[0], e = Ut().memoizedState;
      return [
        typeof t == "boolean" ? t : to(t),
        e
      ];
    },
    useSyncExternalStore: Ng,
    useId: Xg,
    useHostTransitionStatus: Ed,
    useFormState: bp,
    useActionState: bp,
    useOptimistic: function(t, e) {
      var a = Ut();
      return ht !== null ? kg(a, ht, t, e) : (a.baseState = t, [t, a.queue.dispatch]);
    },
    useMemoCache: bd,
    useCacheRefresh: Vg,
    useEffectEvent: Bg
  };
  function wf(t, e, a, l) {
    e = t.memoizedState, a = a(l, e), a = a == null ? e : vt({}, e, a), t.memoizedState = a, t.lanes === 0 && (t.updateQueue.baseState = a);
  }
  var dr = {
    enqueueSetState: function(t, e, a) {
      t = t._reactInternals;
      var l = je(), n = Rl(l);
      n.payload = e, a != null && (n.callback = a), e = Ul(t, n, l), e !== null && (Oe(e, t, l), wi(e, t, l));
    },
    enqueueReplaceState: function(t, e, a) {
      t = t._reactInternals;
      var l = je(), n = Rl(l);
      n.tag = 1, n.payload = e, a != null && (n.callback = a), e = Ul(t, n, l), e !== null && (Oe(e, t, l), wi(e, t, l));
    },
    enqueueForceUpdate: function(t, e) {
      t = t._reactInternals;
      var a = je(), l = Rl(a);
      l.tag = 2, e != null && (l.callback = e), e = Ul(t, l, a), e !== null && (Oe(e, t, a), wi(e, t, a));
    }
  };
  function Np(t, e, a, l, n, u, i) {
    return t = t.stateNode, typeof t.shouldComponentUpdate == "function" ? t.shouldComponentUpdate(l, u, i) : e.prototype && e.prototype.isPureReactComponent ? !Ri(a, l) || !Ri(n, u) : !0;
  }
  function wp(t, e, a, l) {
    t = e.state, typeof e.componentWillReceiveProps == "function" && e.componentWillReceiveProps(a, l), typeof e.UNSAFE_componentWillReceiveProps == "function" && e.UNSAFE_componentWillReceiveProps(a, l), e.state !== t && dr.enqueueReplaceState(e, e.state, null);
  }
  function kn(t, e) {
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
  function Fg(t) {
    Tc(t);
  }
  function Ig(t) {
    console.error(t);
  }
  function Pg(t) {
    Tc(t);
  }
  function Rc(t, e) {
    try {
      var a = t.onUncaughtError;
      a(e.value, { componentStack: e.stack });
    } catch (l) {
      setTimeout(function() {
        throw l;
      });
    }
  }
  function Tp(t, e, a) {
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
  function mr(t, e, a) {
    return a = Rl(a), a.tag = 3, a.payload = { element: null }, a.callback = function() {
      Rc(t, e);
    }, a;
  }
  function ty(t) {
    return t = Rl(t), t.tag = 3, t;
  }
  function ey(t, e, a, l) {
    var n = a.type.getDerivedStateFromError;
    if (typeof n == "function") {
      var u = l.value;
      t.payload = function() {
        return n(u);
      }, t.callback = function() {
        Tp(e, a, l);
      };
    }
    var i = a.stateNode;
    i !== null && typeof i.componentDidCatch == "function" && (t.callback = function() {
      Tp(e, a, l), typeof n != "function" && (ql === null ? ql = /* @__PURE__ */ new Set([this]) : ql.add(this));
      var o = l.stack;
      this.componentDidCatch(l.value, {
        componentStack: o !== null ? o : ""
      });
    });
  }
  function hN(t, e, a, l, n) {
    if (a.flags |= 32768, l !== null && typeof l == "object" && typeof l.then == "function") {
      if (e = a.alternate, e !== null && wn(
        e,
        a,
        n,
        !0
      ), a = ae.current, a !== null) {
        switch (a.tag) {
          case 31:
          case 13:
          case 19:
            return ie === null ? Gc() : a.alternate === null && Rt === 0 && (Rt = 3), a.flags &= -257, a.flags |= 65536, a.lanes = n, l === Cc ? a.flags |= 16384 : (e = a.updateQueue, e === null ? a.updateQueue = /* @__PURE__ */ new Set([l]) : e.add(l), _f(t, l, n)), !1;
          case 22:
            return a.flags |= 65536, l === Cc ? a.flags |= 16384 : (e = a.updateQueue, e === null ? (e = {
              transitions: null,
              markerInstances: null,
              retryQueue: /* @__PURE__ */ new Set([l])
            }, a.updateQueue = e) : (a = e.retryQueue, a === null ? e.retryQueue = /* @__PURE__ */ new Set([l]) : a.add(l)), _f(t, l, n)), !1;
        }
        throw Error(N(435, a.tag));
      }
      return _f(t, l, n), Gc(), !1;
    }
    if (K)
      return e = ae.current, e !== null ? ((e.flags & 65536) === 0 && (e.flags |= 256), e.flags |= 65536, e.lanes = n, l !== er && (t = Error(N(422), { cause: l }), Hi(Ie(t, a)))) : (l !== er && (e = Error(N(423), {
        cause: l
      }), Hi(
        Ie(e, a)
      )), t = t.current.alternate, t.flags |= 65536, n &= -n, t.lanes |= n, l = Ie(l, a), n = mr(
        t.stateNode,
        l,
        n
      ), Sf(t, n), Rt !== 4 && (Rt = 2)), !1;
    var u = Error(N(520), { cause: l });
    if (u = Ie(u, a), _i === null ? _i = [u] : _i.push(u), Rt !== 4 && (Rt = 2), e === null) return !0;
    l = Ie(l, a), a = e;
    do {
      switch (a.tag) {
        case 3:
          return a.flags |= 65536, t = n & -n, a.lanes |= t, t = mr(a.stateNode, l, t), Sf(a, t), !1;
        case 1:
          if (e = a.type, u = a.stateNode, (a.flags & 128) === 0 && (typeof e.getDerivedStateFromError == "function" || u !== null && typeof u.componentDidCatch == "function" && (ql === null || !ql.has(u))))
            return a.flags |= 65536, n &= -n, a.lanes |= n, n = ty(n), ey(
              n,
              t,
              a,
              l
            ), Sf(a, n), !1;
          break;
        case 22:
          if (a.memoizedState !== null)
            return a.flags |= 65536, !1;
      }
      a = a.return;
    } while (a !== null);
    return !1;
  }
  var Od = Error(N(461)), Lt = !1;
  function Yt(t, e, a, l) {
    e.child = t === null ? pg(e, null, a, l) : zn(
      e,
      t.child,
      a,
      l
    );
  }
  function Ep(t, e, a, l, n) {
    a = a.render;
    var u = e.ref;
    if ("ref" in l) {
      var i = {};
      for (var o in l)
        o !== "ref" && (i[o] = l[o]);
    } else i = l;
    return Tn(e), l = pd(
      t,
      e,
      a,
      i,
      u,
      n
    ), o = vd(), t !== null && !Lt ? (gd(t, e, n), el(t, e, n)) : (K && o && ts(e), e.flags |= 1, Yt(t, e, l, n), e.child);
  }
  function zp(t, e, a, l, n) {
    if (t === null) {
      var u = a.type;
      return typeof u == "function" && !id(u) && u.defaultProps === void 0 && a.compare === null ? (e.tag = 15, e.type = u, ay(
        t,
        e,
        u,
        l,
        n
      )) : (t = lc(
        a.type,
        null,
        l,
        e,
        e.mode,
        n
      ), t.ref = e.ref, t.return = e, e.child = t);
    }
    if (u = t.child, !Cd(t, n)) {
      var i = u.memoizedProps;
      if (a = a.compare, a = a !== null ? a : Ri, a(i, l) && t.ref === e.ref)
        return el(t, e, n);
    }
    return e.flags |= 1, t = Ja(u, l), t.ref = e.ref, t.return = e, e.child = t;
  }
  function ay(t, e, a, l, n) {
    if (t !== null) {
      var u = t.memoizedProps;
      if (Ri(u, l) && t.ref === e.ref)
        if (Lt = !1, e.pendingProps = l = u, Cd(t, n))
          (t.flags & 131072) !== 0 && (Lt = !0);
        else
          return e.lanes = t.lanes, el(t, e, n);
    }
    return hr(
      t,
      e,
      a,
      l,
      n
    );
  }
  function ly(t, e, a, l) {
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
        return Op(
          t,
          e,
          u,
          a,
          l
        );
      }
      if ((a & 536870912) !== 0)
        e.memoizedState = { baseLanes: 0, cachePool: null }, t !== null && uc(
          e,
          u !== null ? u.cachePool : null
        ), u !== null ? hp(e, u) : or(), yg(e);
      else
        return l = e.lanes = 536870912, Op(
          t,
          e,
          u !== null ? u.baseLanes | a : a,
          a,
          l
        );
    } else
      u !== null ? (uc(e, u.cachePool), hp(e, u), xl(), e.memoizedState = null) : (t !== null && uc(e, null), or(), xl());
    return Yt(t, e, n, a), e.child;
  }
  function Oi(t, e) {
    return t !== null && t.tag === 22 || e.stateNode !== null || (e.stateNode = {
      _visibility: 1,
      _pendingMarkers: null,
      _retryCache: null,
      _transitions: null
    }), e.sibling;
  }
  function Op(t, e, a, l, n) {
    var u = sd();
    return u = u === null ? null : { parent: qt._currentValue, pool: u }, e.memoizedState = {
      baseLanes: a,
      cachePool: u
    }, t !== null && uc(e, null), or(), yg(e), t !== null && wn(t, e, l, !0), e.childLanes = n, null;
  }
  function cc(t, e) {
    return e = is(
      { mode: e.mode, children: e.children },
      t.mode
    ), e.ref = t.ref, t.child = e, e.return = t, e;
  }
  function kp(t, e, a) {
    return zn(e, t.child, null, a), t = cc(e, e.pendingProps), t.flags |= 2, Re(e), e.memoizedState = null, t;
  }
  function pN(t, e, a) {
    var l = e.pendingProps, n = (e.flags & 128) !== 0;
    if (e.flags &= -129, t === null) {
      if (K) {
        if (l.mode === "hidden")
          return t = cc(e, l), e.lanes = 536870912, t.memoizedState = { baseLanes: 0, cachePool: null }, Oi(null, t);
        if (cr(e), (t = wt) ? (t = l0(
          t,
          Pe
        ), t = t !== null && t.data === "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Gl !== null ? { id: Ca, overflow: _a } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = cg(t), a.return = e, e.child = a, Jt = e, wt = null)) : t = null, t === null) throw Ql(e);
        return e.lanes = 536870912, null;
      }
      return cc(e, l);
    }
    var u = t.memoizedState;
    if (u !== null) {
      var i = u.dehydrated;
      if (cr(e), n)
        if (e.flags & 256)
          e.flags &= -257, e = kp(
            t,
            e,
            a
          );
        else if (e.memoizedState !== null)
          e.child = t.child, e.flags |= 128, e = null;
        else throw Error(N(558));
      else if (Lt || wn(t, e, a, !1), n = (a & t.childLanes) !== 0, Lt || n) {
        if (Xl.current === null) {
          if (l = pt, l !== null && (i = Bv(l, a), i !== 0 && i !== u.retryLane))
            throw u.retryLane = i, Mn(t, i), Oe(l, t, i), Od;
          Gc();
        }
        e = kp(
          t,
          e,
          a
        );
      } else
        t = u.treeContext, wt = ta(i.nextSibling), Jt = e, K = !0, Bl = null, Pe = !1, t !== null && fg(e, t), e = cc(e, l), e.flags |= 134221824;
      return e;
    }
    return t = Ja(t.child, {
      mode: l.mode,
      children: l.children
    }), t.ref = e.ref, e.child = t, t.return = e, t;
  }
  function Wn(t, e) {
    var a = e.ref;
    if (a === null)
      t !== null && t.ref !== null && (e.flags |= 4194816);
    else {
      if (typeof a != "function" && typeof a != "object")
        throw Error(N(284));
      (t === null || t.ref !== a) && (e.flags |= 4194816);
    }
  }
  function hr(t, e, a, l, n) {
    return Tn(e), a = pd(
      t,
      e,
      a,
      l,
      void 0,
      n
    ), l = vd(), t !== null && !Lt ? (gd(t, e, n), el(t, e, n)) : (K && l && ts(e), e.flags |= 1, Yt(t, e, a, n), e.child);
  }
  function Cp(t, e, a, l, n, u) {
    return Tn(e), e.updateQueue = null, a = Sg(
      e,
      l,
      a,
      n
    ), bg(t), l = vd(), t !== null && !Lt ? (gd(t, e, u), el(t, e, u)) : (K && l && ts(e), e.flags |= 1, Yt(t, e, a, u), e.child);
  }
  function _p(t, e, a, l, n) {
    if (Tn(e), e.stateNode === null) {
      var u = ou, i = a.contextType;
      typeof i == "object" && i !== null && (u = It(i)), u = new a(l, u), e.memoizedState = u.state !== null && u.state !== void 0 ? u.state : null, u.updater = dr, e.stateNode = u, u._reactInternals = e, u = e.stateNode, u.props = l, u.state = e.memoizedState, u.refs = {}, rd(e), i = a.contextType, u.context = typeof i == "object" && i !== null ? It(i) : ou, u.state = e.memoizedState, i = a.getDerivedStateFromProps, typeof i == "function" && (wf(
        e,
        a,
        i,
        l
      ), u.state = e.memoizedState), typeof a.getDerivedStateFromProps == "function" || typeof u.getSnapshotBeforeUpdate == "function" || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (i = u.state, typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount(), i !== u.state && dr.enqueueReplaceState(u, u.state, null), Ei(e, l, u, n), Ti(), u.state = e.memoizedState), typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !0;
    } else if (t === null) {
      u = e.stateNode;
      var o = e.memoizedProps, c = kn(a, o);
      u.props = c;
      var s = u.context, f = a.contextType;
      i = ou, typeof f == "object" && f !== null && (i = It(f));
      var p = a.getDerivedStateFromProps;
      f = typeof p == "function" || typeof u.getSnapshotBeforeUpdate == "function", o = e.pendingProps !== o, f || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (o || s !== i) && wp(
        e,
        u,
        l,
        i
      ), El = !1;
      var d = e.memoizedState;
      u.state = d, Ei(e, l, u, n), Ti(), s = e.memoizedState, o || d !== s || El ? (typeof p == "function" && (wf(
        e,
        a,
        p,
        l
      ), s = e.memoizedState), (c = El || Np(
        e,
        a,
        c,
        l,
        d,
        s,
        i
      )) ? (f || typeof u.UNSAFE_componentWillMount != "function" && typeof u.componentWillMount != "function" || (typeof u.componentWillMount == "function" && u.componentWillMount(), typeof u.UNSAFE_componentWillMount == "function" && u.UNSAFE_componentWillMount()), typeof u.componentDidMount == "function" && (e.flags |= 4194308)) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), e.memoizedProps = l, e.memoizedState = s), u.props = l, u.state = s, u.context = i, l = c) : (typeof u.componentDidMount == "function" && (e.flags |= 4194308), l = !1);
    } else {
      u = e.stateNode, ur(t, e), i = e.memoizedProps, f = kn(a, i), u.props = f, p = e.pendingProps, d = u.context, s = a.contextType, c = ou, typeof s == "object" && s !== null && (c = It(s)), o = a.getDerivedStateFromProps, (s = typeof o == "function" || typeof u.getSnapshotBeforeUpdate == "function") || typeof u.UNSAFE_componentWillReceiveProps != "function" && typeof u.componentWillReceiveProps != "function" || (i !== p || d !== c) && wp(
        e,
        u,
        l,
        c
      ), El = !1, d = e.memoizedState, u.state = d, Ei(e, l, u, n), Ti();
      var h = e.memoizedState;
      i !== p || d !== h || El || t !== null && t.dependencies !== null && kc(t.dependencies) ? (typeof o == "function" && (wf(
        e,
        a,
        o,
        l
      ), h = e.memoizedState), (f = El || Np(
        e,
        a,
        f,
        l,
        d,
        h,
        c
      ) || t !== null && t.dependencies !== null && kc(t.dependencies)) ? (s || typeof u.UNSAFE_componentWillUpdate != "function" && typeof u.componentWillUpdate != "function" || (typeof u.componentWillUpdate == "function" && u.componentWillUpdate(l, h, c), typeof u.UNSAFE_componentWillUpdate == "function" && u.UNSAFE_componentWillUpdate(
        l,
        h,
        c
      )), typeof u.componentDidUpdate == "function" && (e.flags |= 4), typeof u.getSnapshotBeforeUpdate == "function" && (e.flags |= 1024)) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), e.memoizedProps = l, e.memoizedState = h), u.props = l, u.state = h, u.context = c, l = f) : (typeof u.componentDidUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 4), typeof u.getSnapshotBeforeUpdate != "function" || i === t.memoizedProps && d === t.memoizedState || (e.flags |= 1024), l = !1);
    }
    return u = l, Wn(t, e), l = (e.flags & 128) !== 0, u || l ? (u = e.stateNode, a = l && typeof a.getDerivedStateFromError != "function" ? null : u.render(), e.flags |= 1, t !== null && l ? (e.child = zn(
      e,
      t.child,
      null,
      n
    ), e.child = zn(
      e,
      null,
      a,
      n
    )) : Yt(t, e, a, n), e.memoizedState = u.state, t = e.child) : t = el(
      t,
      e,
      n
    ), t;
  }
  function Ap(t, e, a, l) {
    return Nn(), e.flags |= 256, Yt(t, e, a, l), e.child;
  }
  var pr = {
    dehydrated: null,
    treeContext: null,
    retryLane: 0,
    hydrationErrors: null
  };
  function vr(t) {
    return { baseLanes: t, cachePool: dg() };
  }
  function gr(t, e, a) {
    return t = t !== null ? t.childLanes & ~a : 0, e && (t |= He), t;
  }
  function ny(t, e, a) {
    var l = e.pendingProps, n = !1, u = (e.flags & 128) !== 0, i;
    if ((i = u) || (i = t !== null && t.memoizedState === null ? !1 : (te.current & 2) !== 0), i && (n = !0, e.flags &= -129), i = (e.flags & 32) !== 0, e.flags &= -33, t === null) {
      if (K) {
        if (n ? Hl(e) : xl(), (t = wt) ? (t = l0(
          t,
          Pe
        ), t = t !== null && t.data !== "&" ? t : null, t !== null && (e.memoizedState = {
          dehydrated: t,
          treeContext: Gl !== null ? { id: Ca, overflow: _a } : null,
          retryLane: 536870912,
          hydrationErrors: null
        }, a = cg(t), a.return = e, e.child = a, Jt = e, wt = null)) : t = null, t === null) throw Ql(e);
        return jd(t) ? e.lanes = 32 : e.lanes = 536870912, null;
      }
      return u = l.children, l = l.fallback, n ? (xl(), n = e.mode, u = is(
        { mode: "hidden", children: u },
        n
      ), l = gn(
        l,
        n,
        a,
        null
      ), u.return = e, l.return = e, u.sibling = l, e.child = u, l = e.child, l.memoizedState = vr(a), l.childLanes = gr(
        t,
        i,
        a
      ), e.memoizedState = pr, Oi(null, l)) : (Hl(e), kd(e, u));
    }
    var o = t.memoizedState;
    if (o !== null) {
      var c = o.dehydrated;
      if (c !== null)
        return vN(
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
    return n ? (xl(), n = l.fallback, u = e.mode, o = t.child, c = o.sibling, l = Ja(o, {
      mode: "hidden",
      children: l.children
    }), l.subtreeFlags = o.subtreeFlags & 1206910976, c !== null ? n = Ja(c, n) : (n = gn(
      n,
      u,
      a,
      null
    ), n.flags |= 2), n.return = e, l.return = e, l.sibling = n, e.child = l, Oi(null, l), l = e.child, n = t.child.memoizedState, n === null ? n = vr(a) : (u = n.cachePool, u !== null ? (o = qt._currentValue, u = u.parent !== o ? { parent: o, pool: o } : u) : u = dg(), n = {
      baseLanes: n.baseLanes | a,
      cachePool: u
    }), l.memoizedState = n, l.childLanes = gr(
      t,
      i,
      a
    ), e.memoizedState = pr, Oi(t.child, l)) : (Hl(e), a = t.child, t = a.sibling, a = Ja(a, {
      mode: "visible",
      children: l.children
    }), a.return = e, a.sibling = null, t !== null && (i = e.deletions, i === null ? (e.deletions = [t], e.flags |= 16) : i.push(t)), e.child = a, e.memoizedState = null, a);
  }
  function kd(t, e) {
    return e = is(
      { mode: "visible", children: e },
      t.mode
    ), e.return = t, t.child = e;
  }
  function is(t, e) {
    return t = ze(22, t, null, e), t.lanes = 0, t;
  }
  function Qo(t, e, a) {
    return zn(e, t.child, null, a), t = kd(
      e,
      e.pendingProps.children
    ), t.flags |= 2, e.memoizedState = null, t;
  }
  function vN(t, e, a, l, n, u, i, o) {
    if (a)
      return e.flags & 256 ? (Hl(e), e.flags &= -257, Qo(
        t,
        e,
        o
      )) : e.memoizedState !== null ? (xl(), e.child = t.child, e.flags |= 128, null) : (xl(), u = n.fallback, i = e.mode, n = is(
        { mode: "visible", children: n.children },
        i
      ), u = gn(
        u,
        i,
        o,
        null
      ), u.flags |= 2, n.return = e, u.return = e, n.sibling = u, e.child = n, zn(e, t.child, null, o), n = e.child, n.memoizedState = vr(o), n.childLanes = gr(
        t,
        l,
        o
      ), e.memoizedState = pr, Oi(null, n));
    if (Hl(e), jd(u)) {
      if (l = u.nextSibling && u.nextSibling.dataset, l) var c = l.dgst;
      return l = c, l !== "" && (n = Error(N(419)), n.stack = "", n.digest = l, Hi({ value: n, source: null, stack: null })), Qo(
        t,
        e,
        o
      );
    }
    if (Lt || wn(t, e, o, !1), l = (o & t.childLanes) !== 0, Lt || l) {
      if (Xl.current !== null)
        return Qo(
          t,
          e,
          o
        );
      if (l = pt, l !== null && (n = Bv(
        l,
        o
      ), n !== 0 && n !== i.retryLane))
        throw i.retryLane = n, Mn(t, n), Oe(l, t, n), Od;
      return Gr(u) || Gc(), Qo(
        t,
        e,
        o
      );
    }
    return Gr(u) ? (e.flags |= 192, e.child = t.child, null) : (t = i.treeContext, wt = ta(u.nextSibling), Jt = e, K = !0, Bl = null, Pe = !1, t !== null && fg(e, t), e = kd(
      e,
      n.children
    ), e.flags |= 134221824, e);
  }
  function Dp(t, e, a) {
    t.lanes |= e;
    var l = t.alternate;
    l !== null && (l.lanes |= e), nc(t.return, e, a);
  }
  function Mp(t) {
    for (var e = null; t !== null; ) {
      var a = t.alternate;
      a !== null && Ac(a) === null && (e = t), t = t.sibling;
    }
    return e;
  }
  function Xo(t, e, a, l, n, u) {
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
  function Tf(t) {
    var e = t.child;
    for (t.child = null; e !== null; ) {
      var a = e.sibling;
      e.sibling = t.child, t.child = e, e = a;
    }
  }
  function yr(t, e, a) {
    var l = e.pendingProps, n = l.revealOrder, u = l.tail;
    l = l.children;
    var i = te.current;
    if (e.flags & 128)
      return qi(e, i), null;
    var o = (i & 2) !== 0;
    if (o ? (i = i & 1 | 2, e.flags |= 128) : i &= 1, qi(e, i), n === "backwards" && t !== null ? (Tf(t), Yt(t, e, l, a), Tf(t)) : Yt(t, e, l, a), l = K ? Ui : 0, !o && t !== null && (t.flags & 128) !== 0)
      t: for (t = e.child; t !== null; ) {
        if (t.tag === 13)
          t.memoizedState !== null && Dp(t, a, e);
        else if (t.tag === 19)
          Dp(t, a, e);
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
        a = Mp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null, Tf(e)), Xo(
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
          if (t = n.alternate, t !== null && Ac(t) === null) {
            e.child = n;
            break;
          }
          t = n.sibling, n.sibling = a, a = n, n = t;
        }
        Xo(
          e,
          !0,
          a,
          null,
          u,
          l
        );
        break;
      case "together":
        Xo(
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
        a = Mp(e.child), a === null ? (n = e.child, e.child = null) : (n = a.sibling, a.sibling = null), Xo(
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
  function Bp(t, e, a) {
    var l = e.pendingProps;
    return Cl(e, e.type, l.value), Yt(t, e, l.children, a), e.child;
  }
  function el(t, e, a) {
    if (t !== null && (e.dependencies = t.dependencies), Zl |= e.lanes, (a & e.childLanes) === 0)
      if (t !== null) {
        if (wn(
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
      for (t = e.child, a = Ja(t, t.pendingProps), e.child = a, a.return = e; t.sibling !== null; )
        t = t.sibling, a = a.sibling = Ja(t, t.pendingProps), a.return = e;
      a.sibling = null;
    }
    return e.child;
  }
  function Cd(t, e) {
    return (t.lanes & e) !== 0 ? !0 : (t = t.dependencies, !!(t !== null && kc(t)));
  }
  function gN(t, e, a) {
    switch (e.tag) {
      case 3:
        bc(e, e.stateNode.containerInfo), Cl(e, qt, t.memoizedState.cache), Nn();
        break;
      case 27:
      case 5:
        Vf(e);
        break;
      case 4:
        bc(e, e.stateNode.containerInfo);
        break;
      case 10:
        Cl(
          e,
          e.type,
          e.memoizedProps.value
        );
        break;
      case 31:
        if (e.memoizedState !== null)
          return e.flags |= 128, cr(e), null;
        break;
      case 13:
        var l = e.memoizedState;
        if (l !== null) {
          if (l.dehydrated !== null)
            return Hl(e), e.flags |= 128, null;
          l = wn(
            t,
            e,
            a,
            !1
          );
          var n = e.child.childLanes;
          return l || (a & n) !== 0 ? ny(t, e, a) : (Hl(e), t = el(
            t,
            e,
            a
          ), t !== null ? t.sibling : null);
        }
        Hl(e);
        break;
      case 19:
        if (e.flags & 128)
          return yr(
            t,
            e,
            a
          );
        if (n = (t.flags & 128) !== 0, l = (a & e.childLanes) !== 0, l || (wn(
          t,
          e,
          a,
          !1
        ), l = (a & e.childLanes) !== 0), n) {
          if (l)
            return yr(
              t,
              e,
              a
            );
          e.flags |= 128;
        }
        if (n = e.memoizedState, n !== null && (n.rendering = null, n.tail = null, n.lastEffect = null), qi(e, te.current), l) break;
        return null;
      case 22:
        return e.lanes = 0, ly(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        Cl(e, qt, t.memoizedState.cache);
    }
    return el(t, e, a);
  }
  function uy(t, e, a) {
    if (t !== null)
      if (t.memoizedProps !== e.pendingProps)
        Lt = !0;
      else {
        if (!Cd(t, a) && (e.flags & 128) === 0)
          return Lt = !1, gN(
            t,
            e,
            a
          );
        Lt = (t.flags & 131072) !== 0;
      }
    else
      Lt = !1, K && (e.flags & 1048576) !== 0 && sg(e, Ui, e.index);
    switch (e.lanes = 0, e.tag) {
      case 16:
        t: {
          var l = e.pendingProps;
          if (t = dn(e.elementType), e.type = t, typeof t == "function")
            id(t) ? (l = kn(t, l), e.tag = 1, e = _p(
              null,
              e,
              t,
              l,
              a
            )) : (e.tag = 0, e = hr(
              null,
              e,
              t,
              l,
              a
            ));
          else {
            if (t != null) {
              var n = t.$$typeof;
              if (n === $r) {
                e.tag = 11, e = Ep(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === Kr) {
                e.tag = 14, e = zp(
                  null,
                  e,
                  t,
                  l,
                  a
                );
                break t;
              } else if (n === Oa) {
                e.tag = 10, e.type = t, e = Bp(
                  null,
                  e,
                  a
                );
                break t;
              }
            }
            throw e = Qf(t) || t, Error(N(306, e, ""));
          }
        }
        return e;
      case 0:
        return hr(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 1:
        return l = e.type, n = kn(
          l,
          e.pendingProps
        ), _p(
          t,
          e,
          l,
          n,
          a
        );
      case 3:
        t: {
          if (bc(
            e,
            e.stateNode.containerInfo
          ), t === null) throw Error(N(387));
          l = e.pendingProps;
          var u = e.memoizedState;
          n = u.element, ur(t, e), Ei(e, l, null, a);
          var i = e.memoizedState;
          if (l = i.cache, Cl(e, qt, l), l !== u.cache && lr(
            e,
            [qt],
            a,
            !0
          ), Ti(), l = i.element, u.isDehydrated)
            if (u = {
              element: l,
              isDehydrated: !1,
              cache: i.cache
            }, e.updateQueue.baseState = u, e.memoizedState = u, e.flags & 256) {
              e = Ap(
                t,
                e,
                l,
                a
              );
              break t;
            } else if (l !== n) {
              n = Ie(
                Error(N(424)),
                e
              ), Hi(n), e = Ap(
                t,
                e,
                l,
                a
              );
              break t;
            } else
              for (t = e.stateNode.containerInfo, t.nodeType === 9 ? t = t.body : t = t.nodeName === "HTML" ? t.ownerDocument.body : t, wt = ta(t.firstChild), Jt = e, K = !0, Bl = null, Pe = !0, a = pg(
                e,
                null,
                l,
                a
              ), e.child = a; a; )
                a.flags = a.flags & -3 | 134221824, a = a.sibling;
          else {
            if (Nn(), l === n) {
              e = el(
                t,
                e,
                a
              );
              break t;
            }
            Yt(t, e, l, a);
          }
          e = e.child;
        }
        return e;
      case 26:
        return Wn(t, e), t === null ? (a = iv(
          e.type,
          null,
          e.pendingProps,
          null
        )) ? e.memoizedState = a : K || (e.stateNode = Ky(
          e.type,
          e.pendingProps,
          Ml.current,
          e
        )) : e.memoizedState = iv(
          e.type,
          t.memoizedProps,
          e.pendingProps,
          t.memoizedState
        ), null;
      case 27:
        return Vf(e), t === null && K && (l = e.stateNode = n0(
          e.type,
          e.pendingProps,
          Ml.current
        ), Jt = e, Pe = !0, n = wt, Kl(e.type) ? (Qr = n, wt = ta(l.firstChild)) : wt = n), Yt(
          t,
          e,
          e.pendingProps.children,
          a
        ), Wn(t, e), t === null && (e.flags |= 4194304), e.child;
      case 5:
        return t === null && K && ((n = l = wt) && (l = sw(
          l,
          e.type,
          e.pendingProps,
          Pe
        ), l !== null ? (e.stateNode = l, Jt = e, wt = ta(l.firstChild), Pe = !1, n = !0) : n = !1), n || Ql(e)), Vf(e), n = e.type, u = e.pendingProps, i = t !== null ? t.memoizedProps : null, l = u.children, Lr(n, u) ? l = null : i !== null && Lr(n, i) && (e.flags |= 32), e.memoizedState !== null && (n = pd(
          t,
          e,
          iN,
          null,
          null,
          a
        ), Du._currentValue = n), Wn(t, e), Yt(t, e, l, a), e.child;
      case 6:
        return t === null && K && ((t = a = wt) && (a = fw(
          a,
          e.pendingProps,
          Pe
        ), a !== null ? (e.stateNode = a, Jt = e, wt = null, t = !0) : t = !1), t || Ql(e)), null;
      case 13:
        return ny(t, e, a);
      case 4:
        return bc(
          e,
          e.stateNode.containerInfo
        ), l = e.pendingProps, t === null ? e.child = zn(
          e,
          null,
          l,
          a
        ) : Yt(t, e, l, a), e.child;
      case 11:
        return Ep(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 7:
        return l = e.pendingProps, Wn(t, e), Yt(t, e, l, a), e.child;
      case 8:
        return Yt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 12:
        return Yt(
          t,
          e,
          e.pendingProps.children,
          a
        ), e.child;
      case 10:
        return Bp(t, e, a);
      case 9:
        return n = e.type._context, l = e.pendingProps.children, Tn(e), n = It(n), l = l(n), e.flags |= 1, Yt(t, e, l, a), e.child;
      case 14:
        return zp(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 15:
        return ay(
          t,
          e,
          e.type,
          e.pendingProps,
          a
        );
      case 19:
        return yr(t, e, a);
      case 31:
        return pN(t, e, a);
      case 22:
        return ly(
          t,
          e,
          a,
          e.pendingProps
        );
      case 24:
        return Tn(e), l = It(qt), t === null ? (n = sd(), n === null && (n = pt, u = cd(), n.pooledCache = u, u.refCount++, u !== null && (n.pooledCacheLanes |= a), n = u), e.memoizedState = { parent: l, cache: n }, rd(e), Cl(e, qt, n)) : ((t.lanes & a) !== 0 && (ur(t, e), Ei(e, null, null, a), Ti()), n = t.memoizedState, u = e.memoizedState, n.parent !== l ? (n = { parent: l, cache: l }, e.memoizedState = n, e.lanes === 0 && (e.memoizedState = e.updateQueue.baseState = n), Cl(e, qt, l)) : (l = u.cache, Cl(e, qt, l), l !== n.cache && lr(
          e,
          [qt],
          a,
          !0
        ))), Yt(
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
        }), l = e.pendingProps, l.name != null && l.name !== "auto" ? e.flags |= t === null ? 18882560 : 18874368 : K && ts(e), t !== null && t.memoizedProps.name !== l.name ? e.flags |= 4194816 : Wn(t, e), Yt(t, e, l.children, a), e.child;
      case 29:
        throw e.pendingProps;
    }
    throw Error(N(156, e.tag));
  }
  function Za(t) {
    t.flags |= 4;
  }
  function Ef(t, e, a, l, n) {
    var u;
    if ((u = (t.mode & 32) !== 0) && (u = a === null ? sv(e, l) : sv(e, l) && (l.src !== a.src || l.srcSet !== a.srcSet)), u) {
      if (t.flags |= 16777216, (n & 335544128) === n)
        if (t.stateNode.complete) t.flags |= 8192;
        else if (Ry()) t.flags |= 8192;
        else
          throw bn = Cc, fd;
    } else t.flags &= -16777217;
  }
  function Rp(t, e) {
    if (e.type !== "stylesheet" || (e.state.loading & 4) !== 0)
      t.flags &= -16777217;
    else if (t.flags |= 16777216, !c0(e))
      if (Ry()) t.flags |= 8192;
      else
        throw bn = Cc, fd;
  }
  function Vo(t, e) {
    e !== null && (t.flags |= 4), t.flags & 16384 && (e = t.tag !== 22 ? Av() : 536870912, t.lanes |= e, zu |= e);
  }
  function si(t, e) {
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
  function yN(t, e, a) {
    var l = e.pendingProps;
    switch (od(e), e.tag) {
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
        return a = e.stateNode, l = null, t !== null && (l = t.memoizedState.cache), e.memoizedState.cache !== l && (e.flags |= 2048), Wa(qt), Nu(), a.pendingContext && (a.context = a.pendingContext, a.pendingContext = null), (t === null || t.child === null) && (Kn(e) ? Za(e) : t === null || t.memoizedState.isDehydrated && (e.flags & 256) === 0 || (e.flags |= 1024, bf())), Nt(e), null;
      case 26:
        var n = e.type, u = e.memoizedState;
        return t === null ? (Za(e), u !== null ? (Nt(e), Rp(e, u)) : (Nt(e), Ef(
          e,
          n,
          null,
          l,
          a
        ))) : u ? u !== t.memoizedState ? (Za(e), Nt(e), Rp(e, u)) : (Nt(e), e.flags &= -16777217) : (t = t.memoizedProps, t !== l && Za(e), Nt(e), Ef(
          e,
          n,
          t,
          l,
          a
        )), null;
      case 27:
        if (Sc(e), a = Ml.current, n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && Za(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(N(166));
            return Nt(e), e.subtreeFlags &= -33554433, null;
          }
          t = Aa.current, Kn(e) ? op(e, t) : (t = n0(n, l, a), e.stateNode = t, Za(e));
        }
        return Nt(e), e.subtreeFlags &= -33554433, null;
      case 5:
        if (Sc(e), n = e.type, t !== null && e.stateNode != null)
          t.memoizedProps !== l && Za(e);
        else {
          if (!l) {
            if (e.stateNode === null)
              throw Error(N(166));
            return Nt(e), e.subtreeFlags &= -33554433, null;
          }
          if (u = Aa.current, Kn(e))
            op(e, u);
          else {
            var i = Gi(
              Ml.current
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
            u[Ft] = e, u[Ce] = l;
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
            t: switch (ee(u, n, l), n) {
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
            l && Za(e);
          }
        }
        return Nt(e), e.subtreeFlags &= -33554433, Ef(
          e,
          e.type,
          t === null ? null : t.memoizedProps,
          e.pendingProps,
          a
        ), null;
      case 6:
        if (t && e.stateNode != null)
          t.memoizedProps !== l && Za(e);
        else {
          if (typeof l != "string" && e.stateNode === null)
            throw Error(N(166));
          if (t = Ml.current, Kn(e)) {
            if (t = e.stateNode, a = e.memoizedProps, l = null, n = Jt, n !== null)
              switch (n.tag) {
                case 27:
                case 5:
                  l = n.memoizedProps;
              }
            t[Ft] = e, t = !!(t.nodeValue === a || l !== null && l.suppressHydrationWarning === !0 || Zy(t.nodeValue, a)), t || Ql(e, !0);
          } else
            t = Gi(t).createTextNode(
              l
            ), t[Ft] = e, e.stateNode = t;
        }
        return Nt(e), null;
      case 31:
        if (a = e.memoizedState, t === null || t.memoizedState !== null) {
          if (l = Kn(e), a !== null) {
            if (t === null) {
              if (!l) throw Error(N(318));
              if (t = e.memoizedState, t = t !== null ? t.dehydrated : null, !t) throw Error(N(557));
              t[Ft] = e;
            } else
              Nn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            Nt(e), t = !1;
          } else
            a = bf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = a), t = !0;
          if (!t)
            return e.flags & 256 ? (Re(e), e) : (Re(e), null);
          if ((e.flags & 128) !== 0)
            throw Error(N(558));
        }
        return Nt(e), null;
      case 13:
        if (l = e.memoizedState, t === null || t.memoizedState !== null && t.memoizedState.dehydrated !== null) {
          if (n = Kn(e), l !== null && l.dehydrated !== null) {
            if (t === null) {
              if (!n) throw Error(N(318));
              if (n = e.memoizedState, n = n !== null ? n.dehydrated : null, !n) throw Error(N(317));
              n[Ft] = e;
            } else
              Nn(), (e.flags & 128) === 0 && (e.memoizedState = null), e.flags |= 4;
            Nt(e), n = !1;
          } else
            n = bf(), t !== null && t.memoizedState !== null && (t.memoizedState.hydrationErrors = n), n = !0;
          if (!n)
            return e.flags & 256 ? (Re(e), e) : (Re(e), null);
        }
        return Re(e), (e.flags & 128) !== 0 ? (e.lanes = a, e) : (a = l !== null, t = t !== null && t.memoizedState !== null, a && (l = e.child, n = null, l.alternate !== null && l.alternate.memoizedState !== null && l.alternate.memoizedState.cachePool !== null && (n = l.alternate.memoizedState.cachePool.pool), u = null, l.memoizedState !== null && l.memoizedState.cachePool !== null && (u = l.memoizedState.cachePool.pool), u !== n && (l.flags |= 2048)), a !== t && a && (e.child.flags |= 8192), Vo(e, e.updateQueue), Nt(e), null);
      case 4:
        return Nu(), t === null && xd(e.stateNode.containerInfo), e.flags |= 67108864, Nt(e), null;
      case 10:
        return Wa(e.type), Nt(e), null;
      case 19:
        if (md(e), l = e.memoizedState, l === null) return Nt(e), null;
        if (n = (e.flags & 128) !== 0, u = l.rendering, u === null)
          if (n) si(l, !1);
          else {
            if (Rt !== 0 || t !== null && (t.flags & 128) !== 0)
              for (t = e.child; t !== null; ) {
                if (u = Ac(t), u !== null) {
                  for (e.flags |= 128, si(l, !1), t = u.updateQueue, e.updateQueue = t, Vo(e, t), e.subtreeFlags = 0, t = a, a = e.child; a !== null; )
                    og(a, t), a = a.sibling;
                  return qi(
                    e,
                    te.current & 1 | 2
                  ), K && $a(e, l.treeForkCount), e.child;
                }
                t = t.sibling;
              }
            l.tail !== null && xe() > jc && (e.flags |= 128, n = !0, si(l, !1), e.lanes = 4194304);
          }
        else {
          if (!n)
            if (t = Ac(u), t !== null) {
              if (e.flags |= 128, n = !0, t = t.updateQueue, e.updateQueue = t, Vo(e, t), si(l, !0), l.tail === null && l.tailMode !== "collapsed" && l.tailMode !== "visible" && !u.alternate && !K)
                return Nt(e), null;
            } else
              2 * xe() - l.renderingStartTime > jc && a !== 536870912 && (e.flags |= 128, n = !0, si(l, !1), e.lanes = 4194304);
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
          return l.rendering = t, l.tail = t.sibling, l.renderingStartTime = xe(), t.sibling = null, u = te.current, u = n ? u & 1 | 2 : u & 1, l.tailMode === "visible" || l.tailMode === "collapsed" || !a || K ? qi(e, u) : (a = u, Tt(ae, e), Tt(te, a), ie === null && (ie = e)), K && $a(e, l.treeForkCount), t;
        }
        return Nt(e), null;
      case 22:
      case 23:
        return Re(e), dd(), l = e.memoizedState !== null, t !== null ? t.memoizedState !== null !== l && (e.flags |= 8192) : l && (e.flags |= 8192), l ? (a & 536870912) !== 0 && (e.flags & 128) === 0 && (Nt(e), e.subtreeFlags & 6 && (e.flags |= 8192)) : Nt(e), a = e.updateQueue, a !== null && Vo(e, a.retryQueue), a = null, t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), l = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (l = e.memoizedState.cachePool.pool), l !== a && (e.flags |= 2048), t !== null && Pt(yn), null;
      case 24:
        return a = null, t !== null && (a = t.memoizedState.cache), e.memoizedState.cache !== a && (e.flags |= 2048), Wa(qt), Nt(e), null;
      case 25:
        return null;
      case 30:
        return e.flags |= 33554432, Nt(e), null;
    }
    throw Error(N(156, e.tag));
  }
  function bN(t, e) {
    switch (od(e), e.tag) {
      case 1:
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 3:
        return Wa(qt), Nu(), t = e.flags, (t & 65536) !== 0 && (t & 128) === 0 ? (e.flags = t & -65537 | 128, e) : null;
      case 26:
      case 27:
      case 5:
        return Sc(e), null;
      case 31:
        if (e.memoizedState !== null) {
          if (Re(e), e.alternate === null)
            throw Error(N(340));
          Nn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 13:
        if (Re(e), t = e.memoizedState, t !== null && t.dehydrated !== null) {
          if (e.alternate === null)
            throw Error(N(340));
          Nn();
        }
        return t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 19:
        return md(e), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, t = e.memoizedState, t !== null && (t.rendering = null, t.tail = null), e.flags |= 4, e) : null;
      case 4:
        return Nu(), null;
      case 10:
        return Wa(e.type), null;
      case 22:
      case 23:
        return Re(e), dd(), t !== null && Pt(yn), t = e.flags, t & 65536 ? (e.flags = t & -65537 | 128, e) : null;
      case 24:
        return Wa(qt), null;
      case 25:
        return null;
      default:
        return null;
    }
  }
  function iy(t, e) {
    switch (od(e), e.tag) {
      case 3:
        Wa(qt), Nu();
        break;
      case 26:
      case 27:
      case 5:
        Sc(e);
        break;
      case 4:
        Nu();
        break;
      case 31:
        e.memoizedState !== null && Re(e);
        break;
      case 13:
        Re(e);
        break;
      case 19:
        md(e);
        break;
      case 10:
        Wa(e.type);
        break;
      case 22:
      case 23:
        Re(e), dd(), t !== null && Pt(yn);
        break;
      case 24:
        Wa(qt);
    }
  }
  function eo(t, e) {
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
  function Vl(t, e, a) {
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
  function oy(t) {
    var e = t.updateQueue;
    if (e !== null) {
      var a = t.stateNode;
      try {
        gg(e, a);
      } catch (l) {
        mt(t, t.return, l);
      }
    }
  }
  function cy(t, e, a) {
    a.props = kn(
      t.type,
      t.memoizedProps
    ), a.state = t.memoizedState;
    try {
      a.componentWillUnmount();
    } catch (l) {
      mt(t, e, l);
    }
  }
  function Ea(t, e) {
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
            var n = t.stateNode, u = Ia(t.memoizedProps, n);
            (n.ref === null || n.ref.name !== u) && (n.ref = Iy(u)), l = n.ref;
            break;
          case 7:
            if (t.stateNode === null) {
              var i = new Ge(t);
              ke(
                t.child,
                !1,
                ow,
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
  function Wt(t, e) {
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
  function Uc(t, e) {
    if ((t.tag === 5 || t.tag === 27 || t.tag === 6) && t.alternate === null && e !== null)
      for (var a = 0; a < e.length; a++)
        a0(
          t.stateNode,
          e[a]
        );
  }
  function Up(t) {
    for (var e = t.return; e !== null && (Ad(e) && a0(t.stateNode, e.stateNode), !_d(e)); )
      e = e.return;
  }
  function ki(t) {
    for (var e = t.return; e !== null && (Ad(e) && cw(t.stateNode, e.stateNode), !_d(e)); )
      e = e.return;
  }
  function _d(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 27;
  }
  function Ad(t) {
    return t && t.tag === 7 && t.stateNode !== null;
  }
  function br(t) {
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
  function zf(t, e, a) {
    try {
      var l = t.stateNode;
      QN(l, t.type, a, e), l[Ce] = e;
    } catch (n) {
      mt(t, t.return, n);
    }
  }
  function sy(t) {
    return t.tag === 5 || t.tag === 3 || t.tag === 26 || t.tag === 27 && Kl(t.type) || t.tag === 4;
  }
  function Of(t) {
    t: for (; ; ) {
      for (; t.sibling === null; ) {
        if (t.return === null || sy(t.return)) return null;
        t = t.return;
      }
      for (t.sibling.return = t.return, t = t.sibling; t.tag !== 5 && t.tag !== 6 && t.tag !== 18; ) {
        if (t.tag === 27 && Kl(t.type) || t.flags & 2 || t.child === null || t.tag === 4) continue t;
        t.child.return = t, t = t.child;
      }
      if (!(t.flags & 2)) return t.stateNode;
    }
  }
  function Sr(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? (a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a).insertBefore(n, e) : (e = a.nodeType === 9 ? a.body : a.nodeName === "HTML" ? a.ownerDocument.body : a, e.appendChild(n), a = a._reactRootContainer, a != null || e.onclick !== null || (e.onclick = ka)), Uc(t, l), nt = !0;
    else if (n !== 4 && (n === 27 && (Uc(t, l), l = null, Kl(t.type) && (a = t.stateNode, e = null)), t = t.child, t !== null))
      for (Sr(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        Sr(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function Hc(t, e, a, l) {
    var n = t.tag;
    if (n === 5 || n === 6)
      n = t.stateNode, e ? a.insertBefore(n, e) : a.appendChild(n), Uc(t, l), nt = !0;
    else if (n !== 4 && (n === 27 && (Uc(t, l), l = null, Kl(t.type) && (a = t.stateNode)), t = t.child, t !== null))
      for (Hc(
        t,
        e,
        a,
        l
      ), t = t.sibling; t !== null; )
        Hc(
          t,
          e,
          a,
          l
        ), t = t.sibling;
  }
  function fy(t) {
    var e = t.stateNode, a = t.memoizedProps;
    try {
      for (var l = t.type, n = e.attributes; n.length; )
        e.removeAttributeNode(n[0]);
      ee(e, l, a), e[Ft] = t, e[Ce] = a;
    } catch (u) {
      mt(t, t.return, u);
    }
  }
  var xc = !1, Ue = null;
  function Hp(t) {
    (t.tag === 30 || (t.subtreeFlags & 33554432) !== 0) && (xc = !0);
  }
  var za = null;
  function xp() {
    var t = za;
    return za = null, t;
  }
  var Ee = 0;
  function xu(t, e, a, l, n) {
    return Ee = 0, ry(
      t.child,
      e,
      a,
      l,
      n
    );
  }
  function ry(t, e, a, l, n) {
    for (var u = !1; t !== null; ) {
      if (t.tag === 5) {
        var i = t.stateNode;
        if (l !== null) {
          var o = jr(i);
          l.push(o), o.view && (u = !0);
        } else
          u || jr(i).view && (u = !0);
        xc = !0, Jy(
          i,
          Ee === 0 ? e : e + "_" + Ee,
          a
        ), Ee++;
      } else (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && n || ry(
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
  function Ma(t, e) {
    for (; t !== null; )
      t.tag === 5 ? Wy(t.stateNode, t.memoizedProps) : (t.tag !== 22 || t.memoizedState === null) && (t.tag === 30 && e || Ma(
        t.child,
        e
      )), t = t.sibling;
  }
  function sc(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if ((t.tag !== 22 || t.memoizedState === null) && (sc(t), t.tag === 30 && (t.flags & 18874368) !== 0 && t.stateNode.paired)) {
          var e = t.memoizedProps;
          if (e.name == null || e.name === "auto")
            throw Error(N(544));
          var a = e.name;
          e = nl(e.default, e.share), e !== "none" && (xu(
            t,
            a,
            e,
            null,
            !1
          ) || Ma(t.child, !1));
        }
        t = t.sibling;
      }
  }
  function Nr(t, e) {
    if (t.tag === 30) {
      var a = t.stateNode, l = t.memoizedProps, n = Ia(l, a), u = nl(
        l.default,
        a.paired ? l.share : l.enter
      );
      u !== "none" ? xu(t, n, u, null, !1) ? (sc(t), a.paired || e || Ou(t, l.onEnter)) : Ma(t.child, !1) : sc(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Nr(t, e), t = t.sibling;
    else sc(t);
  }
  function wr(t) {
    if (Ue !== null && Ue.size !== 0) {
      var e = Ue;
      if ((t.subtreeFlags & 18874368) !== 0)
        for (t = t.child; t !== null; ) {
          if (t.tag !== 22 || t.memoizedState === null) {
            if (t.tag === 30 && (t.flags & 18874368) !== 0) {
              var a = t.memoizedProps, l = a.name;
              if (l != null && l !== "auto") {
                var n = e.get(l);
                if (n !== void 0) {
                  var u = nl(
                    a.default,
                    a.share
                  );
                  if (u !== "none" && (xu(
                    t,
                    l,
                    u,
                    null,
                    !1
                  ) ? (u = t.stateNode, n.paired = u, u.paired = n, Ou(t, a.onShare)) : Ma(t.child, !1)), e.delete(l), e.size === 0) break;
                }
              }
            }
            wr(t);
          }
          t = t.sibling;
        }
    }
  }
  function Tr(t) {
    if (t.tag === 30) {
      var e = t.memoizedProps, a = Ia(e, t.stateNode), l = Ue !== null ? Ue.get(a) : void 0, n = nl(
        e.default,
        l !== void 0 ? e.share : e.exit
      );
      n !== "none" && (xu(t, a, n, null, !1) ? l !== void 0 ? (n = t.stateNode, l.paired = n, n.paired = l, Ue.delete(a), Ou(t, e.onShare)) : Ou(t, e.onExit) : Ma(t.child, !1)), Ue !== null && wr(t);
    } else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        Tr(t), t = t.sibling;
    else
      Ue !== null && wr(t);
  }
  function dy(t) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var e = t.memoizedProps, a = Ia(e, t.stateNode);
        e = nl(e.default, e.update), t.flags &= -5, e !== "none" && xu(
          t,
          a,
          e,
          t.memoizedState = [],
          !1
        );
      } else
        (t.subtreeFlags & 33554432) !== 0 && dy(t);
      t = t.sibling;
    }
  }
  function Er(t) {
    if ((t.subtreeFlags & 18874368) !== 0)
      for (t = t.child; t !== null; ) {
        if (t.tag !== 22 || t.memoizedState === null) {
          if (t.tag === 30 && (t.flags & 18874368) !== 0) {
            var e = t.stateNode;
            e.paired !== null && (e.paired = null, Ma(t.child, !1));
          }
          Er(t);
        }
        t = t.sibling;
      }
  }
  function fc(t) {
    if (t.tag === 30)
      t.stateNode.paired = null, Ma(t.child, !1), Er(t);
    else if ((t.subtreeFlags & 33554432) !== 0)
      for (t = t.child; t !== null; )
        fc(t), t = t.sibling;
    else Er(t);
  }
  function my(t) {
    for (t = t.child; t !== null; )
      t.tag === 30 ? Ma(t.child, !1) : (t.subtreeFlags & 33554432) !== 0 && my(t), t = t.sibling;
  }
  function Dd(t, e, a, l, n, u, i) {
    for (var o = !1; e !== null; ) {
      if (e.tag === 5) {
        var c = e.stateNode;
        if (u !== null && Ee < u.length) {
          var s = u[Ee], f = jr(c);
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
        (t.flags & 4) !== 0 && Jy(
          c,
          Ee === 0 ? a : a + "_" + Ee,
          n
        ), o && (t.flags & 4) !== 0 || (za === null && (za = []), za.push(
          c,
          Ee === 0 ? l : l + "_" + Ee,
          e.memoizedProps
        )), Ee++;
      } else (e.tag !== 22 || e.memoizedState === null) && (e.tag === 30 && i ? t.flags |= e.flags & 32 : Dd(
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
  function hy(t, e) {
    for (t = t.child; t !== null; ) {
      if (t.tag === 30) {
        var a = t.memoizedProps, l = t.stateNode, n = Ia(a, l), u = nl(a.default, a.update);
        if (e) {
          l = l.clones;
          var i = l === null ? null : l.map(JN);
        } else
          i = t.memoizedState, t.memoizedState = null;
        l = t;
        var o = t.child;
        Ee = 0, n = Dd(
          l,
          o,
          n,
          n,
          u,
          i,
          !1
        ), (t.flags & 4) !== 0 && n && (e || Ou(t, a.onUpdate));
      } else
        (t.subtreeFlags & 33554432) !== 0 && hy(t, e);
      t = t.sibling;
    }
  }
  var Zt = !1, ct = !1, Na = !1, kf = !1, qp = typeof WeakSet == "function" ? WeakSet : Set, $t = null, wa = !1, gi = !1, qc = !1, zr = !1;
  function SN(t, e, a) {
    if (t = t.containerInfo, xr = Mu, t = Pv(t), ld(t)) {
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
    for (qr = { focusedElem: t, selectionRange: l }, Mu = !1, a = (a & 335544064) === a, $t = e, e = a ? 9270 : 1024; $t !== null; ) {
      if (t = $t, a && (l = t.deletions, l !== null))
        for (u = 0; u < l.length; u++)
          a && Tr(l[u]);
      if (t.alternate === null && (t.flags & 2) !== 0)
        a && Hp(t), Zo(a);
      else {
        if (t.tag === 22) {
          if (l = t.alternate, t.memoizedState !== null) {
            l !== null && l.memoizedState === null && a && Tr(l), Zo(a);
            continue;
          } else if (l !== null && l.memoizedState !== null) {
            a && Hp(t), Zo(a);
            continue;
          }
        }
        l = t.child, (t.subtreeFlags & e) !== 0 && l !== null ? (l.return = t, $t = l) : (a && dy(t), Zo(a));
      }
    }
    Ue = null;
  }
  function Zo(t) {
    for (; $t !== null; ) {
      var e = $t, a = t, l = e.alternate, n = e.flags;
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
              var i = kn(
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
              Yr(l);
            else if (a === 1)
              switch (l.nodeName) {
                case "HEAD":
                case "HTML":
                case "BODY":
                  Yr(l);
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
          a && l !== null && (a = Ia(
            l.memoizedProps,
            l.stateNode
          ), n = e.memoizedProps, n = nl(n.default, n.update), n !== "none" && xu(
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
        l.return = e.return, $t = l;
        break;
      }
      $t = e.return;
    }
  }
  function py(t, e, a) {
    var l = a.flags;
    switch (a.tag) {
      case 0:
      case 11:
      case 15:
        Ta(t, a), l & 4 && eo(5, a);
        break;
      case 1:
        if (Ta(t, a), l & 4)
          if (t = a.stateNode, e === null)
            try {
              t.componentDidMount();
            } catch (i) {
              mt(a, a.return, i);
            }
          else {
            var n = kn(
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
        l & 64 && oy(a), l & 512 && Ea(a, a.return);
        break;
      case 3:
        if (Ta(t, a), l & 64 && (t = a.updateQueue, t !== null)) {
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
            gg(t, e);
          } catch (i) {
            mt(a, a.return, i);
          }
        }
        break;
      case 27:
        e === null && l & 4 && fy(a);
      case 26:
      case 5:
        Ta(t, a), e === null && l & 4 && br(a), l & 512 && Ea(a, a.return);
        break;
      case 12:
        Ta(t, a);
        break;
      case 31:
        Ta(t, a), l & 4 && by(t, a);
        break;
      case 13:
        Ta(t, a), l & 4 && Sy(t, a), l & 64 && (t = a.memoizedState, t !== null && (t = t.dehydrated, t !== null && (a = MN.bind(
          null,
          a
        ), rw(t, a))));
        break;
      case 22:
        if (l = a.memoizedState !== null || Zt, !l) {
          var u = e !== null && e.memoizedState !== null || ct;
          e = Zt, n = ct, Zt = l, (ct = u) && !n ? (l = 2, (a.subtreeFlags & 8772) !== 0 && (l |= 1), ca(
            t,
            a,
            l
          )) : Ta(t, a), Zt = e, ct = n;
        }
        break;
      case 30:
        Ta(t, a), l & 512 && Ea(a, a.return);
        break;
      case 7:
        l & 512 && Ea(a, a.return);
      default:
        Ta(t, a);
    }
  }
  function Or(t, e) {
    for (t = t.child; t !== null; )
      vy(t, e), t = t.sibling;
  }
  function vy(t, e) {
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
        kr(t, e);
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
          e ? tv(o, !0) : tv(t.stateNode, !1);
        } catch (c) {
          mt(t, t.return, c);
        }
        break;
      case 22:
      case 23:
        t.memoizedState === null && Or(t, e);
        break;
      default:
        Or(t, e);
    }
  }
  function kr(t, e) {
    if (t.subtreeFlags & 67108864)
      for (t = t.child; t !== null; ) {
        t: {
          var a = t, l = e;
          switch (a.tag) {
            case 4:
              vy(a, l);
              break t;
            case 22:
              a.memoizedState === null && kr(a, l);
              break t;
            default:
              kr(a, l);
          }
        }
        t = t.sibling;
      }
  }
  function gy(t) {
    var e = t.alternate;
    e !== null && (t.alternate = null, gy(e)), t.child = null, t.deletions = null, t.sibling = null, t.tag === 5 && (e = t.stateNode, e !== null && Kc(e)), t.stateNode = null, t.return = null, t.dependencies = null, t.memoizedProps = null, t.memoizedState = null, t.pendingProps = null, t.stateNode = null, t.updateQueue = null;
  }
  var _t = null, we = !1;
  function oa(t, e, a) {
    for (a = a.child; a !== null; )
      yy(t, e, a), a = a.sibling;
  }
  function yy(t, e, a) {
    if (qe && typeof qe.onCommitFiberUnmount == "function")
      try {
        qe.onCommitFiberUnmount(Ki, a);
      } catch {
      }
    switch (a.tag) {
      case 26:
        ct || Wt(a, e), oa(
          t,
          e,
          a
        ), a.memoizedState ? a.memoizedState.count-- : a.stateNode && !ct && (a = a.stateNode, a.parentNode.removeChild(a));
        break;
      case 27:
        ct || Wt(a, e), ki(a);
        var l = _t, n = we;
        Kl(a.type) && (_t = a.stateNode, we = !1), oa(
          t,
          e,
          a
        ), u0(
          a.stateNode,
          a.type,
          a.memoizedProps
        ), _t = l, we = n;
        break;
      case 5:
        ct || Wt(a, e), ki(a);
      case 6:
        if (a.tag === 6 && ki(a), l = _t, n = we, _t = null, oa(
          t,
          e,
          a
        ), _t = l, we = n, _t !== null)
          if (we)
            try {
              (_t.nodeType === 9 ? _t.body : _t.nodeName === "HTML" ? _t.ownerDocument.body : _t).removeChild(a.stateNode), nt = !0;
            } catch (u) {
              mt(
                a,
                e,
                u
              );
            }
          else
            try {
              _t.removeChild(a.stateNode), nt = !0;
            } catch (u) {
              mt(
                a,
                e,
                u
              );
            }
        break;
      case 18:
        _t !== null && (we ? (t = _t, Pp(
          t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t,
          a.stateNode
        ), Bu(t)) : Pp(_t, a.stateNode));
        break;
      case 4:
        l = _t, n = we, _t = a.stateNode.containerInfo, we = !0, oa(
          t,
          e,
          a
        ), _t = l, we = n;
        break;
      case 0:
      case 11:
      case 14:
      case 15:
        Vl(2, a, e), ct || Vl(4, a, e), oa(
          t,
          e,
          a
        );
        break;
      case 1:
        ct || (Wt(a, e), l = a.stateNode, typeof l.componentWillUnmount == "function" && cy(
          a,
          e,
          l
        )), oa(
          t,
          e,
          a
        );
        break;
      case 21:
        oa(
          t,
          e,
          a
        );
        break;
      case 22:
        ct = (l = ct) || a.memoizedState !== null, oa(
          t,
          e,
          a
        ), ct = l;
        break;
      case 30:
        Wt(a, e), oa(
          t,
          e,
          a
        );
        break;
      case 7:
        ct || Wt(a, e), oa(
          t,
          e,
          a
        );
        break;
      default:
        oa(
          t,
          e,
          a
        );
    }
  }
  function by(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null))) {
      t = t.dehydrated;
      try {
        Bu(t);
      } catch (a) {
        mt(e, e.return, a);
      }
    }
  }
  function Sy(t, e) {
    if (e.memoizedState === null && (t = e.alternate, t !== null && (t = t.memoizedState, t !== null && (t = t.dehydrated, t !== null))))
      try {
        Bu(t);
      } catch (a) {
        mt(e, e.return, a);
      }
  }
  function NN(t) {
    switch (t.tag) {
      case 31:
      case 13:
      case 19:
        var e = t.stateNode;
        return e === null && (e = t.stateNode = new qp()), e;
      case 22:
        return t = t.stateNode, e = t._retryCache, e === null && (e = t._retryCache = new qp()), e;
      default:
        throw Error(N(435, t.tag));
    }
  }
  function $o(t, e) {
    var a = NN(t);
    e.forEach(function(l) {
      if (!a.has(l)) {
        a.add(l);
        var n = BN.bind(null, t, l);
        l.then(n, n);
      }
    });
  }
  function he(t, e, a) {
    var l = e.deletions;
    if (l !== null)
      for (var n = 0; n < l.length; n++) {
        var u = l[n], i = t, o = e, c = o;
        t: for (; c !== null; ) {
          switch (c.tag) {
            case 27:
              if (Kl(c.type)) {
                _t = c.stateNode, we = !1;
                break t;
              }
              break;
            case 5:
              _t = c.stateNode, we = !1;
              break t;
            case 3:
            case 4:
              _t = c.stateNode.containerInfo, we = !0;
              break t;
          }
          c = c.return;
        }
        if (_t === null) throw Error(N(160));
        yy(i, o, u), _t = null, we = !1, i = u.alternate, i !== null && (i.return = null), u.return = null;
      }
    if (e.subtreeFlags & 13886)
      for (e = e.child; e !== null; )
        Ny(e, t, a), e = e.sibling;
  }
  var sa = null;
  function Ny(t, e, a) {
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
        he(e, t, a), pe(t), n & 4 && (Vl(3, t, t.return), eo(3, t), Vl(5, t, t.return));
        break;
      case 1:
        he(e, t, a), pe(t), n & 512 && (ct || l === null || Wt(l, l.return)), n & 64 && Zt && (t = t.updateQueue, t !== null && (e = t.callbacks, e !== null && (a = t.shared.hiddenCallbacks, t.shared.hiddenCallbacks = a === null ? e : a.concat(e))));
        break;
      case 26:
        if (u = sa, he(e, t, a), pe(t), n & 512 && (ct || l === null || Wt(l, l.return)), n & 4)
          if (n = l !== null ? l.memoizedState : null, a = t.memoizedState, l === null)
            if (a === null)
              if (t.stateNode === null)
                if (Zt)
                  t.stateNode = Ky(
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
                        l = n.getElementsByTagName("title")[0], (!l || l[Fi] || l[Ft] || l.namespaceURI === "http://www.w3.org/2000/svg" || l.hasAttribute("itemprop")) && (l = n.createElement(e), n.head.insertBefore(
                          l,
                          n.querySelector("head > title")
                        )), ee(l, e, a), l[Ft] = t, Kt(l), e = l;
                        break t;
                      case "link":
                        if (u = cv(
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
                        l = n.createElement(e), ee(l, e, a), n.head.appendChild(l);
                        break;
                      case "meta":
                        if (u = cv(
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
                        l = n.createElement(e), ee(l, e, a), n.head.appendChild(l);
                        break;
                      default:
                        throw Error(N(468, e));
                    }
                    l[Ft] = t, Kt(l), e = l;
                  }
                  t.stateNode = e;
                }
              else
                Zt || Xr(u, t.type, t.stateNode);
            else
              t.stateNode = ov(
                u,
                a,
                t.memoizedProps
              );
          else
            n !== a ? (n === null ? (e = l.stateNode, e === null || ct || e.parentNode.removeChild(e)) : n.count--, a === null ? Zt || Xr(u, t.type, t.stateNode) : ov(u, a, t.memoizedProps)) : a === null && t.stateNode !== null && zf(
              t,
              t.memoizedProps,
              l.memoizedProps
            );
        break;
      case 27:
        he(e, t, a), pe(t), n & 512 && (ct || l === null || Wt(l, l.return)), l !== null && n & 4 && zf(
          t,
          t.memoizedProps,
          l.memoizedProps
        );
        break;
      case 5:
        if (u = Na, Na = !1, he(e, t, a), Na = u, pe(t), n & 512 && (ct || l === null || Wt(l, l.return)), t.flags & 32) {
          e = t.stateNode;
          try {
            Tu(e, ""), nt = !0;
          } catch (f) {
            mt(t, t.return, f);
          }
        }
        n & 4 && t.stateNode != null && (e = t.memoizedProps, zf(
          t,
          e,
          l !== null ? l.memoizedProps : e
        )), n & 1024 && (kf = !0);
        break;
      case 6:
        if (he(e, t, a), pe(t), n & 4) {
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
        if (nt = !1, hc = null, u = sa, sa = Qi(e.containerInfo), he(e, t, a), sa = u, pe(t), n & 4 && l !== null && l.memoizedState.isDehydrated)
          try {
            Bu(e.containerInfo);
          } catch (f) {
            mt(t, t.return, f);
          }
        kf && (kf = !1, wy(t)), nt = !1;
        break;
      case 4:
        n = Na, Na = Zt, l = Xh(), u = sa, sa = Qi(
          t.stateNode.containerInfo
        ), he(e, t, a), pe(t), sa = u, nt && gi && (qc = !0), nt = l, Na = n;
        break;
      case 12:
        he(e, t, a), pe(t);
        break;
      case 31:
        he(e, t, a), pe(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, $o(t, e)));
        break;
      case 13:
        he(e, t, a), pe(t), t.child.flags & 8192 && t.memoizedState !== null != (l !== null && l.memoizedState !== null) && (os = xe()), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, $o(t, e)));
        break;
      case 22:
        u = t.memoizedState !== null, i = l !== null && l.memoizedState !== null;
        var o = Zt, c = ct, s = Na;
        Zt = o || u, Na = s || u, ct = c || i, he(e, t, a), ct = c, Na = s, Zt = o, pe(t), n & 8192 && (e = t.stateNode, e._visibility = u ? e._visibility & -2 : e._visibility | 1, !u || l === null || i || Zt || ct || (e = i || ct, a = Zt, l = ct, Zt = u || Zt, ct = e, wl(t, 2), Zt = a, ct = l), !u && Na || Or(t, u)), n & 4 && (e = t.updateQueue, e !== null && (a = e.retryQueue, a !== null && (e.retryQueue = null, $o(t, a))));
        break;
      case 19:
        he(e, t, a), pe(t), n & 4 && (e = t.updateQueue, e !== null && (t.updateQueue = null, $o(t, e)));
        break;
      case 30:
        n & 512 && (ct || l === null || Wt(l, l.return)), n = Xh(), u = gi, i = (a & 335544064) === a, o = t.memoizedProps, gi = i && nl(
          o.default,
          o.update
        ) !== "none", he(e, t, a), pe(t), i && l !== null && nt && (t.flags |= 4), gi = u, nt = n;
        break;
      case 21:
        break;
      case 7:
        n & 512 && (ct || l === null || Wt(l, l.return)), l && l.stateNode !== null && (l.stateNode._fragmentFiber = t);
      default:
        he(e, t, a), pe(t);
    }
  }
  function pe(t) {
    var e = t.flags;
    if (e & 2) {
      try {
        for (var a, l = t.return; l !== null; ) {
          if (sy(l)) {
            a = l;
            break;
          }
          l = l.return;
        }
        l = null;
        for (var n = t.return; n !== null; ) {
          if (Ad(n)) {
            var u = n.stateNode;
            l === null ? l = [u] : l.push(u);
          }
          if (_d(n)) break;
          n = n.return;
        }
        var i = l;
        if (a == null) throw Error(N(160));
        switch (a.tag) {
          case 27:
            var o = a.stateNode, c = Of(t);
            Hc(
              t,
              c,
              o,
              i
            );
            break;
          case 5:
            var s = a.stateNode;
            a.flags & 32 && (Tu(s, ""), a.flags &= -33);
            var f = Of(t);
            Hc(
              t,
              f,
              s,
              i
            );
            break;
          case 3:
          case 4:
            var p = a.stateNode.containerInfo, d = Of(t);
            Sr(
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
  function wy(t) {
    if (t.subtreeFlags & 1024)
      for (t = t.child; t !== null; ) {
        var e = t;
        wy(e), e.tag === 5 && e.flags & 1024 && (e = e.stateNode, Mu = !0, e.reset(), Mu = !1), t = t.sibling;
      }
  }
  function Jn(t, e) {
    if (e.subtreeFlags & 9270)
      for (e = e.child; e !== null; )
        Ty(e, t), e = e.sibling;
    else hy(e, !1);
  }
  function Ty(t, e) {
    var a = t.alternate;
    if (a === null) Nr(t, !1);
    else
      switch (t.tag) {
        case 3:
          if (zr = wa = !1, xp(), Jn(e, t), !wa && !qc) {
            if (t = za, t !== null)
              for (var l = 0; l < t.length; l += 3) {
                a = t[l];
                var n = t[l + 1];
                Wy(a, t[l + 2]), a = a.ownerDocument.documentElement, a !== null && a.animate(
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
            )), zr = !0;
          }
          za = null;
          break;
        case 5:
          Jn(e, t);
          break;
        case 4:
          l = wa, wa = !1, Jn(e, t), wa && (qc = !0), wa = l;
          break;
        case 22:
          t.memoizedState === null && (a.memoizedState !== null ? Nr(t, !1) : Jn(e, t));
          break;
        case 30:
          l = wa, n = xp(), wa = !1, Jn(e, t), wa && (t.flags |= 4);
          var u = t.memoizedProps, i = t.stateNode;
          e = Ia(u, i), i = Ia(a.memoizedProps, i);
          var o = nl(u.default, u.update);
          o === "none" ? e = !1 : (u = a.memoizedState, a.memoizedState = null, a = t.child, Ee = 0, e = Dd(
            t,
            a,
            e,
            i,
            o,
            u,
            !0
          ), Ee !== (u === null ? 0 : u.length) && (t.flags |= 32)), (t.flags & 4) !== 0 && e ? (Ou(
            t,
            t.memoizedProps.onUpdate
          ), za = n) : n !== null && (n.push.apply(n, za), za = n), wa = (t.flags & 32) !== 0 ? !0 : l;
          break;
        default:
          Jn(e, t);
      }
  }
  function Ta(t, e) {
    if (e.subtreeFlags & 8772)
      for (e = e.child; e !== null; )
        py(t, e.alternate, e), e = e.sibling;
  }
  function wl(t, e) {
    for (t = t.child; t !== null; ) {
      var a = t, l = e;
      switch (a.tag) {
        case 0:
        case 11:
        case 14:
        case 15:
          Vl(4, a, a.return), wl(
            a,
            l
          );
          break;
        case 1:
          Wt(a, a.return);
          var n = a.stateNode;
          typeof n.componentWillUnmount == "function" && cy(
            a,
            a.return,
            n
          ), wl(
            a,
            l
          );
          break;
        case 27:
          (l & 2) !== 0 && u0(
            a.stateNode,
            a.type,
            a.memoizedProps
          );
        case 5:
          Wt(a, a.return), a.tag !== 5 && a.tag !== 27 || ki(a), wl(
            a,
            l
          );
          break;
        case 6:
          ki(a);
          break;
        case 26:
          Wt(a, a.return), n = a.stateNode, a.memoizedState !== null || n === null || ct || n.parentNode.removeChild(n), wl(
            a,
            l
          );
          break;
        case 22:
          a.memoizedState === null && wl(
            a,
            l
          );
          break;
        case 30:
          Wt(a, a.return), wl(
            a,
            l
          );
          break;
        case 7:
          Wt(a, a.return);
        default:
          wl(
            a,
            l
          );
      }
      t = t.sibling;
    }
  }
  function ca(t, e, a) {
    for (a = (e.subtreeFlags & 8772) !== 0 ? a : a & -2, e = e.child; e !== null; ) {
      var l = e.alternate, n = t, u = e, i = u.flags, o = (a & 1) !== 0;
      switch (u.tag) {
        case 0:
        case 11:
        case 15:
          ca(
            n,
            u,
            a
          ), eo(4, u);
          break;
        case 1:
          if (ca(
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
                  vg(s[n], c);
            } catch (f) {
              mt(l, l.return, f);
            }
          }
          o && i & 64 && oy(u), Ea(u, u.return);
          break;
        case 27:
          (a & 2) !== 0 && fy(u);
        case 5:
          u.tag !== 5 && u.tag !== 27 || Up(u), ca(
            n,
            u,
            a
          ), o && l === null && i & 4 && br(u), Ea(u, u.return);
          break;
        case 6:
          Up(u);
          break;
        case 26:
          c = u.stateNode, u.memoizedState !== null || c === null || Zt || Xr(
            Qi(c.ownerDocument),
            u.type,
            c
          ), ca(
            n,
            u,
            a
          ), o && l === null && i & 4 && br(u), Ea(u, u.return);
          break;
        case 12:
          ca(
            n,
            u,
            a
          );
          break;
        case 31:
          ca(
            n,
            u,
            a
          ), o && i & 4 && by(n, u);
          break;
        case 13:
          ca(
            n,
            u,
            a
          ), o && i & 4 && Sy(n, u);
          break;
        case 22:
          u.memoizedState === null && ca(
            n,
            u,
            a
          ), Ea(u, u.return);
          break;
        case 30:
          ca(
            n,
            u,
            a
          ), Ea(u, u.return);
          break;
        case 7:
          Ea(u, u.return);
        default:
          ca(
            n,
            u,
            a
          );
      }
      e = e.sibling;
    }
  }
  function Md(t, e) {
    var a = null;
    t !== null && t.memoizedState !== null && t.memoizedState.cachePool !== null && (a = t.memoizedState.cachePool.pool), t = null, e.memoizedState !== null && e.memoizedState.cachePool !== null && (t = e.memoizedState.cachePool.pool), t !== a && (t != null && t.refCount++, a != null && Pi(a));
  }
  function Bd(t, e) {
    t = null, e.alternate !== null && (t = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== t && (e.refCount++, t != null && Pi(t));
  }
  function $e(t, e, a, l) {
    var n = (a & 335544064) === a;
    if (e.subtreeFlags & (n ? 10262 : 10256))
      for (e = e.child; e !== null; )
        Ey(
          t,
          e,
          a,
          l
        ), e = e.sibling;
    else n && my(e);
  }
  function Ey(t, e, a, l) {
    var n = (a & 335544064) === a;
    n && e.alternate === null && e.return !== null && e.return.alternate !== null && fc(e);
    var u = e.flags;
    switch (e.tag) {
      case 0:
      case 11:
      case 15:
        $e(
          t,
          e,
          a,
          l
        ), u & 2048 && eo(9, e);
        break;
      case 1:
        $e(
          t,
          e,
          a,
          l
        );
        break;
      case 3:
        $e(
          t,
          e,
          a,
          l
        ), n && zr && (t = t.containerInfo, t = t.nodeType === 9 ? t.body : t.nodeName === "HTML" ? t.ownerDocument.body : t, t.style.viewTransitionName === "root" && (t.style.viewTransitionName = ""), t = t.ownerDocument.documentElement, t !== null && t.style.viewTransitionName === "none" && (t.style.viewTransitionName = "")), u & 2048 && (u = null, e.alternate !== null && (u = e.alternate.memoizedState.cache), e = e.memoizedState.cache, e !== u && (e.refCount++, u != null && Pi(u)));
        break;
      case 12:
        if (u & 2048) {
          $e(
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
          $e(
            t,
            e,
            a,
            l
          );
        break;
      case 31:
        $e(
          t,
          e,
          a,
          l
        );
        break;
      case 13:
        $e(
          t,
          e,
          a,
          l
        );
        break;
      case 23:
        break;
      case 22:
        i = e.stateNode, o = e.alternate, e.memoizedState !== null ? (n && o !== null && o.memoizedState === null && fc(o), i._visibility & 2 ? $e(
          t,
          e,
          a,
          l
        ) : Ci(
          t,
          e
        )) : (n && o !== null && o.memoizedState !== null && fc(e), i._visibility & 2 ? $e(
          t,
          e,
          a,
          l
        ) : (i._visibility |= 2, Fn(
          t,
          e,
          a,
          l,
          (e.subtreeFlags & 10256) !== 0 || !1
        ))), u & 2048 && Md(o, e);
        break;
      case 24:
        $e(
          t,
          e,
          a,
          l
        ), u & 2048 && Bd(e.alternate, e);
        break;
      case 30:
        n && (u = e.alternate, u !== null && (Ma(u.child, !0), Ma(e.child, !0))), $e(
          t,
          e,
          a,
          l
        );
        break;
      default:
        $e(
          t,
          e,
          a,
          l
        );
    }
  }
  function Fn(t, e, a, l, n) {
    for (n = n && ((e.subtreeFlags & 10256) !== 0 || !1), e = e.child; e !== null; ) {
      var u = t, i = e, o = a, c = l, s = i.flags;
      switch (i.tag) {
        case 0:
        case 11:
        case 15:
          Fn(
            u,
            i,
            o,
            c,
            n
          ), eo(8, i);
          break;
        case 23:
          break;
        case 22:
          var f = i.stateNode;
          i.memoizedState !== null ? f._visibility & 2 ? Fn(
            u,
            i,
            o,
            c,
            n
          ) : Ci(
            u,
            i
          ) : (f._visibility |= 2, Fn(
            u,
            i,
            o,
            c,
            n
          )), n && s & 2048 && Md(
            i.alternate,
            i
          );
          break;
        case 24:
          Fn(
            u,
            i,
            o,
            c,
            n
          ), n && s & 2048 && Bd(i.alternate, i);
          break;
        default:
          Fn(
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
  function Ci(t, e) {
    if (e.subtreeFlags & 10256)
      for (e = e.child; e !== null; ) {
        var a = t, l = e, n = l.flags;
        switch (l.tag) {
          case 22:
            Ci(a, l), n & 2048 && Md(
              l.alternate,
              l
            );
            break;
          case 24:
            Ci(a, l), n & 2048 && Bd(l.alternate, l);
            break;
          default:
            Ci(a, l);
        }
        e = e.sibling;
      }
  }
  var mn = 8192;
  function fn(t, e, a) {
    if (t.subtreeFlags & mn)
      for (t = t.child; t !== null; )
        zy(
          t,
          e,
          a
        ), t = t.sibling;
  }
  function zy(t, e, a) {
    switch (t.tag) {
      case 26:
        fn(
          t,
          e,
          a
        ), t.flags & mn && (t.memoizedState !== null ? zw(
          a,
          sa,
          t.memoizedState,
          t.memoizedProps
        ) : (t = t.stateNode, (e & 335544128) === e && fv(a, t)));
        break;
      case 5:
        fn(
          t,
          e,
          a
        ), t.flags & mn && (t = t.stateNode, (e & 335544128) === e && fv(a, t));
        break;
      case 3:
      case 4:
        var l = sa;
        sa = Qi(t.stateNode.containerInfo), fn(
          t,
          e,
          a
        ), sa = l;
        break;
      case 22:
        t.memoizedState === null && (l = t.alternate, l !== null && l.memoizedState !== null ? (l = mn, mn = 16777216, fn(
          t,
          e,
          a
        ), mn = l) : fn(
          t,
          e,
          a
        ));
        break;
      case 30:
        if ((t.flags & mn) !== 0 && (l = t.memoizedProps.name, l != null && l !== "auto")) {
          var n = t.stateNode;
          n.paired = null, Ue === null && (Ue = /* @__PURE__ */ new Map()), Ue.set(l, n);
        }
        fn(
          t,
          e,
          a
        );
        break;
      default:
        fn(
          t,
          e,
          a
        );
    }
  }
  function Oy(t) {
    var e = t.alternate;
    if (e !== null && (t = e.child, t !== null)) {
      e.child = null;
      do
        e = t.sibling, t.sibling = null, t = e;
      while (t !== null);
    }
  }
  function fi(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          $t = l, Cy(
            l,
            t
          );
        }
      Oy(t);
    }
    if (t.subtreeFlags & 10256)
      for (t = t.child; t !== null; )
        ky(t), t = t.sibling;
  }
  function ky(t) {
    switch (t.tag) {
      case 0:
      case 11:
      case 15:
        fi(t), t.flags & 2048 && Vl(9, t, t.return);
        break;
      case 3:
        fi(t);
        break;
      case 12:
        fi(t);
        break;
      case 22:
        var e = t.stateNode;
        t.memoizedState !== null && e._visibility & 2 && (t.return === null || t.return.tag !== 13) ? (e._visibility &= -3, rc(t)) : fi(t);
        break;
      default:
        fi(t);
    }
  }
  function rc(t) {
    var e = t.deletions;
    if ((t.flags & 16) !== 0) {
      if (e !== null)
        for (var a = 0; a < e.length; a++) {
          var l = e[a];
          $t = l, Cy(
            l,
            t
          );
        }
      Oy(t);
    }
    for (t = t.child; t !== null; ) {
      switch (e = t, e.tag) {
        case 0:
        case 11:
        case 15:
          Vl(8, e, e.return), rc(e);
          break;
        case 22:
          a = e.stateNode, a._visibility & 2 && (a._visibility &= -3, rc(e));
          break;
        default:
          rc(e);
      }
      t = t.sibling;
    }
  }
  function Cy(t, e) {
    for (; $t !== null; ) {
      var a = $t;
      switch (a.tag) {
        case 0:
        case 11:
        case 15:
          Vl(8, a, e);
          break;
        case 23:
        case 22:
          if (a.memoizedState !== null && a.memoizedState.cachePool !== null) {
            var l = a.memoizedState.cachePool.pool;
            l != null && l.refCount++;
          }
          break;
        case 24:
          Pi(a.memoizedState.cache);
      }
      if (l = a.child, l !== null) l.return = a, $t = l;
      else
        t: for (a = t; $t !== null; ) {
          l = $t;
          var n = l.sibling, u = l.return;
          if (gy(l), l === a) {
            $t = null;
            break t;
          }
          if (n !== null) {
            n.return = u, $t = n;
            break t;
          }
          $t = u;
        }
    }
  }
  var wN = {
    getCacheForType: function(t) {
      var e = It(qt), a = e.data.get(t);
      return a === void 0 && (a = t(), e.data.set(t, a)), a;
    },
    cacheSignal: function() {
      return It(qt).controller.signal;
    }
  }, TN = typeof WeakMap == "function" ? WeakMap : Map, ut = 0, pt = null, I = null, P = 0, rt = 0, Me = null, _l = !1, qu = !1, Rd = !1, al = 0, Rt = 0, Zl = 0, Sn = 0, Lc = 0, He = 0, zu = 0, _i = null, Te = null, Cr = !1, os = 0, _y = 0, jc = 1 / 0, Yc = null, ql = null, Dt = 0, ra = null, Cn = null, Da = 0, _r = 0, Ar = null, Ay = null, yu = null, bu = null, Su = null, Ai = 0, dc = null;
  function je() {
    return (ut & 2) !== 0 && P !== 0 ? P & -P : G.T !== null ? Hd() : Rv();
  }
  function Dy() {
    if (He === 0)
      if ((P & 536870912) === 0 || K) {
        var t = Ro;
        Ro <<= 1, (Ro & 3932160) === 0 && (Ro = 262144), He = t;
      } else He = 536870912;
    return t = ae.current, t !== null && (t.flags |= 32), He;
  }
  function Ou(t, e) {
    if (e != null) {
      var a = t.stateNode, l = a.ref;
      l === null && (l = a.ref = Iy(
        Ia(t.memoizedProps, a)
      )), bu === null && (bu = []), bu.push(e.bind(null, l));
    }
  }
  function Oe(t, e, a) {
    (t === pt && (rt === 2 || rt === 9) || t.cancelPendingCommit !== null) && (ku(t, 0), Al(
      t,
      P,
      He,
      !1
    )), Wi(t, a), ((ut & 2) === 0 || t !== pt) && (t === pt && ((ut & 2) === 0 && (Sn |= a), Rt === 4 && Al(
      t,
      P,
      He,
      !1
    )), Ra(t));
  }
  function My(t, e, a) {
    if ((ut & 6) !== 0) throw Error(N(327));
    var l = !a && (e & 127) === 0 && (e & t.expiredLanes) === 0 || Ji(t, e), n = l ? ON(t, e) : Cf(t, e, !0), u = l;
    do {
      if (n === 0) {
        qu && !l && Al(t, e, 0, !1);
        break;
      } else {
        if (a = t.current.alternate, u && !EN(a)) {
          n = Cf(t, e, !1), u = !1;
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
              n = _i;
              var c = o.current.memoizedState.isDehydrated;
              if (c && (ku(o, i).flags |= 256), i = Cf(
                o,
                i,
                !1
              ), i !== 2 && i !== 6) {
                if (Rd && !c) {
                  o.errorRecoveryDisabledLanes |= u, Sn |= u, n = 4;
                  break t;
                }
                u = Te, Te = n, u !== null && (Te === null ? Te = u : Te.push.apply(
                  Te,
                  u
                ));
              }
              n = i;
            }
            if (u = !1, n !== 2) continue;
          }
        }
        if (n === 1) {
          ku(t, 0), Al(t, e, 0, !0);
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
              Al(
                l,
                e,
                He,
                !_l
              );
              break t;
            case 2:
              Te = null;
              break;
            case 3:
            case 5:
              break;
            default:
              throw Error(N(329));
          }
          if ((e & 62914560) === e && (n = os + 300 - xe(), 10 < n)) {
            if (Al(
              l,
              e,
              He,
              !_l
            ), $c(l, 0, !0) !== 0) break t;
            Da = e, l.timeoutHandle = qd(
              Lp.bind(
                null,
                l,
                a,
                Te,
                Yc,
                Cr,
                e,
                He,
                Sn,
                zu,
                _l,
                u,
                "Throttled",
                -0,
                0
              ),
              n
            );
            break t;
          }
          Lp(
            l,
            a,
            Te,
            Yc,
            Cr,
            e,
            He,
            Sn,
            zu,
            _l,
            u,
            null,
            -0,
            0
          );
        }
      }
      break;
    } while (!0);
    Ra(t);
  }
  function Lp(t, e, a, l, n, u, i, o, c, s, f, p, d, h) {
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
      unsuspend: ka
    }, Ue = null, zy(
      e,
      u,
      p
    ), T && (b = p, T = t.containerInfo, T = (T.nodeType === 9 ? T : T.ownerDocument).__reactViewTransition, T != null && (b.count++, b.waitingForViewTransition = !0, b = Xi.bind(b), T.finished.then(b, b))), b = (u & 62914560) === u ? os - xe() : (u & 4194048) === u ? _y - xe() : 0, b = Ow(
      p,
      b
    ), b !== null)) {
      Da = u, t.cancelPendingCommit = b(
        Yp.bind(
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
      ), Al(t, u, i, !s);
      return;
    }
    Yp(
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
  function EN(t) {
    for (var e = t; ; ) {
      var a = e.tag;
      if ((a === 0 || a === 11 || a === 15) && e.flags & 16384 && (a = e.updateQueue, a !== null && (a = a.stores, a !== null)))
        for (var l = 0; l < a.length; l++) {
          var n = a[l], u = n.getSnapshot;
          n = n.value;
          try {
            if (!Ye(u(), n)) return !1;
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
  function Al(t, e, a, l) {
    e = _v(t, e), e &= ~Lc, e &= ~Sn, t.suspendedLanes |= e, t.pingedLanes &= ~e, l && (t.warmLanes |= e), l = t.expirationTimes;
    for (var n = e; 0 < n; ) {
      var u = 31 - Le(n), i = 1 << u;
      l[u] = -1, n &= ~i;
    }
    a !== 0 && Dv(t, a, e);
  }
  function cs() {
    return (ut & 6) === 0 ? (ao(0, !1), !1) : !0;
  }
  function Ud() {
    if (I !== null) {
      if (rt === 0)
        var t = I.return;
      else
        t = I, Ka = Bn = null, yd(t), pu = null, xi = 0, t = I;
      for (; t !== null; )
        iy(t.alternate, t), t = t.return;
      I = null;
    }
  }
  function ku(t, e) {
    var a = t.timeoutHandle;
    return a !== -1 && (t.timeoutHandle = -1, ZN(a)), a = t.cancelPendingCommit, a !== null && (t.cancelPendingCommit = null, a()), Da = 0, Ud(), pt = t, I = a = Ja(t.current, null), P = e, rt = 0, Me = null, _l = !1, qu = Ji(t, e), Rd = !1, zu = He = Lc = Sn = Zl = Rt = 0, Te = _i = null, Cr = !1, al = _v(t, e), Ic(), a;
  }
  function By(t, e) {
    Z = null, G.H = Bc, e === Hu || e === es ? (e = dp(), rt = 3) : e === fd ? (e = dp(), rt = 4) : rt = e === Od ? 8 : e !== null && typeof e == "object" && typeof e.then == "function" ? 6 : 1, Me = e, I === null && (Rt = 1, Rc(
      t,
      Ie(e, t.current)
    ));
  }
  function Ry() {
    var t = ae.current;
    return t === null ? !0 : (P & 4194048) === P ? ie === null : (P & 62914560) === P || (P & 536870912) !== 0 ? t === ie : !1;
  }
  function Uy() {
    var t = G.H;
    return G.H = Bc, t === null ? Bc : t;
  }
  function Hy() {
    var t = G.A;
    return G.A = wN, t;
  }
  function Gc() {
    Rt = 4, _l || (P & 4194048) !== P && ae.current !== null || (qu = !0), (Zl & 134217727) === 0 && (Sn & 134217727) === 0 || pt === null || Al(
      pt,
      P,
      He,
      !1
    );
  }
  function Cf(t, e, a) {
    var l = ut;
    ut |= 2;
    var n = Uy(), u = Hy();
    (pt !== t || P !== e) && (Yc = null, ku(t, e)), e = !1;
    var i = Rt;
    t: do
      try {
        if (rt !== 0 && I !== null) {
          var o = I, c = Me;
          switch (rt) {
            case 8:
              Ud(), i = 6;
              break t;
            case 3:
            case 2:
            case 9:
            case 6:
              ae.current === null && (e = !0);
              var s = rt;
              if (rt = 0, Me = null, fu(t, o, c, s), a && qu) {
                i = 0;
                break t;
              }
              break;
            default:
              s = rt, rt = 0, Me = null, fu(t, o, c, s);
          }
        }
        zN(), i = Rt;
        break;
      } catch (f) {
        By(t, f);
      }
    while (!0);
    return e && t.shellSuspendCounter++, Ka = Bn = null, ut = l, G.H = n, G.A = u, I === null && (pt = null, P = 0, Ic()), i;
  }
  function zN() {
    for (; I !== null; ) xy(I);
  }
  function ON(t, e) {
    var a = ut;
    ut |= 2;
    var l = Uy(), n = Hy();
    pt !== t || P !== e ? (Yc = null, jc = xe() + 500, ku(t, e)) : qu = Ji(
      t,
      e
    );
    t: do
      try {
        if (rt !== 0 && I !== null) {
          e = I;
          var u = Me;
          e: switch (rt) {
            case 1:
              rt = 0, Me = null, fu(t, e, u, 1);
              break;
            case 2:
            case 9:
              if (rp(u)) {
                rt = 0, Me = null, jp(e);
                break;
              }
              e = function() {
                rt !== 2 && rt !== 9 || pt !== t || (rt = 7), Ra(t);
              }, u.then(e, e);
              break t;
            case 3:
              rt = 7;
              break t;
            case 4:
              rt = 5;
              break t;
            case 7:
              rp(u) ? (rt = 0, Me = null, jp(e)) : (rt = 0, Me = null, fu(t, e, u, 7));
              break;
            case 5:
              var i = null;
              switch (I.tag) {
                case 26:
                  i = I.memoizedState;
                case 5:
                case 27:
                  var o = I;
                  if (i ? c0(i) : o.stateNode.complete) {
                    rt = 0, Me = null;
                    var c = o.sibling;
                    if (c !== null) I = c;
                    else {
                      var s = o.return;
                      s !== null ? (I = s, ss(s)) : I = null;
                    }
                    break e;
                  }
              }
              rt = 0, Me = null, fu(t, e, u, 5);
              break;
            case 6:
              rt = 0, Me = null, fu(t, e, u, 6);
              break;
            case 8:
              Ud(), Rt = 6;
              break t;
            default:
              throw Error(N(462));
          }
        }
        kN();
        break;
      } catch (f) {
        By(t, f);
      }
    while (!0);
    return Ka = Bn = null, G.H = l, G.A = n, ut = a, I !== null ? 0 : (pt = null, P = 0, Ic(), Rt);
  }
  function kN() {
    for (; I !== null && !Xb(); )
      xy(I);
  }
  function xy(t) {
    var e = uy(t.alternate, t, al);
    t.memoizedProps = t.pendingProps, e === null ? ss(t) : I = e;
  }
  function jp(t) {
    var e = t, a = e.alternate;
    switch (e.tag) {
      case 15:
      case 0:
        e = Cp(
          a,
          e,
          e.pendingProps,
          e.type,
          void 0,
          P
        );
        break;
      case 11:
        e = Cp(
          a,
          e,
          e.pendingProps,
          e.type.render,
          e.ref,
          P
        );
        break;
      case 5:
        yd(e);
        var l = e;
        l === Jt && (K ? (Oc(l), l.tag === 5 && l.stateNode != null && (wt = l.stateNode)) : (Oc(l), K = !0));
      default:
        iy(a, e), e = I = og(e, al), e = uy(a, e, al);
    }
    t.memoizedProps = t.pendingProps, e === null ? ss(t) : I = e;
  }
  function fu(t, e, a, l) {
    Ka = Bn = null, yd(e), pu = null, xi = 0;
    var n = e.return;
    try {
      if (hN(
        t,
        n,
        e,
        a,
        P
      )) {
        Rt = 1, Rc(
          t,
          Ie(a, t.current)
        ), I = null;
        return;
      }
    } catch (u) {
      if (n !== null) throw I = n, u;
      Rt = 1, Rc(
        t,
        Ie(a, t.current)
      ), I = null;
      return;
    }
    e.flags & 32768 ? (K || l === 1 ? t = !0 : qu || (P & 536870912) !== 0 ? t = !1 : (_l = t = !0, (l === 2 || l === 9 || l === 3 || l === 6) && (l = ae.current, l !== null && l.tag === 13 && (l.flags |= 16384))), qy(e, t)) : ss(e);
  }
  function ss(t) {
    var e = t;
    do {
      if ((e.flags & 32768) !== 0) {
        qy(
          e,
          _l
        );
        return;
      }
      t = e.return;
      var a = yN(
        e.alternate,
        e,
        al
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
    Rt === 0 && (Rt = 5);
  }
  function qy(t, e) {
    do {
      var a = bN(t.alternate, t);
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
    Rt = 6, I = null;
  }
  function Yp(t, e, a, l, n, u, i, o, c, s, f, p) {
    t.cancelPendingCommit = null;
    do
      fs();
    while (Dt !== 0);
    if ((ut & 6) !== 0) throw Error(N(327));
    if (e !== null) {
      if (e === t.current) throw Error(N(177));
      t === pt && (I = pt = null, P = 0), Cn = e, ra = t, Da = a, Ar = n, Ay = l, CN(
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
  function CN(t, e, a, l, n, u, i) {
    var o = e.lanes | e.childLanes;
    if (_r = o, o |= nd, tS(
      t,
      a,
      o,
      l,
      n,
      u
    ), bu = null, (a & 335544064) === a ? (Su = aN(t), l = 10262) : (Su = null, l = 10256), (e.subtreeFlags & l) !== 0 || (e.flags & l) !== 0 ? (t.callbackNode = null, t.callbackPriority = 0, RN(Nc, function() {
      return Rr(), null;
    })) : (t.callbackNode = null, t.callbackPriority = 0), xc = !1, l = (e.flags & 13878) !== 0, (e.subtreeFlags & 13878) !== 0 || l) {
      l = G.T, G.T = null, n = it.p, it.p = 2, u = ut, ut |= 4;
      try {
        SN(t, e, a);
      } finally {
        ut = u, it.p = n, G.T = l;
      }
    }
    Dt = 1, xc ? yu = IN(
      i,
      t.containerInfo,
      Su,
      Dr,
      Mr,
      AN,
      Br,
      Rr,
      _N,
      null,
      null
    ) : (Dr(), Mr(), Br());
  }
  function _N(t) {
    if (Dt !== 0) {
      var e = ra.onRecoverableError;
      e(t, { componentStack: null });
    }
  }
  function AN() {
    Dt === 3 && (Dt = 0, Ty(Cn, ra), Dt = 4);
  }
  function Dr() {
    if (Dt === 1) {
      Dt = 0;
      var t = ra, e = Cn, a = Da, l = (e.flags & 13878) !== 0;
      if ((e.subtreeFlags & 13878) !== 0 || l) {
        l = G.T, G.T = null;
        var n = it.p;
        it.p = 2;
        var u = ut;
        ut |= 4;
        try {
          gi = qc = !1, Ny(e, t, a), a = qr;
          var i = Pv(t.containerInfo), o = a.focusedElem, c = a.selectionRange;
          if (i !== o && o && o.ownerDocument && Iv(
            o.ownerDocument.documentElement,
            o
          )) {
            if (c !== null && ld(o)) {
              var s = c.start, f = c.end;
              if (f === void 0 && (f = s), "selectionStart" in o)
                o.selectionStart = s, o.selectionEnd = Math.min(
                  f,
                  o.value.length
                );
              else {
                var p = o.ownerDocument || document, d = p && p.defaultView || window;
                if (d.getSelection) {
                  var h = d.getSelection(), b = o.textContent.length, T = Math.min(c.start, b), U = c.end === void 0 ? T : Math.min(c.end, b);
                  !h.extend && T > U && (i = U, U = T, T = i);
                  var m = lp(
                    o,
                    T
                  ), r = lp(
                    o,
                    U
                  );
                  if (m && r && (h.rangeCount !== 1 || h.anchorNode !== m.node || h.anchorOffset !== m.offset || h.focusNode !== r.node || h.focusOffset !== r.offset)) {
                    var v = p.createRange();
                    v.setStart(m.node, m.offset), h.removeAllRanges(), T > U ? (h.addRange(v), h.extend(r.node, r.offset)) : (v.setEnd(r.node, r.offset), h.addRange(v));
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
          Mu = !!xr, qr = xr = null;
        } finally {
          ut = u, it.p = n, G.T = l;
        }
      }
      t.current = e, Dt = 2;
    }
  }
  function Mr() {
    if (Dt === 2) {
      Dt = 0;
      var t = ra, e = Cn, a = (e.flags & 8772) !== 0;
      if ((e.subtreeFlags & 8772) !== 0 || a) {
        a = G.T, G.T = null;
        var l = it.p;
        it.p = 2;
        var n = ut;
        ut |= 4;
        try {
          py(t, e.alternate, e);
        } finally {
          ut = n, it.p = l, G.T = a;
        }
      }
      Dt = 3;
    }
  }
  function Br() {
    if (Dt === 4 || Dt === 3) {
      Dt = 0;
      var t = yu;
      yu = null, Vb();
      var e = ra, a = Cn, l = Da, n = Ay, u = (l & 335544064) === l ? 10262 : 10256;
      if ((a.subtreeFlags & u) !== 0 || (a.flags & u) !== 0 ? Dt = 5 : (Dt = 0, Cn = ra = null, Ly(e, e.pendingLanes)), u = e.pendingLanes, u === 0 && (ql = null), Fr(l), a = a.stateNode, qe && typeof qe.onCommitFiberRoot == "function")
        try {
          qe.onCommitFiberRoot(
            Ki,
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
      if (n = bu, i = Su, Su = null, n !== null && (bu = null, i === null && (i = []), t !== null))
        for (c = 0; c < n.length; c++)
          a = (0, n[c])(
            i
          ), a !== void 0 && t.finished.finally(a);
      (Da & 3) !== 0 && fs(), Ra(e), u = e.pendingLanes, (l & 261930) !== 0 && (u & 42) !== 0 ? e === dc ? Ai++ : (Ai = 0, dc = e) : (Ai = 0, dc = null), ao(0, !1);
    }
  }
  function Ly(t, e) {
    (t.pooledCacheLanes &= e) === 0 && (e = t.pooledCache, e != null && (t.pooledCache = null, Pi(e)));
  }
  function fs() {
    return yu !== null && (yu.skipTransition(), yu = null), Dr(), Mr(), Br(), Rr();
  }
  function Rr() {
    if (Dt !== 5) return !1;
    var t = ra, e = _r;
    _r = 0;
    var a = Fr(Da), l = G.T, n = it.p;
    try {
      it.p = 32 > a ? 32 : a, G.T = null, a = Ar, Ar = null;
      var u = ra, i = Da;
      if (Dt = 0, Cn = ra = null, Da = 0, (ut & 6) !== 0) throw Error(N(331));
      var o = ut;
      if (ut |= 4, ky(u.current), Ey(
        u,
        u.current,
        i,
        a
      ), ut = o, ao(0, !1), qe && typeof qe.onPostCommitFiberRoot == "function")
        try {
          qe.onPostCommitFiberRoot(Ki, u);
        } catch {
        }
      return !0;
    } finally {
      it.p = n, G.T = l, Ly(t, e);
    }
  }
  function Gp(t, e, a) {
    e = Ie(a, e), e = mr(t.stateNode, e, 2), t = Ul(t, e, 2), t !== null && (Wi(t, 2), Ra(t));
  }
  function mt(t, e, a) {
    if (t.tag === 3)
      Gp(t, t, a);
    else
      for (; e !== null; ) {
        if (e.tag === 3) {
          Gp(
            e,
            t,
            a
          );
          break;
        } else if (e.tag === 1) {
          var l = e.stateNode;
          if (typeof e.type.getDerivedStateFromError == "function" || typeof l.componentDidCatch == "function" && (ql === null || !ql.has(l))) {
            t = Ie(a, t), a = ty(2), l = Ul(e, a, 2), l !== null && (ey(
              a,
              l,
              e,
              t
            ), Wi(l, 2), Ra(l));
            break;
          }
        }
        e = e.return;
      }
  }
  function _f(t, e, a) {
    var l = t.pingCache;
    if (l === null) {
      l = t.pingCache = new TN();
      var n = /* @__PURE__ */ new Set();
      l.set(e, n);
    } else
      n = l.get(e), n === void 0 && (n = /* @__PURE__ */ new Set(), l.set(e, n));
    n.has(a) || (Rd = !0, n.add(a), t = DN.bind(null, t, e, a), e.then(t, t));
  }
  function DN(t, e, a) {
    var l = t.pingCache;
    l !== null && l.delete(e), t.pingedLanes |= t.suspendedLanes & a, t.warmLanes &= ~a, pt === t && (P & a) === a && ((Rt === 4 || Rt === 3 && (P & 62914560) === P && 300 > xe() - os) && (ut & 2) === 0 ? ku(t, 0) : Lc |= a, zu === P && (zu = 0)), Ra(t);
  }
  function jy(t, e) {
    e === 0 && (e = Av()), t = Mn(t, e), t !== null && (Wi(t, e), Ra(t));
  }
  function MN(t) {
    var e = t.memoizedState, a = 0;
    e !== null && (a = e.retryLane), jy(t, a);
  }
  function BN(t, e) {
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
    l !== null && l.delete(e), jy(t, a);
  }
  function RN(t, e) {
    return Jr(t, e);
  }
  var Cu = null, In = null, Ur = !1, Qc = !1, Af = !1, Dl = 0;
  function Ra(t) {
    t !== In && t.next === null && (In === null ? Cu = In = t : In = In.next = t), Qc = !0, Ur || (Ur = !0, HN());
  }
  function ao(t, e) {
    if (!Af && Qc) {
      Af = !0;
      do
        for (var a = !1, l = Cu; l !== null; ) {
          if (!e)
            if (t !== 0) {
              var n = l.pendingLanes;
              if (n === 0) var u = 0;
              else {
                var i = l.suspendedLanes, o = l.pingedLanes;
                u = (1 << 31 - Le(42 | t) + 1) - 1, u &= n & ~(i & ~o), u = u & 201326741 ? u & 201326741 | 1 : u ? u | 2 : 0;
              }
              u !== 0 && (a = !0, Qp(l, u));
            } else
              u = P, u = $c(
                l,
                l === pt ? u : 0,
                l.cancelPendingCommit !== null || l.timeoutHandle !== -1
              ), (u & 3) === 0 || Ji(l, u) || (a = !0, Qp(l, u));
          l = l.next;
        }
      while (a);
      Af = !1;
    }
  }
  function UN() {
    Yy();
  }
  function Yy() {
    Qc = Ur = !1;
    var t = 0;
    Dl !== 0 && VN() && (t = Dl);
    for (var e = xe(), a = null, l = Cu; l !== null; ) {
      var n = l.next, u = Gy(l, e);
      u === 0 ? (l.next = null, a === null ? Cu = n : a.next = n, n === null && (In = a)) : (a = l, (t !== 0 || (u & 3) !== 0) && (Qc = !0)), l = n;
    }
    Dt !== 0 && Dt !== 5 || ao(t, !1), Dl !== 0 && (Dl = 0);
  }
  function Gy(t, e) {
    for (var a = t.suspendedLanes, l = t.pingedLanes, n = t.expirationTimes, u = t.pendingLanes & -62914561; 0 < u; ) {
      var i = 31 - Le(u), o = 1 << i, c = n[i];
      c === -1 ? ((o & a) === 0 || (o & l) !== 0) && (n[i] = Pb(o, e)) : c <= e && (t.expiredLanes |= o), u &= ~o;
    }
    if (e = pt, a = P, a = $c(
      t,
      t === e ? a : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l = t.callbackNode, a === 0 || t === e && (rt === 2 || rt === 9) || t.cancelPendingCommit !== null)
      return l !== null && l !== null && cf(l), t.callbackNode = null, t.callbackPriority = 0;
    if ((a & 3) === 0 || Ji(t, a)) {
      if (e = a & -a, e === t.callbackPriority) return e;
      switch (l !== null && cf(l), Fr(a)) {
        case 2:
        case 8:
          a = kv;
          break;
        case 32:
          a = Nc;
          break;
        case 268435456:
          a = Cv;
          break;
        default:
          a = Nc;
      }
      return l = Qy.bind(null, t), a = Jr(a, l), t.callbackPriority = e, t.callbackNode = a, e;
    }
    return l !== null && l !== null && cf(l), t.callbackPriority = 2, t.callbackNode = null, 2;
  }
  function Qy(t, e) {
    if (Dt !== 0 && Dt !== 5)
      return t.callbackNode = null, t.callbackPriority = 0, null;
    var a = t.callbackNode;
    if (fs() && t.callbackNode !== a)
      return null;
    var l = P;
    return l = $c(
      t,
      t === pt ? l : 0,
      t.cancelPendingCommit !== null || t.timeoutHandle !== -1
    ), l === 0 ? null : (My(t, l, e), Gy(t, xe()), t.callbackNode != null && t.callbackNode === a ? Qy.bind(null, t) : null);
  }
  function Qp(t, e) {
    if (fs()) return null;
    My(t, e, !0);
  }
  function HN() {
    $N(function() {
      (ut & 6) !== 0 ? Jr(
        Ov,
        UN
      ) : Yy();
    });
  }
  function Hd() {
    if (Dl === 0) {
      var t = En;
      t === 0 && (t = Bo, Bo <<= 1, (Bo & 261888) === 0 && (Bo = 256)), Dl = t;
    }
    return Dl;
  }
  function Xp(t) {
    return t == null || typeof t == "symbol" || typeof t == "boolean" ? null : typeof t == "function" ? t : tc(t);
  }
  function xN(t, e, a, l, n) {
    if (e === "submit" && a && a.stateNode === n) {
      var u = Xp(
        (n[Ce] || null).action
      ), i = l.submitter;
      i && (e = (e = i[Ce] || null) ? Xp(e.formAction) : i.getAttribute("formAction"), e !== null && (u = e, i = null));
      var o = new Jc(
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
                if (Dl !== 0) {
                  var c = new FormData(n, i);
                  rr(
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
                typeof u == "function" && (o.preventDefault(), c = new FormData(n, i), rr(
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
  for (Ko = 0; Ko < tr.length; Ko++)
    Jo = tr[Ko], Vp = Jo.toLowerCase(), Zp = Jo[0].toUpperCase() + Jo.slice(1), da(
      Vp,
      "on" + Zp
    );
  var Jo, Vp, Zp, Ko;
  da(eg, "onAnimationEnd");
  da(ag, "onAnimationIteration");
  da(lg, "onAnimationStart");
  da("dblclick", "onDoubleClick");
  da("focusin", "onFocus");
  da("focusout", "onBlur");
  da(KS, "onTransitionRun");
  da(JS, "onTransitionStart");
  da(WS, "onTransitionCancel");
  da(ng, "onTransitionEnd");
  wu("onMouseEnter", ["mouseout", "mouseover"]);
  wu("onMouseLeave", ["mouseout", "mouseover"]);
  wu("onPointerEnter", ["pointerout", "pointerover"]);
  wu("onPointerLeave", ["pointerout", "pointerover"]);
  An(
    "onChange",
    "change click focusin focusout input keydown keyup selectionchange".split(" ")
  );
  An(
    "onSelect",
    "focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(
      " "
    )
  );
  An("onBeforeInput", [
    "compositionend",
    "keypress",
    "textInput",
    "paste"
  ]);
  An(
    "onCompositionEnd",
    "compositionend focusout keydown keypress keyup mousedown".split(" ")
  );
  An(
    "onCompositionStart",
    "compositionstart focusout keydown keypress keyup mousedown".split(" ")
  );
  An(
    "onCompositionUpdate",
    "compositionupdate focusout keydown keypress keyup mousedown".split(" ")
  );
  var ji = "abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(
    " "
  ), qN = new Set(
    "beforetoggle cancel close invalid load scroll scrollend toggle".split(" ").concat(ji)
  );
  function Xy(t, e) {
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
              Tc(f);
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
              Tc(f);
            }
            n.currentTarget = null, u = c;
          }
      }
    }
  }
  function F(t, e) {
    var a = e[jh];
    a === void 0 && (a = e[jh] = /* @__PURE__ */ new Set());
    var l = t + "__bubble";
    a.has(l) || (Vy(e, t, 2, !1), a.add(l));
  }
  function Df(t, e, a) {
    var l = 0;
    e && (l |= 4), Vy(
      a,
      t,
      l,
      e
    );
  }
  var Wo = "_reactListening" + Math.random().toString(36).slice(2);
  function xd(t) {
    if (!t[Wo]) {
      t[Wo] = !0, Hv.forEach(function(a) {
        a !== "selectionchange" && (qN.has(a) || Df(a, !1, t), Df(a, !0, t));
      });
      var e = t.nodeType === 9 ? t : t.ownerDocument;
      e === null || e[Wo] || (e[Wo] = !0, Df("selectionchange", !1, e));
    }
  }
  function Vy(t, e, a, l) {
    switch (p0(e)) {
      case 2:
        var n = Aw;
        break;
      case 8:
        n = Dw;
        break;
      default:
        n = Xd;
    }
    a = n.bind(
      null,
      e,
      a,
      t
    ), n = void 0, !Wf || e !== "touchstart" && e !== "touchmove" && e !== "wheel" || (n = !0), l ? n !== void 0 ? t.addEventListener(e, a, {
      capture: !0,
      passive: n
    }) : t.addEventListener(e, a, !0) : n !== void 0 ? t.addEventListener(e, a, {
      passive: n
    }) : t.addEventListener(e, a, !1);
  }
  function Mf(t, e, a, l, n) {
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
            if (i = hn(o), i === null) return;
            if (c = i.tag, c === 5 || c === 6 || c === 26 || c === 27) {
              l = u = i;
              continue t;
            }
            o = o.parentNode;
          }
        }
        l = l.return;
      }
    Xv(function() {
      var s = u, f = Pr(a), p = [];
      t: {
        var d = ug.get(t);
        if (d !== void 0) {
          var h = Jc, b = t;
          switch (t) {
            case "keypress":
              if (ac(a) === 0) break t;
            case "keydown":
            case "keyup":
              h = ES;
              break;
            case "focusin":
              b = "focus", h = hf;
              break;
            case "focusout":
              b = "blur", h = hf;
              break;
            case "beforeblur":
            case "afterblur":
              h = hf;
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
              h = Kh;
              break;
            case "drag":
            case "dragend":
            case "dragenter":
            case "dragexit":
            case "dragleave":
            case "dragover":
            case "dragstart":
            case "drop":
              h = dS;
              break;
            case "touchcancel":
            case "touchend":
            case "touchmove":
            case "touchstart":
              h = _S;
              break;
            case eg:
            case ag:
            case lg:
              h = pS;
              break;
            case ng:
              h = DS;
              break;
            case "scroll":
            case "scrollend":
              h = fS;
              break;
            case "wheel":
              h = BS;
              break;
            case "copy":
            case "cut":
            case "paste":
              h = gS;
              break;
            case "gotpointercapture":
            case "lostpointercapture":
            case "pointercancel":
            case "pointerdown":
            case "pointermove":
            case "pointerout":
            case "pointerover":
            case "pointerup":
              h = Wh;
              break;
            case "submit":
              h = kS;
              break;
            case "toggle":
            case "beforetoggle":
              h = US;
          }
          var T = (e & 4) !== 0, U = !T && (t === "scroll" || t === "scrollend"), m = T ? d !== null ? d + "Capture" : null : d;
          T = [];
          for (var r = s, v; r !== null; ) {
            var y = r;
            if (v = y.stateNode, y = y.tag, y !== 5 && y !== 26 && y !== 27 || v === null || m === null || (y = Mi(r, m), y != null && T.push(
              Yi(r, y, v)
            )), U) break;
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
          if (h = t === "mouseover" || t === "pointerover", d = t === "mouseout" || t === "pointerout", h && a !== Jf && (b = a.relatedTarget || a.fromElement) && (hn(b) || b[Ru]))
            break t;
          (d || h) && (b = f.window === f ? f : (h = f.ownerDocument) ? h.defaultView || h.parentWindow : window, d ? (h = a.relatedTarget || a.toElement, d = s, h = h ? hn(h) : null, h !== null && (U = $i(h), T = h.tag, h !== U || T !== 5 && T !== 27 && T !== 6) && (h = null)) : (d = null, h = s), d !== h && (T = Kh, y = "onMouseLeave", m = "onMouseEnter", r = "mouse", (t === "pointerout" || t === "pointerover") && (T = Wh, y = "onPointerLeave", m = "onPointerEnter", r = "pointer"), U = d == null ? b : pi(d), v = h == null ? b : pi(h), b = new T(
            y,
            r + "leave",
            d,
            a,
            f
          ), b.target = U, b.relatedTarget = v, y = null, hn(f) === s && (T = new T(
            m,
            r + "enter",
            h,
            a,
            f
          ), T.target = v, T.relatedTarget = U, y = T), U = y, T = d && h ? xf(
            d,
            h,
            LN
          ) : null, d !== null && $p(
            p,
            b,
            d,
            T,
            !1
          ), h !== null && U !== null && $p(
            p,
            U,
            h,
            T,
            !0
          )));
        }
        t: {
          if (d = s ? pi(s) : window, h = d.nodeName && d.nodeName.toLowerCase(), h === "select" || h === "input" && d.type === "file")
            var k = tp;
          else if (Ph(d))
            if (Wv)
              k = VS;
            else {
              k = QS;
              var H = GS;
            }
          else
            h = d.nodeName, !h || h.toLowerCase() !== "input" || d.type !== "checkbox" && d.type !== "radio" ? s && Ir(s.elementType) && (k = tp) : k = XS;
          if (k && (k = k(t, s))) {
            Jv(
              p,
              k,
              a,
              f
            );
            break t;
          }
          H && H(t, d, s);
        }
        switch (H = s ? pi(s) : window, t) {
          case "focusin":
            (Ph(H) || H.contentEditable === "true") && (nu = H, If = s, Si = null);
            break;
          case "focusout":
            Si = If = nu = null;
            break;
          case "mousedown":
            Pf = !0;
            break;
          case "contextmenu":
          case "mouseup":
          case "dragend":
            Pf = !1, np(p, a, f);
            break;
          case "selectionchange":
            if ($S) break;
          case "keydown":
          case "keyup":
            np(p, a, f);
        }
        var B;
        if (ad)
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
          lu ? $v(t, a) && (A = "onCompositionEnd") : t === "keydown" && a.keyCode === 229 && (A = "onCompositionStart");
        A && (Zv && a.locale !== "ko" && (lu || A !== "onCompositionStart" ? A === "onCompositionEnd" && lu && (B = Vv()) : (kl = f, td = "value" in kl ? kl.value : kl.textContent, lu = !0)), H = Xc(s, A), 0 < H.length && (A = new Jh(
          A,
          t,
          null,
          a,
          f
        ), p.push({ event: A, listeners: H }), B ? A.data = B : (B = Kv(a), B !== null && (A.data = B)))), (B = xS ? qS(t, a) : LS(t, a)) && (A = Xc(s, "onBeforeInput"), 0 < A.length && (H = new Jh(
          "onBeforeInput",
          "beforeinput",
          null,
          a,
          f
        ), p.push({
          event: H,
          listeners: A
        }), H.data = B)), xN(
          p,
          t,
          s,
          a,
          f
        );
      }
      Xy(p, e);
    });
  }
  function Yi(t, e, a) {
    return {
      instance: t,
      listener: e,
      currentTarget: a
    };
  }
  function Xc(t, e) {
    for (var a = e + "Capture", l = []; t !== null; ) {
      var n = t, u = n.stateNode;
      if (n = n.tag, n !== 5 && n !== 26 && n !== 27 || u === null || (n = Mi(t, a), n != null && l.unshift(
        Yi(t, n, u)
      ), n = Mi(t, e), n != null && l.push(
        Yi(t, n, u)
      )), t.tag === 3) return l;
      t = t.return;
    }
    return [];
  }
  function LN(t) {
    if (t === null) return null;
    do
      t = t.return;
    while (t && t.tag !== 5 && t.tag !== 27);
    return t || null;
  }
  function $p(t, e, a, l, n) {
    for (var u = e._reactName, i = []; a !== null && a !== l; ) {
      var o = a, c = o.alternate, s = o.stateNode;
      if (o = o.tag, c !== null && c === l) break;
      o !== 5 && o !== 26 && o !== 27 || s === null || (c = s, n ? (s = Mi(a, u), s != null && i.unshift(
        Yi(a, s, c)
      )) : n || (s = Mi(a, u), s != null && i.push(
        Yi(a, s, c)
      ))), a = a.return;
    }
    i.length !== 0 && t.push({ event: e, listeners: i });
  }
  var jN = /\r\n?/g, YN = /\u0000|\uFFFD/g;
  function Kp(t) {
    return (typeof t == "string" ? t : "" + t).replace(jN, `
`).replace(YN, "");
  }
  function Zy(t, e) {
    return e = Kp(e), Kp(t) === e;
  }
  function dt(t, e, a, l, n, u) {
    switch (a) {
      case "children":
        if (typeof l == "string")
          e === "body" || e === "textarea" && l === "" || Tu(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          e !== "body" && Tu(t, "" + l);
        else return;
        break;
      case "className":
        Ho(t, "class", l);
        break;
      case "tabIndex":
        Ho(t, "tabindex", l);
        break;
      case "dir":
      case "role":
      case "viewBox":
      case "width":
      case "height":
        Ho(t, a, l);
        break;
      case "style":
        Qv(t, l, u);
        return;
      case "data":
        if (e !== "object") {
          Ho(t, "data", l);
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
        l = tc(l), t.setAttribute(a, l);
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
        l = tc(l), t.setAttribute(a, l);
        break;
      case "onClick":
        l != null && (t.onclick = ka);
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
        a = tc(l), t.setAttributeNS(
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
        F("beforetoggle", t), F("toggle", t), Po(t, "popover", l);
        break;
      case "xlinkActuate":
        Va(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:actuate",
          l
        );
        break;
      case "xlinkArcrole":
        Va(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:arcrole",
          l
        );
        break;
      case "xlinkRole":
        Va(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:role",
          l
        );
        break;
      case "xlinkShow":
        Va(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:show",
          l
        );
        break;
      case "xlinkTitle":
        Va(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:title",
          l
        );
        break;
      case "xlinkType":
        Va(
          t,
          "http://www.w3.org/1999/xlink",
          "xlink:type",
          l
        );
        break;
      case "xmlBase":
        Va(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:base",
          l
        );
        break;
      case "xmlLang":
        Va(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:lang",
          l
        );
        break;
      case "xmlSpace":
        Va(
          t,
          "http://www.w3.org/XML/1998/namespace",
          "xml:space",
          l
        );
        break;
      case "is":
        Po(t, "is", l);
        break;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!(2 < a.length) || a[0] !== "o" && a[0] !== "O" || a[1] !== "n" && a[1] !== "N")
          a = cS.get(a) || a, Po(t, a, l);
        else return;
    }
    nt = !0;
  }
  function Hr(t, e, a, l, n, u) {
    switch (a) {
      case "style":
        Qv(t, l, u);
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
        if (typeof l == "string") Tu(t, l);
        else if (typeof l == "number" || typeof l == "bigint")
          Tu(t, "" + l);
        else return;
        break;
      case "onScroll":
        l != null && F("scroll", t);
        return;
      case "onScrollEnd":
        l != null && F("scrollend", t);
        return;
      case "onClick":
        l != null && (t.onclick = ka);
        return;
      case "suppressContentEditableWarning":
      case "suppressHydrationWarning":
      case "ref":
        return;
      case "innerText":
      case "textContent":
        return;
      default:
        if (!xv.hasOwnProperty(a))
          t: {
            if (a[0] === "o" && a[1] === "n" && (n = a.endsWith("Capture"), u = a.slice(2, n ? a.length - 7 : void 0), e = t[Ce] || null, e = e != null ? e[a] : null, typeof e == "function" && t.removeEventListener(u, e, n), typeof l == "function")) {
              typeof e != "function" && e !== null && (a in t ? t[a] = null : t.hasAttribute(a) && t.removeAttribute(a)), t.addEventListener(u, l, n);
              break t;
            }
            nt = !0, a in t ? t[a] = l : l === !0 ? t.setAttribute(a, "") : Po(t, a, l);
          }
        return;
    }
    nt = !0;
  }
  function ee(t, e, a) {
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
        jv(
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
        e = u, a = i, t.multiple = !!l, e != null ? du(t, !!l, e, !1) : a != null && du(t, !!l, a, !0);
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
        Gv(t, l, n, u);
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
        for (l = 0; l < ji.length; l++)
          F(ji[l], t);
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
        if (Ir(e)) {
          for (f in a)
            a.hasOwnProperty(f) && (l = a[f], l !== void 0 && Hr(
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
  var GN = {};
  function QN(t, e, a, l) {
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
        Kf(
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
        e = o, a = i, l = h, d != null ? du(t, !!a, d, !1) : !!l != !!a && (e != null ? du(t, !!a, e, !0) : du(t, !!a, a ? [] : "", !1));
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
        Yv(t, d, h);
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
        if (Ir(e)) {
          for (var U in a)
            d = a[U], a.hasOwnProperty(U) && d !== void 0 && !l.hasOwnProperty(U) && Hr(
              t,
              e,
              U,
              void 0,
              l,
              d
            );
          for (f in l)
            d = l[f], h = a[f], !l.hasOwnProperty(f) || d === h || d === void 0 && h === void 0 || Hr(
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
  function Jp(t) {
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
  function XN() {
    if (typeof performance.getEntriesByType == "function") {
      for (var t = 0, e = 0, a = performance.getEntriesByType("resource"), l = 0; l < a.length; l++) {
        var n = a[l], u = n.transferSize, i = n.initiatorType, o = n.duration;
        if (u && o && Jp(i)) {
          for (i = 0, o = n.responseEnd, l += 1; l < a.length; l++) {
            var c = a[l], s = c.startTime;
            if (s > o) break;
            var f = c.transferSize, p = c.initiatorType;
            f && Jp(p) && (c = c.responseEnd, i += f * (c < o ? 1 : (o - s) / (c - s)));
          }
          if (--l, e += 8 * (u + i) / (n.duration / 1e3), t++, 10 < t) break;
        }
      }
      if (0 < t) return e / t / 1e6;
    }
    return navigator.connection && (t = navigator.connection.downlink, typeof t == "number") ? t : 5;
  }
  var xr = null, qr = null;
  function Gi(t) {
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  function Wp(t) {
    switch (t) {
      case "http://www.w3.org/2000/svg":
        return 1;
      case "http://www.w3.org/1998/Math/MathML":
        return 2;
      default:
        return 0;
    }
  }
  function $y(t, e) {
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
  function Ky(t, e, a, l) {
    return a = Gi(
      a
    ).createElement(t), a[Ft] = l, a[Ce] = e, ee(a, t, e), Kt(a), a;
  }
  function Lr(t, e) {
    return t === "textarea" || t === "noscript" || typeof e.children == "string" || typeof e.children == "number" || typeof e.children == "bigint" || typeof e.dangerouslySetInnerHTML == "object" && e.dangerouslySetInnerHTML !== null && e.dangerouslySetInnerHTML.__html != null;
  }
  var Bf = null;
  function VN() {
    var t = window.event;
    return t && t.type === "popstate" ? t === Bf ? !1 : (Bf = t, !0) : (Bf = null, !1);
  }
  var qd = typeof setTimeout == "function" ? setTimeout : void 0, ZN = typeof clearTimeout == "function" ? clearTimeout : void 0, Fp = typeof Promise == "function" ? Promise : void 0, Ip = typeof requestAnimationFrame == "function" ? requestAnimationFrame : qd, $N = typeof queueMicrotask == "function" ? queueMicrotask : typeof Fp < "u" ? function(t) {
    return Fp.resolve(null).then(t).catch(KN);
  } : qd;
  function KN(t) {
    setTimeout(function() {
      throw t;
    });
  }
  function Kl(t) {
    return t === "head";
  }
  function Pp(t, e) {
    var a = e, l = 0;
    do {
      var n = a.nextSibling;
      if (t.removeChild(a), n && n.nodeType === 8)
        if (a = n.data, a === "/$" || a === "/&") {
          if (l === 0) {
            t.removeChild(n), Bu(e);
            return;
          }
          l--;
        } else if (a === "$" || a === "$?" || a === "$~" || a === "$!" || a === "&")
          l++;
        else if (a === "html")
          Uf(
            t.ownerDocument.documentElement
          );
        else if (a === "head") {
          a = t.ownerDocument.head, Uf(a);
          for (var u = a.firstChild; u; ) {
            var i = u.nextSibling, o = u.nodeName;
            u[Fi] || o === "SCRIPT" || o === "STYLE" || o === "LINK" && u.rel.toLowerCase() === "stylesheet" || a.removeChild(u), u = i;
          }
        } else
          a === "body" && Uf(t.ownerDocument.body);
      a = n;
    } while (a);
    Bu(e);
  }
  function tv(t, e) {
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
  function Jy(t, e, a) {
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
  function Wy(t, e) {
    t = t.style, e = e.style;
    var a = e != null ? e.hasOwnProperty("viewTransitionName") ? e.viewTransitionName : e.hasOwnProperty("view-transition-name") ? e["view-transition-name"] : null : null;
    t.viewTransitionName = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), a = e != null ? e.hasOwnProperty("viewTransitionClass") ? e.viewTransitionClass : e.hasOwnProperty("view-transition-class") ? e["view-transition-class"] : null : null, t.viewTransitionClass = a == null || typeof a == "boolean" ? "" : ("" + a).trim(), t.display === "inline-block" && (e == null ? t.display = t.margin = "" : (a = e.display, t.display = a == null || typeof a == "boolean" ? "" : a, a = e.margin, a != null ? t.margin = a : (a = e.hasOwnProperty("marginTop") ? e.marginTop : e["margin-top"], t.marginTop = a == null || typeof a == "boolean" ? "" : a, e = e.hasOwnProperty("marginBottom") ? e.marginBottom : e["margin-bottom"], t.marginBottom = e == null || typeof e == "boolean" ? "" : e)));
  }
  function Fy(t, e, a) {
    return a = a.ownerDocument.defaultView, {
      rect: t,
      abs: e.position === "absolute" || e.position === "fixed",
      clip: e.clipPath !== "none" || e.overflow !== "visible" || e.filter !== "none" || e.mask !== "none" || e.mask !== "none" || e.borderRadius !== "0px",
      view: 0 <= t.bottom && 0 <= t.right && t.top <= a.innerHeight && t.left <= a.innerWidth
    };
  }
  function jr(t) {
    var e = t.getBoundingClientRect(), a = getComputedStyle(t);
    return Fy(e, a, t);
  }
  function JN(t) {
    var e = t.getBoundingClientRect();
    e = new DOMRect(
      e.x + 2e4,
      e.y + 2e4,
      e.width,
      e.height
    );
    var a = getComputedStyle(t);
    return Fy(e, a, t);
  }
  function WN(t) {
    return t.documentElement.clientHeight;
  }
  function FN(t) {
    this.addEventListener("load", t), this.addEventListener("error", t);
  }
  function IN(t, e, a, l, n, u, i, o, c) {
    var s = e.nodeType === 9 ? e : e.ownerDocument;
    try {
      var f = s.startViewTransition({
        update: function() {
          var d = s.defaultView, h = d.navigation && d.navigation.transition, b = s.fonts.status;
          l();
          var T = [];
          if (b === "loaded" && (WN(s), s.fonts.status === "loading" && T.push(s.fonts.ready)), b = T.length, t !== null)
            for (var U = t.suspenseyImages, m = 0, r = 0; r < U.length; r++) {
              var v = U[r];
              if (!v.complete) {
                var y = v.getBoundingClientRect();
                if (0 < y.bottom && 0 < y.right && y.top < d.innerHeight && y.left < d.innerWidth) {
                  if (m += s0(v), m > pc) {
                    T.length = b;
                    break;
                  }
                  v = new Promise(
                    FN.bind(v)
                  ), T.push(v);
                }
              }
            }
          if (0 < T.length)
            return d = Promise.race([
              Promise.all(T),
              new Promise(function(k) {
                return setTimeout(k, 500);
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
            var b = d[h], T = b.effect, U = T.pseudoElement;
            if (U != null && U.startsWith("::view-transition")) {
              p.push(b), b = T.getKeyframes();
              for (var m = U = void 0, r = !0, v = 0; v < b.length; v++) {
                var y = b[v], k = y.width;
                if (U === void 0) U = k;
                else if (U !== k) {
                  r = !1;
                  break;
                }
                if (k = y.height, m === void 0) m = k;
                else if (m !== k) {
                  r = !1;
                  break;
                }
                delete y.width, delete y.height, y.transform === "none" && delete y.transform;
              }
              r && U !== void 0 && m !== void 0 && (T.setKeyframes(b), r = getComputedStyle(
                T.target,
                T.pseudoElement
              ), r.width !== U || r.height !== m) && (r = b[0], r.width = U, r.height = m, r = b[b.length - 1], r.width = U, r.height = m, T.setKeyframes(b));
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
  function pn(t, e) {
    this._scope = document.documentElement, this._selector = "::view-transition-" + t + "(" + e + ")";
  }
  pn.prototype.animate = function(t, e) {
    return e = typeof e == "number" ? { duration: e } : vt({}, e), e.pseudoElement = this._selector, this._scope.animate(t, e);
  };
  pn.prototype.getAnimations = function() {
    for (var t = this._scope, e = this._selector, a = t.getAnimations({ subtree: !0 }), l = [], n = 0; n < a.length; n++) {
      var u = a[n].effect;
      u !== null && u.target === t && u.pseudoElement === e && l.push(a[n]);
    }
    return l;
  };
  pn.prototype.getComputedStyle = function() {
    return getComputedStyle(this._scope, this._selector);
  };
  function Iy(t) {
    return {
      name: t,
      group: new pn("group", t),
      imagePair: new pn("image-pair", t),
      old: new pn("old", t),
      new: new pn("new", t)
    };
  }
  function Ge(t) {
    this._fragmentFiber = t, this._observers = this._eventListeners = null;
  }
  Ge.prototype.addEventListener = function(t, e, a) {
    var l = null, n = null;
    if (!(a != null && typeof a != "boolean" && (l = a.signal || null, l !== null && l.aborted))) {
      this._eventListeners === null && (this._eventListeners = []);
      var u = this._eventListeners;
      if (Py(u, t, e, a) === -1) {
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
        ), l.addEventListener("abort", n, { once: !0 }), n = l.removeEventListener.bind(l, "abort", n)), l = _u(a), u.push({
          type: t,
          listener: e,
          optionsOrUseCapture: a,
          attachedListener: o,
          cleanup: n
        }), ke(
          this._fragmentFiber.child,
          !1,
          PN,
          t,
          o,
          l
        );
      }
      this._eventListeners = u;
    }
  };
  function PN(t, e, a, l) {
    return Gt(t).addEventListener(
      e,
      a,
      l
    ), !1;
  }
  Ge.prototype.removeEventListener = function(t, e, a) {
    var l = this._eventListeners;
    if (l !== null && (e = Py(
      l,
      t,
      e,
      a
    ), e !== -1)) {
      var n = l[e];
      a = n.attachedListener;
      var u = n.cleanup;
      n = _u(n.optionsOrUseCapture), ke(
        this._fragmentFiber.child,
        !1,
        tw,
        t,
        a,
        n
      ), l.splice(e, 1), u !== null && u();
    }
  };
  function tw(t, e, a, l) {
    return Gt(t).removeEventListener(
      e,
      a,
      l
    ), !1;
  }
  function _u(t) {
    return t != null && typeof t != "boolean" && (t.once === !0 || t.signal instanceof AbortSignal) ? { capture: t.capture, passive: t.passive } : t;
  }
  function ev(t) {
    return t == null ? "c=0" : typeof t == "boolean" ? "c=" + (t ? "1" : "0") : "c=" + (t.capture ? "1" : "0");
  }
  function Py(t, e, a, l) {
    if (t.length === 0) return -1;
    l = ev(l);
    for (var n = 0; n < t.length; n++) {
      var u = t[n];
      if (u.type === e && u.listener === a && ev(u.optionsOrUseCapture) === l)
        return n;
    }
    return -1;
  }
  Ge.prototype.dispatchEvent = function(t) {
    var e = _n(
      this._fragmentFiber
    );
    if (e === null) return !0;
    e = Gt(e);
    var a = this._eventListeners;
    if (a !== null && 0 < a.length || !t.bubbles) {
      var l = e.nodeType === 9 ? e.createComment("") : document.createTextNode("");
      if (a)
        for (var n = 0; n < a.length; n++) {
          var u = a[n];
          l.addEventListener(
            u.type,
            u.attachedListener,
            _u(u.optionsOrUseCapture)
          );
        }
      if (e.appendChild(l), t = l.dispatchEvent(t), a)
        for (n = 0; n < a.length; n++)
          u = a[n], l.removeEventListener(
            u.type,
            u.attachedListener,
            _u(u.optionsOrUseCapture)
          );
      return e.removeChild(l), t;
    }
    return e.dispatchEvent(t);
  };
  Ge.prototype.focus = function(t) {
    ke(
      this._fragmentFiber.child,
      !0,
      t0,
      t,
      void 0,
      void 0
    );
  };
  function t0(t, e) {
    return t.tag === 6 ? !1 : (t = Gt(t), dw(t, e));
  }
  Ge.prototype.focusLast = function(t) {
    var e = [];
    ke(
      this._fragmentFiber.child,
      !0,
      Ld,
      e,
      void 0,
      void 0
    );
    for (var a = e.length - 1; 0 <= a && !t0(e[a], t); a--) ;
  };
  function Ld(t, e) {
    return e.push(t), !1;
  }
  Ge.prototype.blur = function() {
    var t = _n(
      this._fragmentFiber
    );
    t !== null && (t = Gt(t), t = Gi(t).activeElement, t !== null && ke(
      this._fragmentFiber.child,
      !1,
      ew,
      t,
      void 0,
      void 0
    ));
  };
  function ew(t, e) {
    return t.tag === 6 ? !1 : (t = Gt(t), t === e || t.contains(e) ? (e.blur(), !0) : !1);
  }
  Ge.prototype.observeUsing = function(t) {
    this._observers === null && (this._observers = /* @__PURE__ */ new Set()), this._observers.add(t), ke(
      this._fragmentFiber.child,
      !1,
      aw,
      t,
      void 0,
      void 0
    );
  };
  function aw(t, e) {
    return t.tag === 6 || (t = Gt(t), e.observe(t)), !1;
  }
  Ge.prototype.unobserveUsing = function(t) {
    var e = this._observers;
    if (e !== null && e.has(t)) {
      e.delete(t), ke(
        this._fragmentFiber.child,
        !1,
        lw,
        t,
        void 0,
        void 0
      );
      for (var a = e = 0; a < fa.length; a++) {
        var l = fa[a];
        l.fragmentInstance === this && l.observer === t ? t.unobserve(l.instance) : fa[e++] = l;
      }
      fa.length = e;
    }
  };
  function lw(t, e) {
    return t.tag === 6 || (t = Gt(t), e.unobserve(t)), !1;
  }
  var fa = [], Rf = !1;
  function nw(t, e, a) {
    fa.push({
      fragmentInstance: t,
      observer: e,
      instance: a
    }), Rf || (Rf = !0, mw(function() {
      Rf = !1;
      var l = fa;
      fa = [];
      for (var n = 0; n < l.length; n++) {
        var u = l[n];
        u.observer.unobserve(u.instance);
      }
    }));
  }
  Ge.prototype.getClientRects = function() {
    var t = [];
    return ke(
      this._fragmentFiber.child,
      !1,
      uw,
      t,
      void 0,
      void 0
    ), t;
  };
  function uw(t, e) {
    if (t.tag === 6) {
      t = t.stateNode;
      var a = t.ownerDocument.createRange();
      a.selectNodeContents(t), e.push.apply(e, a.getClientRects());
    } else
      t = Gt(t), e.push.apply(e, t.getClientRects());
    return !1;
  }
  Ge.prototype.getRootNode = function(t) {
    var e = _n(
      this._fragmentFiber
    );
    return e === null ? this : Gt(e).getRootNode(t);
  };
  Ge.prototype.compareDocumentPosition = function(t) {
    var e = _n(
      this._fragmentFiber
    );
    if (e === null) return Node.DOCUMENT_POSITION_DISCONNECTED;
    var a = [];
    ke(
      this._fragmentFiber.child,
      !1,
      Ld,
      a,
      void 0,
      void 0
    );
    var l = Gt(e);
    if (a.length === 0) {
      if (a = l, Rh(this._fragmentFiber)) {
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
      return a === t ? n = Node.DOCUMENT_POSITION_CONTAINS : l & Node.DOCUMENT_POSITION_CONTAINED_BY && (a = wv(e)[1], a === null ? n = Node.DOCUMENT_POSITION_PRECEDING : (t = Gt(a).compareDocumentPosition(
        t
      ), n = t === 0 || t & Node.DOCUMENT_POSITION_FOLLOWING ? Node.DOCUMENT_POSITION_FOLLOWING : Node.DOCUMENT_POSITION_PRECEDING)), n |= Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
    }
    e = Gt(a[0]), n = Gt(a[a.length - 1]);
    var u = Rh(this._fragmentFiber) ? e.parentElement : l;
    if (u == null)
      return Node.DOCUMENT_POSITION_DISCONNECTED;
    l = u.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_CONTAINED_BY, u = u.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_CONTAINED_BY;
    var i = e.compareDocumentPosition(t), o = n.compareDocumentPosition(t), c = i & Node.DOCUMENT_POSITION_CONTAINED_BY || o & Node.DOCUMENT_POSITION_CONTAINED_BY;
    return o = l && u && i & Node.DOCUMENT_POSITION_FOLLOWING && o & Node.DOCUMENT_POSITION_PRECEDING, e = l && e === t || u && n === t || c || o ? Node.DOCUMENT_POSITION_CONTAINED_BY : !l && e === t || !u && n === t ? Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC : i, e & Node.DOCUMENT_POSITION_DISCONNECTED || e & Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC || iw(
      e,
      this._fragmentFiber,
      a[0],
      a[a.length - 1],
      t
    ) ? e : Node.DOCUMENT_POSITION_IMPLEMENTATION_SPECIFIC;
  };
  function iw(t, e, a, l, n) {
    var u = hn(n);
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
        for (u = e, e = _n(e); u !== null; ) {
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
    return t & Node.DOCUMENT_POSITION_PRECEDING ? ((e = !!u) && !(e = u === a) && (e = xf(
      a,
      u,
      Uh
    ), e === null ? e = !1 : (ke(
      e,
      !0,
      Hb,
      u,
      a
    ), u = Pn, Pn = null, e = u !== null)), e) : t & Node.DOCUMENT_POSITION_FOLLOWING ? ((e = !!u) && !(e = u === l) && (e = xf(
      l,
      u,
      Uh
    ), e === null ? e = !1 : (ke(
      e,
      !0,
      xb,
      u,
      l
    ), u = Pn, Hf = Pn = null, e = u !== null)), e) : !1;
  }
  function av(t, e) {
    var a = t.ownerDocument.createRange();
    a.selectNodeContents(t), t = a.getBoundingClientRect(), window.scrollTo(
      window.scrollX + t.left,
      e ? window.scrollY + t.top : window.scrollY + t.bottom - window.innerHeight
    );
  }
  Ge.prototype.scrollIntoView = function(t) {
    if (typeof t == "object") throw Error(N(566));
    var e = [];
    ke(
      this._fragmentFiber.child,
      !1,
      Ld,
      e,
      void 0,
      void 0
    );
    var a = t !== !1;
    if (e.length === 0) {
      var l = wv(
        this._fragmentFiber
      );
      if (l = a ? l[1] || l[0] || _n(this._fragmentFiber) : l[0] || l[1], l === null) return;
      if (l.tag === 6) {
        t = Gt(l), av(t, a);
        return;
      }
      if (l = Gt(l), l.nodeType !== 9) {
        if (l.nodeType === 11) {
          a = "host" in l ? l.host : null, a !== null && a.scrollIntoView(t);
          return;
        }
        l.scrollIntoView(t);
      }
    }
    for (l = a ? e.length - 1 : 0; l !== (a ? -1 : e.length); ) {
      var n = e[l];
      n.tag === 6 ? (n = Gt(n), av(n, a)) : Gt(n).scrollIntoView(t), l += a ? -1 : 1;
    }
  };
  function ow(t, e) {
    return t = Gt(t), e0(t, e), !1;
  }
  function e0(t, e) {
    t.reactFragments == null && (t.reactFragments = /* @__PURE__ */ new Set()), t.reactFragments.add(e);
  }
  function a0(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.addEventListener(
          n.type,
          n.attachedListener,
          _u(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      for (var i = 0, o = 0; o < fa.length; o++) {
        var c = fa[o];
        (c.fragmentInstance !== e || c.observer !== u || c.instance !== t) && (fa[i++] = c);
      }
      fa.length = i, u.observe(t);
    }), e0(t, e));
  }
  function cw(t, e) {
    var a = e._eventListeners;
    if (a !== null)
      for (var l = 0; l < a.length; l++) {
        var n = a[l];
        t.removeEventListener(
          n.type,
          n.attachedListener,
          _u(n.optionsOrUseCapture)
        );
      }
    t.nodeType !== 3 && (a = e._observers, a !== null && a.forEach(function(u) {
      typeof u.rootMargin == "string" ? nw(
        e,
        u,
        t
      ) : u.unobserve(t);
    }), t.reactFragments != null && t.reactFragments.delete(e));
  }
  function Yr(t) {
    var e = t.firstChild;
    for (e && e.nodeType === 10 && (e = e.nextSibling); e; ) {
      var a = e;
      switch (e = e.nextSibling, a.nodeName) {
        case "HTML":
        case "HEAD":
        case "BODY":
          Yr(a), Kc(a);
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
  function sw(t, e, a, l) {
    for (; t.nodeType === 1; ) {
      var n = a;
      if (t.nodeName.toLowerCase() !== e.toLowerCase()) {
        if (!l && (t.nodeName !== "INPUT" || t.type !== "hidden"))
          break;
      } else if (l) {
        if (!t[Fi])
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
      if (t = ta(t.nextSibling), t === null) break;
    }
    return null;
  }
  function fw(t, e, a) {
    if (e === "") return null;
    for (; t.nodeType !== 3; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !a || (t = ta(t.nextSibling), t === null)) return null;
    return t;
  }
  function l0(t, e) {
    for (; t.nodeType !== 8; )
      if ((t.nodeType !== 1 || t.nodeName !== "INPUT" || t.type !== "hidden") && !e || (t = ta(t.nextSibling), t === null)) return null;
    return t;
  }
  function Gr(t) {
    return t.data === "$?" || t.data === "$~";
  }
  function jd(t) {
    return t.data === "$!" || t.data === "$?" && t.ownerDocument.readyState !== "loading";
  }
  function rw(t, e) {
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
  function ta(t) {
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
  var Qr = null;
  function lv(t) {
    t = t.nextSibling;
    for (var e = 0; t; ) {
      if (t.nodeType === 8) {
        var a = t.data;
        if (a === "/$" || a === "/&") {
          if (e === 0)
            return ta(t.nextSibling);
          e--;
        } else
          a !== "$" && a !== "$!" && a !== "$?" && a !== "$~" && a !== "&" || e++;
      }
      t = t.nextSibling;
    }
    return null;
  }
  function nv(t) {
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
  function dw(t, e) {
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
  function mw(t) {
    Ip(function() {
      Ip(function(e) {
        return t(e);
      });
    });
  }
  function n0(t, e, a) {
    switch (e = Gi(a), t) {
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
  function u0(t, e, a) {
    for (var l in a) {
      var n = a[l];
      a.hasOwnProperty(l) && n != null && dt(t, e, l, null, GN, n);
    }
    a.dangerouslySetInnerHTML != null && (t.textContent = ""), t.onclick === ka && (t.onclick = null), Kc(t);
  }
  function Uf(t) {
    for (var e = t.attributes; e.length; )
      t.removeAttributeNode(e[0]);
    Kc(t);
  }
  var ea = /* @__PURE__ */ new Map(), uv = /* @__PURE__ */ new Set();
  function Qi(t) {
    if (typeof t.getRootNode == "function") {
      var e = t.getRootNode();
      if (e.nodeType === 9 || e.nodeType === 11) return e;
    }
    return t.nodeType === 9 ? t : t.ownerDocument;
  }
  var ul = it.d;
  it.d = {
    f: hw,
    r: pw,
    D: vw,
    C: gw,
    L: yw,
    m: bw,
    X: Nw,
    S: Sw,
    M: ww
  };
  function hw() {
    var t = ul.f(), e = cs();
    return t || e;
  }
  function pw(t) {
    var e = Uu(t);
    e !== null && e.tag === 5 && e.type === "form" ? Qg(e) : ul.r(t);
  }
  var Lu = typeof document > "u" ? null : document;
  function i0(t, e, a) {
    var l = Lu;
    if (l && typeof e == "string" && e) {
      var n = Fe(e);
      n = 'link[rel="' + t + '"][href="' + n + '"]', typeof a == "string" && (n += '[crossorigin="' + a + '"]'), uv.has(n) || (uv.add(n), t = { rel: t, crossOrigin: a, href: e }, l.querySelector(n) === null && (e = l.createElement("link"), ee(e, "link", t), Kt(e), l.head.appendChild(e)));
    }
  }
  function vw(t) {
    ul.D(t), i0("dns-prefetch", t, null);
  }
  function gw(t, e) {
    ul.C(t, e), i0("preconnect", t, e);
  }
  function yw(t, e, a) {
    ul.L(t, e, a);
    var l = Lu;
    if (l && t && e) {
      var n = 'link[rel="preload"][as="' + Fe(e) + '"]';
      e === "image" && a && a.imageSrcSet ? (n += '[imagesrcset="' + Fe(
        a.imageSrcSet
      ) + '"]', typeof a.imageSizes == "string" && (n += '[imagesizes="' + Fe(
        a.imageSizes
      ) + '"]')) : n += '[href="' + Fe(t) + '"]';
      var u = n;
      switch (e) {
        case "style":
          u = Au(t);
          break;
        case "script":
          u = ju(t);
      }
      if (!(ea.has(u) || (t = vt(
        {
          rel: "preload",
          href: e === "image" && a && a.imageSrcSet ? void 0 : t,
          as: e
        },
        a
      ), ea.set(u, t), l.querySelector(n) !== null || e === "style" && l.querySelector(lo(u)) || e === "script" && l.querySelector(no(u))))) {
        var i = l.createElement("link");
        ee(i, "link", t), e === "style" && (i[wc] = !0, i.onload = i.onerror = function() {
          Uv(i);
        }), Kt(i), l.head.appendChild(i);
      }
    }
  }
  function bw(t, e) {
    ul.m(t, e);
    var a = Lu;
    if (a && t) {
      var l = e && typeof e.as == "string" ? e.as : "script", n = 'link[rel="modulepreload"][as="' + Fe(l) + '"][href="' + Fe(t) + '"]', u = n;
      switch (l) {
        case "audioworklet":
        case "paintworklet":
        case "serviceworker":
        case "sharedworker":
        case "worker":
        case "script":
          u = ju(t);
      }
      if (!ea.has(u) && (t = vt({ rel: "modulepreload", href: t }, e), ea.set(u, t), a.querySelector(n) === null)) {
        switch (l) {
          case "audioworklet":
          case "paintworklet":
          case "serviceworker":
          case "sharedworker":
          case "worker":
          case "script":
            if (a.querySelector(no(u)))
              return;
        }
        l = a.createElement("link"), ee(l, "link", t), Kt(l), a.head.appendChild(l);
      }
    }
  }
  function Sw(t, e, a) {
    ul.S(t, e, a);
    var l = Lu;
    if (l && t) {
      var n = ru(l).hoistableStyles, u = Au(t);
      e = e || "default";
      var i = n.get(u);
      if (!i) {
        var o = { loading: 0, preload: null };
        if (i = l.querySelector(
          lo(u)
        ))
          o.loading = 5;
        else {
          t = vt(
            { rel: "stylesheet", href: t, "data-precedence": e },
            a
          ), (a = ea.get(u)) && Yd(t, a);
          var c = i = l.createElement("link");
          Kt(c), ee(c, "link", t), c._p = new Promise(function(s, f) {
            c.onload = s, c.onerror = f;
          }), c.addEventListener("load", function() {
            o.loading |= 1;
          }), c.addEventListener("error", function() {
            o.loading |= 2;
          }), o.loading |= 4, mc(i, e, l);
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
  function Nw(t, e) {
    ul.X(t, e);
    var a = Lu;
    if (a && t) {
      var l = ru(a).hoistableScripts, n = ju(t), u = l.get(n);
      u || (u = a.querySelector(no(n)), u || (t = vt({ src: t, async: !0 }, e), (e = ea.get(n)) && Gd(t, e), u = a.createElement("script"), Kt(u), ee(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function ww(t, e) {
    ul.M(t, e);
    var a = Lu;
    if (a && t) {
      var l = ru(a).hoistableScripts, n = ju(t), u = l.get(n);
      u || (u = a.querySelector(no(n)), u || (t = vt({ src: t, async: !0, type: "module" }, e), (e = ea.get(n)) && Gd(t, e), u = a.createElement("script"), Kt(u), ee(u, "link", t), a.head.appendChild(u)), u = {
        type: "script",
        instance: u,
        count: 1,
        state: null
      }, l.set(n, u));
    }
  }
  function iv(t, e, a, l) {
    var n = (n = Ml.current) ? Qi(n) : null;
    if (!n) throw Error(N(446));
    switch (t) {
      case "meta":
      case "title":
        return null;
      case "style":
        return typeof a.precedence == "string" && typeof a.href == "string" ? (a = Au(a.href), e = ru(
          n
        ).hoistableStyles, l = e.get(a), l || (l = {
          type: "style",
          instance: null,
          count: 0,
          state: null
        }, e.set(a, l)), l) : { type: "void", instance: null, count: 0, state: null };
      case "link":
        if (a.rel === "stylesheet" && typeof a.href == "string" && typeof a.precedence == "string") {
          t = Au(a.href);
          var u = ru(
            n
          ).hoistableStyles, i = u.get(t);
          if (i || (n = n.ownerDocument || n, i = {
            type: "stylesheet",
            instance: null,
            count: 0,
            state: { loading: 0, preload: null }
          }, u.set(t, i), (u = n.querySelector(
            lo(t)
          )) ? u._p || (i.instance = u, i.state.loading = 5) : (u = ea.get(t), u || (u = {
            rel: "preload",
            as: "style",
            href: a.href,
            crossOrigin: a.crossOrigin,
            integrity: a.integrity,
            media: a.media,
            hrefLang: a.hrefLang,
            referrerPolicy: a.referrerPolicy
          }, ea.set(t, u)), Tw(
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
        return e = a.async, a = a.src, typeof a == "string" && e && typeof e != "function" && typeof e != "symbol" ? (a = ju(a), e = ru(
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
  function Au(t) {
    return 'href="' + Fe(t) + '"';
  }
  function lo(t) {
    return 'link[rel="stylesheet"][' + t + "]";
  }
  function o0(t) {
    return vt({}, t, {
      "data-precedence": t.precedence,
      precedence: null
    });
  }
  function Tw(t, e, a, l) {
    if (e = t.querySelector(
      'link[rel="preload"][as="style"][' + e + "]"
    )) {
      if (e[wc] !== !0) {
        l.loading = 1;
        return;
      }
    } else
      e = t.createElement("link"), e[wc] = !0, e.onload = e.onerror = Uv.bind(null, e), ee(e, "link", a), Kt(e), t.head.appendChild(e);
    l.preload = e, e.addEventListener("load", function() {
      return l.loading |= 1;
    }), e.addEventListener("error", function() {
      return l.loading |= 2;
    });
  }
  function ju(t) {
    return '[src="' + Fe(t) + '"]';
  }
  function no(t) {
    return "script[async]" + t;
  }
  function ov(t, e, a) {
    if (e.count++, e.instance === null)
      switch (e.type) {
        case "style":
          var l = t.querySelector(
            'style[data-href~="' + Fe(a.href) + '"]'
          );
          if (l)
            return e.instance = l, Kt(l), l;
          var n = vt({}, a, {
            "data-href": a.href,
            "data-precedence": a.precedence,
            href: null,
            precedence: null
          });
          return l = (t.ownerDocument || t).createElement(
            "style"
          ), Kt(l), ee(l, "style", n), mc(l, a.precedence, t), e.instance = l;
        case "stylesheet":
          n = Au(a.href);
          var u = t.querySelector(
            lo(n)
          );
          if (u)
            return e.state.loading |= 4, e.instance = u, Kt(u), u;
          l = o0(a), (n = ea.get(n)) && Yd(l, n), u = (t.ownerDocument || t).createElement("link"), Kt(u);
          var i = u;
          return i._p = new Promise(function(o, c) {
            i.onload = o, i.onerror = c;
          }), ee(u, "link", l), e.state.loading |= 4, mc(u, a.precedence, t), e.instance = u;
        case "script":
          return u = ju(a.src), (n = t.querySelector(
            no(u)
          )) ? (e.instance = n, Kt(n), n) : (l = a, (n = ea.get(u)) && (l = vt({}, a), Gd(l, n)), t = t.ownerDocument || t, n = t.createElement("script"), Kt(n), ee(n, "link", l), t.head.appendChild(n), e.instance = n);
        case "void":
          return null;
        default:
          throw Error(N(443, e.type));
      }
    else
      e.type === "stylesheet" && (e.state.loading & 4) === 0 && (l = e.instance, e.state.loading |= 4, mc(l, a.precedence, t));
    return e.instance;
  }
  function mc(t, e, a) {
    for (var l = a.querySelectorAll(
      'link[rel="stylesheet"][data-precedence],style[data-precedence]'
    ), n = l.length ? l[l.length - 1] : null, u = n, i = 0; i < l.length; i++) {
      var o = l[i];
      if (o.dataset.precedence === e) u = o;
      else if (u !== n) break;
    }
    u ? u.parentNode.insertBefore(t, u.nextSibling) : (e = a.nodeType === 9 ? a.head : a, e.insertBefore(t, e.firstChild));
  }
  function Yd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.title == null && (t.title = e.title);
  }
  function Gd(t, e) {
    t.crossOrigin == null && (t.crossOrigin = e.crossOrigin), t.referrerPolicy == null && (t.referrerPolicy = e.referrerPolicy), t.integrity == null && (t.integrity = e.integrity);
  }
  var hc = null;
  function cv(t, e, a) {
    if (hc === null) {
      var l = /* @__PURE__ */ new Map(), n = hc = /* @__PURE__ */ new Map();
      n.set(a, l);
    } else
      n = hc, l = n.get(a), l || (l = /* @__PURE__ */ new Map(), n.set(a, l));
    if (l.has(t)) return l;
    for (l.set(t, null), a = a.getElementsByTagName(t), n = 0; n < a.length; n++) {
      var u = a[n];
      if (!(u[Fi] || u[Ft] || t === "link" && u.getAttribute("rel") === "stylesheet") && u.namespaceURI !== "http://www.w3.org/2000/svg") {
        var i = u.getAttribute(e) || "";
        i = t + i;
        var o = l.get(i);
        o ? o.push(u) : l.set(i, [u]);
      }
    }
    return l;
  }
  function Xr(t, e, a) {
    t = t.ownerDocument || t, t.head.insertBefore(
      a,
      e === "title" ? t.querySelector("head > title") : null
    );
  }
  function Ew(t, e, a) {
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
  function sv(t, e) {
    return t === "img" && e.src != null && e.src !== "" && e.onLoad == null && e.loading !== "lazy";
  }
  function c0(t) {
    return !(t.type === "stylesheet" && (t.state.loading & 3) === 0);
  }
  function s0(t) {
    return (t.width || 100) * (t.height || 100) * (typeof devicePixelRatio == "number" ? devicePixelRatio : 1) * 0.25;
  }
  function fv(t, e) {
    typeof e.decode == "function" && (t.imgCount++, e.complete || (t.imgBytes += s0(e), t.suspenseyImages.push(e)), t = kw.bind(t), e.decode().then(t, t));
  }
  function zw(t, e, a, l) {
    if (a.type === "stylesheet" && (typeof l.media != "string" || matchMedia(l.media).matches !== !1) && (a.state.loading & 4) === 0) {
      if (a.instance === null) {
        var n = Au(l.href), u = e.querySelector(
          lo(n)
        );
        if (u) {
          e = u._p, e !== null && typeof e == "object" && typeof e.then == "function" && (t.count++, t = Xi.bind(t), e.then(t, t)), a.state.loading |= 4, a.instance = u, Kt(u);
          return;
        }
        u = e.ownerDocument || e, l = o0(l), (n = ea.get(n)) && Yd(l, n), u = u.createElement("link"), Kt(u);
        var i = u;
        i._p = new Promise(function(o, c) {
          i.onload = o, i.onerror = c;
        }), ee(u, "link", l), a.instance = u;
      }
      t.stylesheets === null && (t.stylesheets = /* @__PURE__ */ new Map()), t.stylesheets.set(a, e), (e = a.state.preload) && (a.state.loading & 3) === 0 && (t.count++, a = Xi.bind(t), e.addEventListener("load", a), e.addEventListener("error", a));
    }
  }
  var pc = 0;
  function Ow(t, e) {
    return t.stylesheets && t.count === 0 && vc(t, t.stylesheets), 0 < t.count || 0 < t.imgCount ? function(a) {
      var l = setTimeout(function() {
        if (t.stylesheets && vc(t, t.stylesheets), t.unsuspend) {
          var u = t.unsuspend;
          t.unsuspend = null, u();
        }
      }, 6e4 + e);
      0 < t.imgBytes && pc === 0 && (pc = 62500 * XN());
      var n = setTimeout(
        function() {
          if (t.waitingForImages = !1, t.count === 0 && (t.stylesheets && vc(t, t.stylesheets), t.unsuspend)) {
            var u = t.unsuspend;
            t.unsuspend = null, u();
          }
        },
        (t.imgBytes > pc ? 50 : 800) + e
      );
      return t.unsuspend = a, function() {
        t.unsuspend = null, clearTimeout(l), clearTimeout(n);
      };
    } : null;
  }
  function f0(t) {
    if (t.count === 0 && (t.imgCount === 0 || !t.waitingForImages)) {
      if (t.stylesheets) vc(t, t.stylesheets);
      else if (t.unsuspend) {
        var e = t.unsuspend;
        t.unsuspend = null, e();
      }
    }
  }
  function Xi() {
    this.count--, f0(this);
  }
  function kw() {
    this.imgCount--, f0(this);
  }
  var Vc = null;
  function vc(t, e) {
    t.stylesheets = null, t.unsuspend !== null && (t.count++, Vc = /* @__PURE__ */ new Map(), e.forEach(Cw, t), Vc = null, Xi.call(t));
  }
  function Cw(t, e) {
    if (!(e.state.loading & 4)) {
      var a = Vc.get(t);
      if (a) var l = a.get(null);
      else {
        a = /* @__PURE__ */ new Map(), Vc.set(t, a);
        for (var n = t.querySelectorAll(
          "link[data-precedence],style[data-precedence]"
        ), u = 0; u < n.length; u++) {
          var i = n[u];
          (i.nodeName === "LINK" || i.getAttribute("media") !== "not all") && (a.set(i.dataset.precedence, i), l = i);
        }
        l && a.set(null, l);
      }
      n = e.instance, i = n.getAttribute("data-precedence"), u = a.get(i) || l, u === l && a.set(null, n), a.set(i, n), this.count++, l = Xi.bind(this), n.addEventListener("load", l), n.addEventListener("error", l), u ? u.parentNode.insertBefore(n, u.nextSibling) : (t = t.nodeType === 9 ? t.head : t, t.insertBefore(n, t.firstChild)), e.state.loading |= 4;
    }
  }
  var Du = {
    $$typeof: Oa,
    Provider: null,
    Consumer: null,
    _currentValue: vn,
    _currentValue2: vn,
    _threadCount: 0
  };
  function _w(t, e, a, l, n, u, i, o, c) {
    this.tag = 1, this.containerInfo = t, this.pingCache = this.current = this.pendingChildren = null, this.timeoutHandle = -1, this.callbackNode = this.next = this.pendingContext = this.context = this.cancelPendingCommit = null, this.callbackPriority = 0, this.expirationTimes = sf(-1), this.entangledLanes = this.shellSuspendCounter = this.errorRecoveryDisabledLanes = this.expiredLanes = this.warmLanes = this.pingedLanes = this.suspendedLanes = this.pendingLanes = 0, this.entanglements = sf(0), this.hiddenUpdates = sf(null), this.identifierPrefix = l, this.onUncaughtError = n, this.onCaughtError = u, this.onRecoverableError = i, this.pooledCache = null, this.pooledCacheLanes = 0, this.formState = c, this.transitionTypes = null, this.incompleteTransitions = /* @__PURE__ */ new Map();
  }
  function r0(t, e, a, l, n, u, i, o, c, s, f, p) {
    return t = new _w(
      t,
      e,
      a,
      i,
      c,
      s,
      f,
      p,
      o
    ), e = 1, u === !0 && (e |= 24), u = ze(3, null, null, e), t.current = u, u.stateNode = t, e = cd(), e.refCount++, t.pooledCache = e, e.refCount++, u.memoizedState = {
      element: l,
      isDehydrated: a,
      cache: e
    }, rd(u), t;
  }
  function d0(t) {
    return t ? (t = ou, t) : ou;
  }
  function m0(t, e, a, l, n, u) {
    n = d0(n), l.context === null ? l.context = n : l.pendingContext = n, l = Rl(e), l.payload = { element: a }, u = u === void 0 ? null : u, u !== null && (l.callback = u), a = Ul(t, l, e), a !== null && (Oe(a, t, e), wi(a, t, e));
  }
  function rv(t, e) {
    if (t = t.memoizedState, t !== null && t.dehydrated !== null) {
      var a = t.retryLane;
      t.retryLane = a !== 0 && a < e ? a : e;
    }
  }
  function Qd(t, e) {
    rv(t, e), (t = t.alternate) && rv(t, e);
  }
  function h0(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = Mn(t, 67108864);
      e !== null && Oe(e, t, 67108864), Qd(t, 67108864);
    }
  }
  function dv(t) {
    if (t.tag === 13 || t.tag === 31) {
      var e = je();
      e = Wr(e);
      var a = Mn(t, e);
      a !== null && Oe(a, t, e), Qd(t, e);
    }
  }
  var Mu = !0;
  function Aw(t, e, a, l) {
    var n = G.T;
    G.T = null;
    var u = it.p;
    try {
      it.p = 2, Xd(t, e, a, l);
    } finally {
      it.p = u, G.T = n;
    }
  }
  function Dw(t, e, a, l) {
    var n = G.T;
    G.T = null;
    var u = it.p;
    try {
      it.p = 8, Xd(t, e, a, l);
    } finally {
      it.p = u, G.T = n;
    }
  }
  function Xd(t, e, a, l) {
    if (Mu) {
      var n = Vr(l);
      if (n === null)
        Mf(
          t,
          e,
          l,
          Zc,
          a
        ), mv(t, l);
      else if (Bw(
        n,
        t,
        e,
        a,
        l
      ))
        l.stopPropagation();
      else if (mv(t, l), e & 4 && -1 < Mw.indexOf(t)) {
        for (; n !== null; ) {
          var u = Uu(n);
          if (u !== null)
            switch (u.tag) {
              case 3:
                if (u = u.stateNode, u.current.memoizedState.isDehydrated) {
                  var i = rn(u.pendingLanes);
                  if (i !== 0) {
                    var o = u;
                    for (o.pendingLanes |= 2, o.entangledLanes |= 2; i; ) {
                      var c = 1 << 31 - Le(i);
                      o.entanglements[1] |= c, i &= ~c;
                    }
                    Ra(u), (ut & 6) === 0 && (jc = xe() + 500, ao(0, !1));
                  }
                }
                break;
              case 31:
              case 13:
                o = Mn(u, 2), o !== null && Oe(o, u, 2), cs(), Qd(u, 2);
            }
          if (u = Vr(l), u === null && Mf(
            t,
            e,
            l,
            Zc,
            a
          ), u === n) break;
          n = u;
        }
        n !== null && l.stopPropagation();
      } else
        Mf(
          t,
          e,
          l,
          null,
          a
        );
    }
  }
  function Vr(t) {
    return t = Pr(t), Vd(t);
  }
  var Zc = null;
  function Vd(t) {
    if (Zc = null, t = hn(t), t !== null) {
      var e = $i(t);
      if (e === null) t = null;
      else {
        var a = e.tag;
        if (a === 13) {
          if (t = bv(e), t !== null) return t;
          t = null;
        } else if (a === 31) {
          if (t = Sv(e), t !== null) return t;
          t = null;
        } else if (a === 3) {
          if (e.stateNode.current.memoizedState.isDehydrated)
            return e.tag === 3 ? e.stateNode.containerInfo : null;
          t = null;
        } else e !== t && (t = null);
      }
    }
    return Zc = t, null;
  }
  function p0(t) {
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
        switch (Zb()) {
          case Ov:
            return 2;
          case kv:
            return 8;
          case Nc:
          case $b:
            return 32;
          case Cv:
            return 268435456;
          default:
            return 32;
        }
      default:
        return 32;
    }
  }
  var Zr = !1, Ll = null, jl = null, Yl = null, Vi = /* @__PURE__ */ new Map(), Zi = /* @__PURE__ */ new Map(), zl = [], Mw = "mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset".split(
    " "
  );
  function mv(t, e) {
    switch (t) {
      case "focusin":
      case "focusout":
        Ll = null;
        break;
      case "dragenter":
      case "dragleave":
        jl = null;
        break;
      case "mouseover":
      case "mouseout":
        Yl = null;
        break;
      case "pointerover":
      case "pointerout":
        Vi.delete(e.pointerId);
        break;
      case "gotpointercapture":
      case "lostpointercapture":
        Zi.delete(e.pointerId);
    }
  }
  function ri(t, e, a, l, n, u) {
    return t === null || t.nativeEvent !== u ? (t = {
      blockedOn: e,
      domEventName: a,
      eventSystemFlags: l,
      nativeEvent: u,
      targetContainers: [n]
    }, e !== null && (e = Uu(e), e !== null && h0(e)), t) : (t.eventSystemFlags |= l, e = t.targetContainers, n !== null && e.indexOf(n) === -1 && e.push(n), t);
  }
  function Bw(t, e, a, l, n) {
    switch (e) {
      case "focusin":
        return Ll = ri(
          Ll,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "dragenter":
        return jl = ri(
          jl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "mouseover":
        return Yl = ri(
          Yl,
          t,
          e,
          a,
          l,
          n
        ), !0;
      case "pointerover":
        var u = n.pointerId;
        return Vi.set(
          u,
          ri(
            Vi.get(u) || null,
            t,
            e,
            a,
            l,
            n
          )
        ), !0;
      case "gotpointercapture":
        return u = n.pointerId, Zi.set(
          u,
          ri(
            Zi.get(u) || null,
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
  function v0(t) {
    var e = hn(t.target);
    if (e !== null) {
      var a = $i(e);
      if (a !== null) {
        if (e = a.tag, e === 13) {
          if (e = bv(a), e !== null) {
            t.blockedOn = e, Lh(t.priority, function() {
              dv(a);
            });
            return;
          }
        } else if (e === 31) {
          if (e = Sv(a), e !== null) {
            t.blockedOn = e, Lh(t.priority, function() {
              dv(a);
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
  function gc(t) {
    if (t.blockedOn !== null) return !1;
    for (var e = t.targetContainers; 0 < e.length; ) {
      var a = Vr(t.nativeEvent);
      if (a === null) {
        a = t.nativeEvent;
        var l = new a.constructor(
          a.type,
          a
        );
        Jf = l, a.target.dispatchEvent(l), Jf = null;
      } else
        return e = Uu(a), e !== null && h0(e), t.blockedOn = a, !1;
      e.shift();
    }
    return !0;
  }
  function hv(t, e, a) {
    gc(t) && a.delete(e);
  }
  function Rw() {
    Zr = !1, Ll !== null && gc(Ll) && (Ll = null), jl !== null && gc(jl) && (jl = null), Yl !== null && gc(Yl) && (Yl = null), Vi.forEach(hv), Zi.forEach(hv);
  }
  function Fo(t, e) {
    t.blockedOn === e && (t.blockedOn = null, Zr || (Zr = !0, Qt.unstable_scheduleCallback(
      Qt.unstable_NormalPriority,
      Rw
    )));
  }
  var Io = null;
  function pv(t) {
    Io !== t && (Io = t, Qt.unstable_scheduleCallback(
      Qt.unstable_NormalPriority,
      function() {
        Io === t && (Io = null);
        for (var e = 0; e < t.length; e += 3) {
          var a = t[e], l = t[e + 1], n = t[e + 2];
          if (typeof l != "function") {
            if (Vd(l || a) === null)
              continue;
            break;
          }
          var u = Uu(a);
          u !== null && (t.splice(e, 3), e -= 3, rr(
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
  function Bu(t) {
    function e(c) {
      return Fo(c, t);
    }
    Ll !== null && Fo(Ll, t), jl !== null && Fo(jl, t), Yl !== null && Fo(Yl, t), Vi.forEach(e), Zi.forEach(e);
    for (var a = 0; a < zl.length; a++) {
      var l = zl[a];
      l.blockedOn === t && (l.blockedOn = null);
    }
    for (; 0 < zl.length && (a = zl[0], a.blockedOn === null); )
      v0(a), a.blockedOn === null && zl.shift();
    if (a = (t.ownerDocument || t).$$reactFormReplay, a != null)
      for (l = 0; l < a.length; l += 3) {
        var n = a[l], u = a[l + 1], i = n[Ce] || null;
        if (typeof u == "function")
          i || pv(a);
        else if (i) {
          var o = null;
          if (u && u.hasAttribute("formAction")) {
            if (n = u, i = u[Ce] || null)
              o = i.formAction;
            else if (Vd(n) !== null) continue;
          } else o = i.action;
          typeof o == "function" ? a[l + 1] = o : (a.splice(l, 3), l -= 3), pv(a);
        }
      }
  }
  function g0() {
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
  function Zd(t) {
    this._internalRoot = t;
  }
  rs.prototype.render = Zd.prototype.render = function(t) {
    var e = this._internalRoot;
    if (e === null) throw Error(N(409));
    var a = e.current, l = je();
    m0(a, l, t, e, null, null);
  };
  rs.prototype.unmount = Zd.prototype.unmount = function() {
    var t = this._internalRoot;
    if (t !== null) {
      this._internalRoot = null;
      var e = t.containerInfo;
      m0(t.current, 2, null, t, null, null), cs(), e[Ru] = null;
    }
  };
  function rs(t) {
    this._internalRoot = t;
  }
  rs.prototype.unstable_scheduleHydration = function(t) {
    if (t) {
      var e = Rv();
      t = { blockedOn: null, target: t, priority: e };
      for (var a = 0; a < zl.length && e !== 0 && e < zl[a].priority; a++) ;
      zl.splice(a, 0, t), a === 0 && v0(t);
    }
  };
  var vv = gv.version;
  if (vv !== "19.3.1")
    throw Error(
      N(
        527,
        vv,
        "19.3.1"
      )
    );
  it.findDOMNode = function(t) {
    var e = t._reactInternals;
    if (e === void 0)
      throw typeof t.render == "function" ? Error(N(188)) : (t = Object.keys(t).join(","), Error(N(268, t)));
    return t = Ub(e), t = t !== null ? Nv(t) : null, t = t === null ? null : t.stateNode, t;
  };
  var Uw = {
    bundleType: 0,
    version: "19.3.1",
    rendererPackageName: "react-dom",
    currentDispatcherRef: G,
    reconcilerVersion: "19.3.1"
  };
  if (typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ < "u" && (di = __REACT_DEVTOOLS_GLOBAL_HOOK__, !di.isDisabled && di.supportsFiber))
    try {
      Ki = di.inject(
        Uw
      ), qe = di;
    } catch {
    }
  var di;
  ds.createRoot = function(t, e) {
    if (!yv(t)) throw Error(N(299));
    var a = !1, l = "", n = Fg, u = Ig, i = Pg;
    return e != null && (e.unstable_strictMode === !0 && (a = !0), e.identifierPrefix !== void 0 && (l = e.identifierPrefix), e.onUncaughtError !== void 0 && (n = e.onUncaughtError), e.onCaughtError !== void 0 && (u = e.onCaughtError), e.onRecoverableError !== void 0 && (i = e.onRecoverableError)), e = r0(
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
      g0
    ), t[Ru] = e.current, xd(t), new Zd(e);
  };
  ds.hydrateRoot = function(t, e, a) {
    if (!yv(t)) throw Error(N(299));
    var l = !1, n = "", u = Fg, i = Ig, o = Pg, c = null;
    return a != null && (a.unstable_strictMode === !0 && (l = !0), a.identifierPrefix !== void 0 && (n = a.identifierPrefix), a.onUncaughtError !== void 0 && (u = a.onUncaughtError), a.onCaughtError !== void 0 && (i = a.onCaughtError), a.onRecoverableError !== void 0 && (o = a.onRecoverableError), a.formState !== void 0 && (c = a.formState)), e = r0(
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
      g0
    ), e.context = d0(null), a = e.current, l = je(), l = Wr(l), n = Rl(l), n.callback = null, Ul(a, n, l), a = l, e.current.lanes = a, Wi(e, a), Ra(e), t[Ru] = e.current, xd(t), new rs(e);
  };
  ds.version = "19.3.1";
});

// node_modules/react-dom/client.js
var N0 = ba((Y2, S0) => {
  "use strict";
  function b0() {
    if (!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ > "u" || typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE != "function"))
      try {
        __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(b0);
      } catch (t) {
        console.error(t);
      }
  }
  b0(), S0.exports = y0();
});

// node_modules/react/cjs/react-jsx-runtime.production.js
var T0 = ba((ms) => {
  "use strict";
  var Hw = /* @__PURE__ */ Symbol.for("react.transitional.element"), xw = /* @__PURE__ */ Symbol.for("react.fragment");
  function w0(t, e, a) {
    var l = null;
    if (a !== void 0 && (l = "" + a), e.key !== void 0 && (l = "" + e.key), "key" in e) {
      a = {};
      for (var n in e)
        n !== "key" && (a[n] = e[n]);
    } else a = e;
    return e = a.ref, {
      $$typeof: Hw,
      type: t,
      key: l,
      ref: e !== void 0 ? e : null,
      props: a
    };
  }
  ms.Fragment = xw;
  ms.jsx = w0;
  ms.jsxs = w0;
});

// node_modules/react/jsx-runtime.js
var R = ba((X2, E0) => {
  "use strict";
  E0.exports = T0();
});

// screens/index.jsx
var Fm = O(Co(), 1), Im = O(N0(), 1);

// screens/card.jsx
var Ns = O(jt(), 1);
import { drawWith as Zw } from "../../kit.js";

// design/react/kit/build.jsx
var gs = O(jt(), 1);

// design/react/kit/pane.jsx
var Id = O(jt(), 1);

// design/react/kit/names.js
var st = (...t) => t.filter(Boolean).join(" ") || void 0;

// design/react/kit/marks.jsx
var Ua = O(R(), 1);
function Jl({ small: t, children: e }) {
  return /* @__PURE__ */ (0, Ua.jsx)("svg", { className: st("ico", t && "ico-small"), viewBox: "0 0 24 24", "aria-hidden": "true", children: e });
}
var z0 = { done: "M2 6.5 5 9l5-6", paused: "M4 2.5v7M8 2.5v7", failed: "M3 3l6 6M9 3 3 9" };
function Ha({ state: t, label: e }) {
  return /* @__PURE__ */ (0, Ua.jsx)("svg", { className: st("state-mark", t === "todo" && "todo", t === "failed" && "bad"), viewBox: "0 0 12 12", ...e ? { role: "img", "aria-label": e } : { "aria-hidden": !0 }, children: z0[t] ? /* @__PURE__ */ (0, Ua.jsx)("path", { d: z0[t] }) : /* @__PURE__ */ (0, Ua.jsx)("circle", { cx: "6", cy: "6", r: "4.5" }) });
}
var il = ({ label: t }) => /* @__PURE__ */ (0, Ua.jsx)("span", { className: "spinner", ...t ? { role: "img", "aria-label": t } : { "aria-hidden": !0 } });
function _e() {
  return /* @__PURE__ */ (0, Ua.jsx)("svg", { className: "chev", viewBox: "0 0 10 10", "aria-hidden": "true", children: /* @__PURE__ */ (0, Ua.jsx)("path", { d: "M2 3.5 5 6.5 8 3.5" }) });
}
var ye = ({ label: t = "waits for you" }) => /* @__PURE__ */ (0, Ua.jsx)("span", { className: "dot", role: "img", "aria-label": t }), ol = ({ label: t = "stuck" }) => /* @__PURE__ */ (0, Ua.jsx)("span", { className: "bang", role: "img", "aria-label": t, children: "!" });

// design/react/kit/notice.js
var O0 = O(jt(), 1), hs = (0, O0.createContext)(null);

// design/react/kit/sizes.jsx
var oe = O(jt(), 1), $d = O(Co(), 1);
var ma = O(R(), 1), ps = { contracted: "Contracted", standard: "Standard", expanded: "Expanded", narrow: "Narrow", half: "Half", full: "Full" }, qw = { build: "standard", plan: "narrow", ticket: "half", writeup: "half" }, Lw = { left: "M15 6l-6 6 6 6", right: "M9 6l6 6-6 6", up: "M6 15l6-6 6 6", down: "M6 9l6 6 6-6" }, jw = 1100, cl = (0, oe.createContext)(null), Kd = /* @__PURE__ */ new Map(), Yw = (t) => {
  try {
    return Kd.get(t) || localStorage.getItem(`design-size:${t}`);
  } catch {
    return Kd.get(t);
  }
}, k0 = (t, e) => {
  Kd.set(t, e);
  try {
    localStorage.setItem(`design-size:${t}`, e);
  } catch {
  }
};
function Jd(t, e, a) {
  let [l, n] = (0, oe.useState)(() => ({ width: window.innerWidth, zone: 0, below: 0 })), [u, i] = (0, oe.useState)(null), [, o] = (0, oe.useState)(0), c = (0, oe.useRef)(0), s = (0, oe.useRef)(null), f = () => {
    let D = e.current, tt = D?.closest(".app");
    if (!tt) return;
    let re = D.querySelector(".zone"), de = re?.querySelector(":scope > .below");
    de?.offsetHeight && (c.current = de.offsetHeight);
    let Ve = { width: tt.clientWidth, zone: re?.clientHeight || 0, below: c.current };
    n((ya) => ya.width === Ve.width && ya.zone === Ve.zone && ya.below === Ve.below ? ya : Ve);
  };
  (0, oe.useLayoutEffect)(f), (0, oe.useLayoutEffect)(() => {
    let D = e.current?.closest(".app");
    if (!D) return;
    let tt = 0, re = new ResizeObserver(() => {
      cancelAnimationFrame(tt), tt = requestAnimationFrame(() => p(f));
    });
    return re.observe(D), () => {
      cancelAnimationFrame(tt), re.disconnect();
    };
  }, []), (0, oe.useLayoutEffect)(() => () => {
    s.current && (s.current(), i(null));
  }, [t]);
  function p(D) {
    let tt = e.current?.closest(".app");
    tt && globalThis.redraw ? globalThis.redraw.around(tt, () => (0, $d.flushSync)(D)) : (0, $d.flushSync)(D);
  }
  let d = l.width < 900, h = !!t && !d, b = t === "build", T = b ? ["contracted", "standard", "expanded"] : l.width >= jw ? ["narrow", "half", "full"] : ["narrow", "full"], U = (D) => T.includes(D) ? D : T[0], m = qw[t] || a, r = h ? u?.size || U(Yw(t) || m) : null, v = (D) => {
    if (b) return D === "contracted" ? 45 : D === "standard" ? Math.max(264, Math.round(l.zone / 2)) : l.zone - l.below;
    let tt = l.width - (e.current.querySelector(".side")?.offsetWidth || 0);
    return D === "narrow" ? l.width < 1200 ? 300 : 372 : D === "half" ? Math.round(tt / 2) : tt;
  }, y = (D) => e.current.matches(D) ? e.current : e.current.querySelector(D), k = () => y(b ? ".buildpart" : ".sized"), H = (D) => b ? { height: `${D.offsetHeight}px`, flex: "none" } : { gridTemplateColumns: getComputedStyle(D).gridTemplateColumns }, B = (D) => {
    let tt = k(), re = matchMedia("(prefers-reduced-motion: reduce)").matches, de = tt && !re && H(tt);
    if (p(D), !de) return;
    let Ve = getComputedStyle(tt);
    tt.animate([de, H(tt)], { duration: parseFloat(Ve.getPropertyValue("--t-regular")) || 0, easing: Ve.getPropertyValue("--ease-sheet").trim() || "ease" });
  }, A = (D) => {
    !T.includes(D) || D === r || B(() => {
      k0(t, D), o((tt) => tt + 1);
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
      let tt = y(b ? ".zone" : ".sized").getBoundingClientRect(), re = { x: D.clientX, y: D.clientY }, de = null, Ve = (cn) => {
        if (!de && Math.abs(cn.clientX - re.x) + Math.abs(cn.clientY - re.y) < 3) return;
        let lb = b ? cn.clientY - tt.top : tt.right - cn.clientX, Qs = Math.round(Math.min(Math.max(lb, v(T[0])), v(T.at(-1)))), nb = T.reduce((th, eh) => Math.abs(v(eh) - Qs) < Math.abs(v(th) - Qs) ? eh : th);
        de = { px: Qs, size: nb }, p(() => i(de));
      }, ya = () => {
        removeEventListener("pointermove", Ve), removeEventListener("pointerup", Qn), removeEventListener("pointercancel", Gs), removeEventListener("keydown", Pm, !0), s.current = null;
      }, Qn = () => {
        ya(), de && B(() => {
          k0(t, de.size), i(null);
        });
      }, Gs = () => {
        ya(), de && B(() => i(null));
      }, Pm = (cn) => {
        cn.key === "Escape" && (cn.preventDefault(), Gs());
      };
      addEventListener("pointermove", Ve), addEventListener("pointerup", Qn), addEventListener("pointercancel", Gs), addEventListener("keydown", Pm, !0), s.current = ya;
    },
    usual: () => A(U(m)),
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
function Wd() {
  let { size: t, ladder: e, build: a, step: l } = (0, oe.useContext)(cl), n = e.indexOf(t), u = (c, s) => {
    let f = e[n + c], p = f ? `${c > 0 ? "Expand" : "Contract"} to ${ps[f]}` : `Already the ${c > 0 ? "biggest" : "smallest"}`;
    return /* @__PURE__ */ (0, ma.jsx)("button", { type: "button", className: "icon-btn", "data-f": c > 0 ? "bigger" : "smaller", "aria-disabled": !f, "aria-label": p, title: f ? p : void 0, onClick: () => l(c), children: /* @__PURE__ */ (0, ma.jsx)(Jl, { children: /* @__PURE__ */ (0, ma.jsx)("path", { d: Lw[s] }) }) });
  }, i = u(-1, a ? "up" : "right"), o = u(1, a ? "down" : "left");
  return /* @__PURE__ */ (0, ma.jsxs)("span", { className: "sizer", role: "group", "aria-label": "Size", children: [
    a ? i : o,
    /* @__PURE__ */ (0, ma.jsx)("span", { "data-f": "size-name", "aria-live": "polite", children: ps[t] }),
    a ? o : i
  ] });
}
function Fd() {
  let { size: t, build: e, start: a, step: l, set: n, ladder: u, usual: i } = (0, oe.useContext)(cl), o = (c) => {
    let s = e ? "ArrowDown" : "ArrowLeft", f = e ? "ArrowUp" : "ArrowRight";
    if (c.key === s) l(1);
    else if (c.key === f) l(-1);
    else if (c.key === "Home") n(u[0]);
    else if (c.key === "End") n(u.at(-1));
    else return;
    c.preventDefault();
  };
  return /* @__PURE__ */ (0, ma.jsx)(
    "div",
    {
      className: `grab ${e ? "y" : "x"}`,
      "data-f": "grab",
      role: "separator",
      tabIndex: 0,
      "aria-orientation": e ? "horizontal" : "vertical",
      "aria-label": `Size: ${ps[t]}. Arrow keys change it.`,
      title: "Drag to resize. Double-click for the usual size.",
      onPointerDown: a,
      onKeyDown: o,
      onDoubleClick: i
    }
  );
}
function vs({ sizes: t }) {
  let { drag: e, ladder: a, extent: l, build: n, size: u } = t;
  return e ? /* @__PURE__ */ (0, ma.jsx)("div", { className: "stops", "aria-hidden": "true", children: a.map((i) => {
    let o = l(i), c = n ? i === "standard" ? "Standard \xB7 half" : i === "contracted" ? `Contracted \xB7 ${o}` : "Expanded \xB7 all but the box" : `${ps[i]} \xB7 ${o}`;
    return /* @__PURE__ */ (0, ma.jsx)("div", { className: `stop ${n ? "y" : "x"}${i === u ? " near" : ""}`, style: n ? { top: o } : { left: `calc(100% - ${o}px)` }, children: /* @__PURE__ */ (0, ma.jsx)("span", { children: c }) }, i);
  }) }) : null;
}

// design/react/kit/pane.jsx
var le = O(R(), 1);
function ce({ label: t, title: e, aside: a, actions: l, onClose: n, foot: u, children: i, prose: o }) {
  let c = (0, Id.useContext)(hs), s = (0, Id.useContext)(cl);
  return /* @__PURE__ */ (0, le.jsxs)("aside", { className: "pane", "aria-label": t || e, children: [
    /* @__PURE__ */ (0, le.jsxs)("header", { className: "head", children: [
      n && /* @__PURE__ */ (0, le.jsx)("button", { type: "button", className: "back", "aria-label": "Back", onClick: n, children: "\u2039" }),
      /* @__PURE__ */ (0, le.jsx)("h2", { className: "title", children: e }),
      a && s?.size !== "narrow" && /* @__PURE__ */ (0, le.jsx)("span", { className: "aside", children: a }),
      s && /* @__PURE__ */ (0, le.jsx)("span", { className: "spacer" }),
      l,
      n && (s ? /* @__PURE__ */ (0, le.jsx)("button", { type: "button", className: "icon-btn wide-only", "aria-label": "Close", title: "Close", onClick: n, children: /* @__PURE__ */ (0, le.jsx)(Jl, { children: /* @__PURE__ */ (0, le.jsx)("path", { d: "M6 6l12 12M18 6L6 18" }) }) }) : /* @__PURE__ */ (0, le.jsx)("button", { type: "button", className: "link wide-only", onClick: n, children: "Close" })),
      s && /* @__PURE__ */ (0, le.jsx)(Wd, {})
    ] }),
    c && /* @__PURE__ */ (0, le.jsx)("div", { className: "narrow-only", children: c }),
    /* @__PURE__ */ (0, le.jsx)("div", { className: o ? "read prose" : "read", children: i }),
    u && /* @__PURE__ */ (0, le.jsx)("div", { className: "foot", children: u }),
    s && /* @__PURE__ */ (0, le.jsx)(Fd, {})
  ] });
}

// design/react/kit/build.jsx
var Pd = O(R(), 1);

// design/react/kit/composer.jsx
var C0 = O(jt(), 1);
var xa = O(R(), 1);
function tm({ label: t = "Message", placeholder: e, value: a, onChange: l, onSend: n, disabled: u, to: i, tools: o, about: c, onDropAbout: s, className: f }) {
  let p = (0, C0.useRef)(null), d = (b) => {
    b.preventDefault();
    let T = a.trim();
    T && !u && n(T);
  }, h = (b) => {
    b.key !== "Enter" || b.shiftKey || b.nativeEvent.isComposing || b.currentTarget.closest(".app")?.clientWidth < 900 || (b.preventDefault(), b.repeat || p.current.requestSubmit());
  };
  return /* @__PURE__ */ (0, xa.jsxs)("form", { ref: p, className: st("composer", f), onSubmit: d, children: [
    c && /* @__PURE__ */ (0, xa.jsxs)("div", { className: "about-line", children: [
      /* @__PURE__ */ (0, xa.jsx)("span", { children: c }),
      s && /* @__PURE__ */ (0, xa.jsx)("button", { type: "button", "aria-label": "Don't write about this", onClick: s, children: "\xD7" })
    ] }),
    /* @__PURE__ */ (0, xa.jsx)("textarea", { rows: 1, "aria-label": t, placeholder: e, value: a, onChange: (b) => l(b.target.value), onKeyDown: h }),
    /* @__PURE__ */ (0, xa.jsxs)("div", { className: "to", children: [
      /* @__PURE__ */ (0, xa.jsxs)("span", { children: [
        o,
        i
      ] }),
      /* @__PURE__ */ (0, xa.jsx)("button", { type: "submit", className: "send", "aria-label": "Send", disabled: u, children: "\u2191" })
    ] })
  ] });
}

// design/react/kit/cover.jsx
var am = O(jt(), 1);

// design/react/kit/button.jsx
var em = O(R(), 1);
function C({ variant: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, em.jsx)("button", { type: e, className: st("btn", t, a), ...l });
}
function gt({ muted: t, type: e = "button", className: a, ...l }) {
  return /* @__PURE__ */ (0, em.jsx)("button", { type: e, className: st("link", t && "muted", a), ...l });
}

// design/react/kit/cover.jsx
var _0 = O(R(), 1);

// design/react/kit/field.jsx
var Gw = O(jt(), 1);
var Rn = O(R(), 1);
function uo({ rows: t, onChange: e, className: a, ...l }) {
  return /* @__PURE__ */ (0, Rn.jsx)(
    t ? "textarea" : "input",
    {
      className: st("field", a),
      ...t ? { rows: t } : { type: "text", autoComplete: "off" },
      ...l,
      onChange: e && ((u) => e(u.target.value, u))
    }
  );
}
function aa({ radio: t, answer: e, hint: a, onChange: l, className: n, children: u, ...i }) {
  return /* @__PURE__ */ (0, Rn.jsxs)("label", { className: st("tick", e && "answer", i.disabled && "off", n), children: [
    /* @__PURE__ */ (0, Rn.jsx)("input", { type: t ? "radio" : "checkbox", ...i, onChange: l && ((o) => l(o.target.checked, o)) }),
    (u || a) && /* @__PURE__ */ (0, Rn.jsxs)("span", { children: [
      u,
      a && /* @__PURE__ */ (0, Rn.jsx)("small", { children: a })
    ] })
  ] });
}

// design/react/kit/list.jsx
var at = O(R(), 1);
function be({ title: t, words: e, acts: a, children: l }) {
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
function Ae({ id: t, name: e, why: a, mark: l, num: n, tone: u, picked: i, onPick: o, pickLabel: c, grip: s, current: f, onOpen: p, end: d, inside: h, className: b, href: T, ...U }) {
  let m = T != null, r = m ? "a" : "button";
  return /* @__PURE__ */ (0, at.jsxs)(at.Fragment, { children: [
    /* @__PURE__ */ (0, at.jsxs)("li", { className: st("line-item", b), "data-row": t, children: [
      o && /* @__PURE__ */ (0, at.jsx)("label", { className: "tick", children: /* @__PURE__ */ (0, at.jsx)("input", { type: "checkbox", checked: !!i, "aria-label": c || `Pick ${e}`, onChange: (v) => o(v.target.checked) }) }),
      s && /* @__PURE__ */ (0, at.jsx)("span", { className: "grip", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, at.jsxs)(r, { type: m ? void 0 : "button", href: m ? T : void 0, className: "line", "data-f": t === void 0 ? void 0 : `row:${t}`, "aria-current": f ? "true" : void 0, onClick: p, ...U, children: [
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
function io({ done: t, total: e, label: a, open: l, onOpen: n, ...u }) {
  if (!e && !n) return /* @__PURE__ */ (0, at.jsx)("span", { className: "count-end gap", "aria-hidden": "true" });
  let i = /* @__PURE__ */ (0, at.jsxs)(at.Fragment, { children: [
    e > 0 && /* @__PURE__ */ (0, at.jsx)("span", { className: "meter short", "aria-hidden": "true", children: /* @__PURE__ */ (0, at.jsx)("i", { style: { width: `${t / e * 100}%` } }) }),
    /* @__PURE__ */ (0, at.jsx)("span", { className: "n", children: e > 0 && `${t}/${e}` }),
    n && /* @__PURE__ */ (0, at.jsx)(_e, {})
  ] });
  return n ? /* @__PURE__ */ (0, at.jsx)("button", { type: "button", className: "count-end", "aria-expanded": !!l, "aria-label": e > 0 ? `${a}, ${t} of ${e}` : a, onClick: n, ...u, children: i }) : /* @__PURE__ */ (0, at.jsx)("span", { className: "count-end", children: i });
}
var lm = ({ children: t }) => /* @__PURE__ */ (0, at.jsxs)("span", { className: "drafted", children: [
  /* @__PURE__ */ (0, at.jsx)("span", { children: t }),
  /* @__PURE__ */ (0, at.jsx)("span", { className: "muted", children: " \xB7 draft" })
] });

// design/react/kit/layout.jsx
var Yu = O(jt(), 1);

// design/react/kit/kept.js
var A0 = O(jt(), 1), ys = "foot", nm = /* @__PURE__ */ new Map();
function um(t, e) {
  return (0, A0.useCallback)((a) => {
    if (!a) return;
    let l = !1, n = () => a.scrollHeight - a.clientHeight, u = () => {
      if (l || !a.clientHeight) return;
      let f = nm.has(t) ? nm.get(t) : e ? ys : 0;
      (f === ys ? n() <= 0 : n() < f) || (a.scrollTop = f === ys ? a.scrollHeight : f, c());
    }, i = new ResizeObserver(() => u()), o = new MutationObserver(() => u()), c = () => {
      l = !0, i.disconnect(), o.disconnect();
    }, s = () => {
      a.scrollTop && c(), l && a.clientHeight && nm.set(t, e && n() - a.scrollTop < 1 ? ys : a.scrollTop);
    };
    return i.observe(a), o.observe(a, { childList: !0, subtree: !0 }), u(), a.addEventListener("scroll", s, { passive: !0 }), () => {
      c(), a.removeEventListener("scroll", s);
    };
  }, [t, e]);
}

// design/react/kit/layout.jsx
var J = O(R(), 1), im = (t) => t.closest(".app")?.clientWidth < 900;
function Qw() {
  let t = (0, Yu.useRef)(null);
  return (0, Yu.useLayoutEffect)(() => {
    let e = t.current.parentElement, a = e.querySelector(":scope > .pane"), l = document.activeElement, n = im(e) ? "pushes-in" : "slides-in";
    a.classList.add(n);
    let u = () => a.classList.remove(n);
    return a.addEventListener("animationend", u), im(e) && a.querySelector(".back")?.focus({ preventScroll: !0 }), () => {
      a.removeEventListener("animationend", u);
      let i = e.querySelector(":scope > .pane"), o = i?.contains(document.activeElement), c = e.querySelector(':scope > .screen > .scroll [aria-current="true"]') || l;
      if (i && e.isConnected && im(e) && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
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
var om = (t, e) => typeof t == "function" ? t(e) : t, D0 = (t) => ({ size: t.size, short: t.short, talk: t.talk }), M0 = (t) => t ? { "--drag": `${t.px}px` } : void 0;
function Qe({ name: t, side: e, head: a, banner: l, children: n, foot: u, opened: i, bar: o, cover: c, scrollClass: s, kind: f, usual: p }) {
  let d = um(t), h = (0, Yu.useRef)(null), b = Jd(f, h, p), T = om(i, D0(b)), U = !!T && b.active;
  return /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
    /* @__PURE__ */ (0, J.jsxs)("div", { ref: h, className: st("frame", T && "opened", U && `sized size-${b.size}`, b.drag && "dragging"), style: M0(b.drag), inert: !!c, children: [
      e,
      /* @__PURE__ */ (0, J.jsxs)("section", { className: st("screen", o && "with-bar"), children: [
        /* @__PURE__ */ (0, J.jsx)("header", { className: "head", children: a }),
        l,
        /* @__PURE__ */ (0, J.jsx)("div", { ref: d, className: st("scroll", s), children: n }, t),
        u
      ] }),
      T && /* @__PURE__ */ (0, J.jsx)(Qw, {}),
      /* @__PURE__ */ (0, J.jsx)(hs.Provider, { value: l || null, children: /* @__PURE__ */ (0, J.jsx)(cl.Provider, { value: U ? b : null, children: T }) }),
      U && /* @__PURE__ */ (0, J.jsx)(vs, { sizes: b }),
      o
    ] }),
    c
  ] });
}
var Xw = { narrow: "narrow-pane", wide: "wide" };
function oo({ name: t, side: e, title: a, from: l, tabs: n, actions: u, onBack: i, banner: o, top: c, children: s, below: f, pane: p, size: d = "narrow", onPane: h, onTurn: b, paneNames: T, answering: U, cover: m, kind: r, usual: v }) {
  let y = um(`talk:${t}`, !0), k = (0, Yu.useRef)(null), H = Jd(r, k, v), B = D0(H), A = om(p, B), ft = !!A && H.active, D = ft && H.build, tt = /* @__PURE__ */ (0, J.jsx)("div", { ref: y, className: "talk", children: /* @__PURE__ */ (0, J.jsx)("div", { className: "column", children: s }) }, t), re = /* @__PURE__ */ (0, J.jsx)("div", { className: "below", children: /* @__PURE__ */ (0, J.jsx)(cl.Provider, { value: ft ? H : null, children: om(f, B) }) }), de = /* @__PURE__ */ (0, J.jsx)(cl.Provider, { value: ft ? H : null, children: A }), Ve = D ? `build size-${H.size}` : st(A && "with-pane", A && (ft ? `sized size-${H.size}` : Xw[H.build ? "wide" : d]), A && h && "on-pane", A && U && "answering");
  return /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
    /* @__PURE__ */ (0, J.jsxs)("div", { ref: k, className: "frame", inert: !!m, children: [
      e,
      /* @__PURE__ */ (0, J.jsxs)("section", { className: st("chat", Ve, H.drag && "dragging"), style: M0(H.drag), children: [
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
          A && T && /* @__PURE__ */ (0, J.jsx)("div", { className: "tabs narrow-only", role: "group", "aria-label": "Show", children: T.map((ya, Qn) => /* @__PURE__ */ (0, J.jsx)("button", { type: "button", "aria-pressed": !!h == !!Qn, onClick: () => b(!!Qn), children: ya }, Qn)) })
        ] }),
        D ? /* @__PURE__ */ (0, J.jsxs)("div", { className: "zone", children: [
          /* @__PURE__ */ (0, J.jsx)(vs, { sizes: H }),
          de,
          tt,
          re
        ] }) : /* @__PURE__ */ (0, J.jsxs)(J.Fragment, { children: [
          tt,
          re,
          de,
          ft && /* @__PURE__ */ (0, J.jsx)(vs, { sizes: H })
        ] })
      ] })
    ] }),
    m
  ] });
}

// design/react/kit/menu.jsx
var Un = O(jt(), 1);
var zt = O(R(), 1), Vw = /* @__PURE__ */ (0, zt.jsx)(Jl, { children: /* @__PURE__ */ (0, zt.jsx)("path", { d: "M5 12h.01M12 12h.01M19 12h.01" }) }), cm = (t) => t.dispatchEvent(new CustomEvent("redraw:done", { bubbles: !0 }));
function sm({ item: t }) {
  let { label: e, run: a, href: l, icon: n, tail: u, danger: i, disabled: o, menu: c, className: s, ...f } = t, p = /* @__PURE__ */ (0, zt.jsxs)(zt.Fragment, { children: [
    n,
    /* @__PURE__ */ (0, zt.jsx)("span", { className: "name", children: e }),
    u && /* @__PURE__ */ (0, zt.jsx)("span", { className: "tail", children: u })
  ] }), d = { className: st("nav", i && "danger", s), onClick: a, ...f };
  return l ? /* @__PURE__ */ (0, zt.jsx)("a", { href: l, ...d, children: p }) : /* @__PURE__ */ (0, zt.jsx)("button", { type: "button", disabled: o, ...d, ...c ? { "data-menu": "" } : {}, children: p });
}
var B0 = (t, e) => t === "-" ? ["-"] : t.items ? t.items.filter(Boolean).flatMap((a) => B0(a, t.label)) : [{ ...t, label: e ? t.wide || `${e} ${t.label.toLowerCase()}` : t.label }], fm = (t) => t.key ?? t.label;
function R0({ items: t }) {
  return /* @__PURE__ */ (0, zt.jsx)("ul", { className: "menu", hidden: !0, children: t.filter(Boolean).flatMap((e, a) => {
    if (e === "-") return [/* @__PURE__ */ (0, zt.jsx)("li", { role: "separator" }, `-${a}`)];
    let { items: l, wide: n, key: u, ...i } = e;
    return l ? [
      ...B0(e).map((o, c) => {
        if (o === "-") return /* @__PURE__ */ (0, zt.jsx)("li", { role: "separator", className: "wide-only" }, `wide:${fm(e)}-${c}`);
        let { items: s, wide: f, key: p, ...d } = o;
        return /* @__PURE__ */ (0, zt.jsx)("li", { className: "wide-only", children: /* @__PURE__ */ (0, zt.jsx)(sm, { item: d }) }, `wide:${d.label}`);
      }),
      /* @__PURE__ */ (0, zt.jsxs)("li", { className: "narrow-only", children: [
        /* @__PURE__ */ (0, zt.jsx)(sm, { item: { ...i, menu: !0 } }),
        /* @__PURE__ */ (0, zt.jsx)(R0, { items: l })
      ] }, fm(e))
    ] : [/* @__PURE__ */ (0, zt.jsx)("li", { children: /* @__PURE__ */ (0, zt.jsx)(sm, { item: i }) }, fm(e))];
  }) });
}
function Hn({ label: t, items: e, className: a = "icon-btn", children: l = Vw, ...n }) {
  let u = (0, Un.useRef)(null), i = (0, Un.useRef)(null), o = e.filter(Boolean), c = (s) => s?.getAttribute("aria-expanded") === "true";
  return (0, Un.useLayoutEffect)(() => {
    let s = i.current, f = u.current;
    i.current = f, c(f) ? cm(f) : !f && c(s) && cm(document);
  }), (0, Un.useEffect)(() => () => {
    let s = i.current;
    c(s) && queueMicrotask(() => cm(document));
  }, []), o.length ? /* @__PURE__ */ (0, zt.jsxs)(zt.Fragment, { children: [
    /* @__PURE__ */ (0, zt.jsx)("button", { ref: u, type: "button", className: a, "data-menu": "", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": t, ...n, children: l }),
    /* @__PURE__ */ (0, zt.jsx)(R0, { items: o })
  ] }) : null;
}

// design/react/kit/panel.jsx
var la = O(R(), 1);
function na({ label: t, onSubmit: e, children: a }) {
  return /* @__PURE__ */ (0, la.jsx)(e ? "form" : "div", { className: "confirm", role: "group", "aria-label": t, onSubmit: e && ((n) => {
    n.preventDefault(), e(n);
  }), children: a });
}
function co({ action: t, children: e }) {
  return /* @__PURE__ */ (0, la.jsxs)("div", { className: "banner", role: "status", children: [
    /* @__PURE__ */ (0, la.jsx)("p", { children: e }),
    t
  ] });
}
function rm({ title: t, className: e, children: a }) {
  return /* @__PURE__ */ (0, la.jsxs)("div", { className: st("empty", e), children: [
    /* @__PURE__ */ (0, la.jsx)("h2", { children: t }),
    a
  ] });
}
function dm({ count: t, said: e = `${t} picked`, onClear: a, children: l }) {
  return /* @__PURE__ */ (0, la.jsx)("div", { className: "savebar picked", hidden: !t, children: /* @__PURE__ */ (0, la.jsxs)("div", { className: "in", children: [
    /* @__PURE__ */ (0, la.jsx)("span", { className: "said", role: "status", children: t ? e : "" }),
    /* @__PURE__ */ (0, la.jsxs)("div", { className: "acts", children: [
      l,
      a && /* @__PURE__ */ (0, la.jsx)("button", { type: "button", className: "link", onClick: a, children: "Clear" })
    ] })
  ] }) });
}

// design/react/kit/side.jsx
var U0 = O(R(), 1);

// design/react/kit/steps.jsx
var mm = O(R(), 1);

// design/react/kit/talk.jsx
var Se = O(R(), 1);
function hm({ who: t, children: e }) {
  return /* @__PURE__ */ (0, Se.jsxs)("div", { className: "reply prose", children: [
    t && /* @__PURE__ */ (0, Se.jsx)("p", { className: "who", children: t }),
    e
  ] });
}
function pm({ title: t, label: e = typeof t == "string" ? t : void 0, stacked: a, page: l, answers: n, own: u, children: i }) {
  return /* @__PURE__ */ (0, Se.jsxs)("div", { className: st("question", a && "stacked", l && "open-page"), role: e && "group", "aria-label": e, children: [
    /* @__PURE__ */ (0, Se.jsxs)("div", { className: "what", children: [
      t && /* @__PURE__ */ (0, Se.jsx)("h3", { children: t }),
      i
    ] }),
    n && /* @__PURE__ */ (0, Se.jsx)("div", { className: "acts", children: n }),
    u && /* @__PURE__ */ (0, Se.jsx)("div", { className: "own", children: u })
  ] });
}
var vm = ({ children: t }) => /* @__PURE__ */ (0, Se.jsx)("ul", { className: "findings", children: t });
function gm({ title: t, weight: e, must: a, state: l = "todo", label: n, children: u }) {
  return /* @__PURE__ */ (0, Se.jsxs)("li", { children: [
    e && /* @__PURE__ */ (0, Se.jsx)("span", { className: st("weight", a && "must"), children: e }),
    /* @__PURE__ */ (0, Se.jsx)(Ha, { state: l, label: n }),
    /* @__PURE__ */ (0, Se.jsxs)("div", { children: [
      /* @__PURE__ */ (0, Se.jsx)("b", { children: t }),
      u
    ] })
  ] });
}

// screens/old.jsx
var bs = O(jt(), 1), H0 = O(R(), 1);
function Wl({ build: t, className: e }) {
  let a = (0, bs.useRef)(null);
  return (0, bs.useLayoutEffect)(() => {
    globalThis.redraw(a.current, t());
  }), /* @__PURE__ */ (0, H0.jsx)("div", { ref: a, className: e });
}

// screens/card.jsx
var Ss = O(R(), 1), $w = {
  class: "className",
  tabindex: "tabIndex",
  autocomplete: "autoComplete",
  onclick: "onClick",
  onchange: "onChange",
  oninput: "onInput",
  onkeydown: "onKeyDown",
  onsubmit: "onSubmit",
  ontoggle: "onToggle"
}, x0 = (t, e) => (a) => {
  !a || a.saidAs === String(e) || (a.saidAs = String(e), a[t] !== e && (a[t] = e));
};
function Kw(t, e = {}, ...a) {
  if (t === "ae-host") return /* @__PURE__ */ (0, Ss.jsx)(Wl, { className: e.class, build: e.build }, e.name);
  if (t === "ae-reply") return /* @__PURE__ */ (0, Ss.jsx)(hm, { who: e.who, children: a }, e.name);
  if (t === "ae-block") return /* @__PURE__ */ (0, Ss.jsx)(Ns.Fragment, { children: a }, e.name);
  let l = { key: e["data-f"] || e["data-row"] || void 0 };
  for (let [n, u] of Object.entries(e))
    u === !1 || u == null || (n === "onwheel" ? l.ref = (i) => {
      i && (i.onwheel = u);
    } : n === "value" && t === "textarea" ? (l.defaultValue = u, l.ref = x0("value", u)) : n !== "selected" && (l[$w[n] || n] = u), n === "class" && u === "btn yes" && (l.className = "btn needs yes"), n === "class" && u === "underlined" && (l.className = "link underlined"));
  if (t === "input" && ["checkbox", "radio"].includes(e.type) && (l.checked = !!e.checked, l.onChange ||= () => {
  }), t === "textarea" && (l.className = "field"), t === "select") {
    let n = a.flat(9).find((u) => u?.props?.["data-chosen"])?.props.value;
    n !== void 0 && (l.defaultValue = n, l.ref = x0("value", n));
  }
  return t === "option" && e.selected && (l["data-chosen"] = !0), (0, Ns.createElement)(t, l, ...a);
}
var so = (t) => Zw(Kw, t);

// screens/now.jsx
import * as ym from "../../api.js";
import * as Es from "../ask.js";
import { arrivals as V0 } from "../moves.js";
import * as ot from "../now-rules.js";
import { hasDraft as Jw } from "../sheet.js";
import { builderChat as Ww } from "../work.js";

// screens/shell.jsx
var Gu = O(R(), 1), se = /* @__PURE__ */ (0, Gu.jsx)("div", { className: "side", "aria-hidden": "true" }), qa = /* @__PURE__ */ (0, Gu.jsx)("span", {}), sl = () => matchMedia("(max-width: 899px)").matches, ua = (t) => t.down && /* @__PURE__ */ (0, Gu.jsxs)(co, { children: [
  /* @__PURE__ */ (0, Gu.jsx)("b", { children: "ae isn't running." }),
  " This is how it was. It comes back by itself once ae is started again."
] });
function Fl(t, e, a) {
  let l = history.state;
  location.hash === e ? (location.hash = a, history.replaceState({ list: e }, "")) : history.replaceState(l, "", a), t.draw();
}
function La(t, e) {
  if (history.state?.list) {
    history.back();
    return;
  }
  history.replaceState(null, "", e), t.draw();
}

// screens/now.jsx
var z = O(R(), 1), q0 = 500, Ts = { id: "", at: 0 }, ws = null, Fw = (t, e) => {
  let a = Ww(t.kept, e);
  return a ? ot.talk(a.id) : ot.piece(e);
}, Z0 = (t, e) => ot.opens(e, Fw(t, e.task));
function $0({ context: t, one: e, f: a }) {
  if (!e.task) return e.title;
  let l = !["", "yes", "kept", void 0].includes(t.kept.tasks.get(e.task)?.tidied), n = e.chat || !l && e.conversation;
  return /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: n ? ot.talk(n) : ot.piece(e.task), "data-f": a, children: e.title });
}
var L0 = { running: "at work", ready: "getting ready", pausing: "pausing" }, j0 = { paused: "paused", stopped: "stopped", refused: "not merged", off: "switched off" }, Y0 = { limit: "waits", turn: "waits" }, G0 = (t, e) => /* @__PURE__ */ (0, z.jsx)("svg", { className: t, viewBox: "0 0 12 12", "aria-hidden": "true", children: /* @__PURE__ */ (0, z.jsx)("path", { d: e }) });
function Iw(t) {
  return L0[t] ? /* @__PURE__ */ (0, z.jsx)(il, { label: L0[t] }) : j0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    G0("state-mark", "M4 2.5v7M8 2.5v7"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: j0[t] })
  ] }) : Y0[t] ? /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    G0("state-mark todo", "M6 2.2a3.8 3.8 0 1 0 .01 0z"),
    /* @__PURE__ */ (0, z.jsx)("span", { className: "unseen", children: Y0[t] })
  ] }) : null;
}
var fo = (t, e, a) => e || t?.kind === "held" ? /* @__PURE__ */ (0, z.jsx)(ol, {}) : t ? /* @__PURE__ */ (0, z.jsx)(ye, {}) : Iw(a);
function fl({ f: t, num: e, sub: a, needs: l, current: n, href: u, onPress: i, ...o }) {
  return /* @__PURE__ */ (0, z.jsx)(
    Ae,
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
function Pw({ view: t, row: { wait: e, name: a, projectName: l } }) {
  let n = t.ui.lost.has(e.decision), u = [a && l, ot.waitSays(e, t.needs(e))].filter(Boolean).join(" \xB7 "), i = /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    n ? "Your answer didn't get through. " : "",
    u
  ] });
  return /* @__PURE__ */ (0, z.jsx)(
    fl,
    {
      f: `line:${e.decision}`,
      "data-line": e.decision,
      href: `#now/${e.decision}`,
      current: t.ui.shown === e.decision,
      mark: fo(e),
      name: a || l,
      tone: n ? "bad" : "",
      why: Jw(e) ? /* @__PURE__ */ (0, z.jsx)(lm, { children: i }) : i
    }
  );
}
function K0({ context: t, row: e }) {
  return /* @__PURE__ */ (0, z.jsx)(
    fl,
    {
      sub: e.sub,
      f: `t:${e.flight.task}`,
      href: Z0(t, e.flight),
      mark: fo(null, e.stuck, e.stands),
      name: e.name,
      tone: e.stuck ? "bad" : "muted",
      why: [e.projectName, e.says].filter(Boolean).join(" \xB7 "),
      num: e.time || ""
    }
  );
}
function Q0({ view: t, id: e, label: a, done: l, total: n }) {
  return /* @__PURE__ */ (0, z.jsx)(io, { "data-f": e, done: l, total: n, label: n ? a : `${a}: what's lined up`, open: t.ui.open.has(e), onOpen: () => t.toggle(e) });
}
function X0(t, e) {
  let a = (n) => n.ticket || n.title, l = V0(`next:${t}`, e.map(a));
  return e.map((n) => {
    let u = l(a(n));
    return /* @__PURE__ */ (0, z.jsx)("li", { className: u === null ? void 0 : "just", "data-since": u === null ? void 0 : Date.now() - u, children: n.title }, a(n));
  });
}
function tT({ context: t, view: e, s: a, next: l }) {
  let n = new Map((t.now.done || []).map((o) => [o.task, o])), u = (a.finished || []).map((o) => ({ ...n.get(o.task), ...o })), i = a.state === "paused";
  return /* @__PURE__ */ (0, z.jsxs)("li", { className: "inside", children: [
    a.next.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: `${a.next.length} ${a.state === "planned" ? "not started" : "lined up"}` }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: l })
    ] }),
    u.length > 0 && /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: "Done" }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: u.map((o) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)($0, { context: t, one: o, f: `was:${o.ticket}` }) }, o.ticket)) })
    ] }),
    !t.down && a.state !== "planned" && /* @__PURE__ */ (0, z.jsxs)("p", { className: "acts", children: [
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `pause:${a.id}`, onClick: () => t.tell(() => ym.post(i ? "resume" : "pause", { stream: a.id })), children: i ? "Continue" : "Pause" }),
      ot.finishing(a) && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": `stopnow:${a.id}`, onClick: () => t.tell(() => ym.post("pause", { stream: a.id, now: !0 })), children: "Stop now" })
    ] })
  ] });
}
function eT({ context: t, view: e, group: a, row: l }) {
  if (l.type === "agent") return /* @__PURE__ */ (0, z.jsx)(K0, { context: t, row: l });
  let n = { why: l.says, tone: "muted" };
  if (l.type === "planning")
    return /* @__PURE__ */ (0, z.jsx)(fl, { f: `planning:${a.project}`, href: ot.talk(l.conversation), mark: fo(null, l.stuck), name: l.name, ...n, end: /* @__PURE__ */ (0, z.jsx)(io, {}) });
  if (l.type === "fixes") {
    let p = l.fixes, d = `in:fixes:${a.project}`, h = e.ui.open.has(d), b = X0(`fixes:${a.project}`, p.next);
    return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
      /* @__PURE__ */ (0, z.jsx)(
        fl,
        {
          f: `next:fixes:${a.project}`,
          "aria-expanded": h,
          onPress: () => e.toggle(d),
          mark: fo(null, l.stuck, l.stands),
          name: l.name,
          ...n,
          end: /* @__PURE__ */ (0, z.jsx)(Q0, { view: e, id: d, label: l.name, done: 0, total: 0 })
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
  let u = l.stream, i = `in:${u.id}`, o = u.planned ? [] : X0(u.id, u.next), { chat: c, plan: s } = t.now.opens[u.id] || {}, f = e.isBuild(u.id) ? e.planAt(a.project) : c ? ot.talk(c, s) : "";
  return /* @__PURE__ */ (0, z.jsxs)(z.Fragment, { children: [
    /* @__PURE__ */ (0, z.jsx)(
      fl,
      {
        f: `open:${u.id}`,
        href: f || void 0,
        onPress: f ? void 0 : () => e.firstChat(a.project, u.id),
        mark: fo(null, !1, l.stands),
        name: l.name,
        ...n,
        end: u.planned ? /* @__PURE__ */ (0, z.jsx)(io, {}) : /* @__PURE__ */ (0, z.jsx)(Q0, { view: e, id: i, label: u.title, done: u.done, total: u.total })
      }
    ),
    !u.planned && e.ui.open.has(i) && /* @__PURE__ */ (0, z.jsx)(tT, { context: t, view: e, s: u, next: o })
  ] });
}
var J0 = (t, e) => so(() => Es.receipt({ now: t.now, tell: t.tell, draw: t.draw, down: t.down, words: e.lineWords, undone: e.undone }));
function aT({ context: t, view: e }) {
  let { now: a } = t, l = ot.heading(a), n = ot.needs(a, [...t.kept.projects.values()]).find((o) => o.type === "wait"), u = ot.stuckAgents(a)[0], i = n ? `#now/${n.wait.decision}` : u ? Z0(t, u.flight) : "#now";
  return /* @__PURE__ */ (0, z.jsxs)("div", { className: "page-head", children: [
    /* @__PURE__ */ (0, z.jsx)("h1", { className: "headline", children: ot.waiting(a) ? /* @__PURE__ */ (0, z.jsxs)("a", { "data-f": "jump", className: "jump", href: i, children: [
      /* @__PURE__ */ (0, z.jsx)(ye, {}),
      l
    ] }) : l }),
    J0(t, e),
    /* @__PURE__ */ (0, z.jsxs)("p", { className: "asides", children: [
      a.done.length > 0 && /* @__PURE__ */ (0, z.jsx)("button", { type: "button", "data-f": "since", className: "link muted", "aria-expanded": e.ui.open.has("since"), onClick: () => e.toggle("since"), children: `${a.done.length} done since you left` }),
      a.decided.length > 0 && /* @__PURE__ */ (0, z.jsx)("a", { className: "link muted", href: "#decided", "data-f": "decided", children: `${a.decided.length} decided without you` })
    ] })
  ] });
}
var zs = ({ over: t, answers: e, boxes: a }) => /* @__PURE__ */ (0, z.jsx)(pm, { stacked: !0, answers: e, own: a.length > 0 && a, children: t.flat().some(Boolean) && /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: t }) }), lT = (t) => /* @__PURE__ */ (0, z.jsx)(vm, { children: t.map(({ f: e, word: a, head: l, said: n }) => /* @__PURE__ */ (0, z.jsxs)(
  gm,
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
function nT(t, e) {
  let { ui: a } = e, { now: l } = t;
  if (!a.shown) return null;
  let n = l.waits.find((i) => i.decision === a.shown), u = !n && ws?.shown === a.shown && l.waits.find((i) => i.kind === "work" && i.task === ws.task);
  if (u) {
    let i = ws.shown;
    return queueMicrotask(() => {
      a.shown === i && location.replace(`#now/${u.decision}`);
    }), null;
  }
  return n?.kind === "work" && (ws = { shown: a.shown, task: n.task }), !n && a.answering !== a.shown && queueMicrotask(() => {
    a.shown && !t.now.waits.some((i) => i.decision === a.shown) && /^#now\//.test(location.hash) && location.replace("#now");
  }), n || null;
}
function uT(t, e, a) {
  Ts.id !== a.decision && (Ts = { id: a.decision, at: Date.now() }, setTimeout(t.draw, q0));
  let l = Date.now() - Ts.at < q0 ? "settling" : void 0, n = t.kept.projects.get(a.project)?.name || "", [u, i] = so(() => Es.card(a, { ...e.forPanel(), pinned: zs, found: (s) => lT(s) })), o = sl() && J0(t, e), c = o && o.props.children ? o : null;
  return /* @__PURE__ */ (0, z.jsxs)(ce, { title: [n, a.title].filter(Boolean).join(", "), onClose: () => {
    location.hash = "#now";
  }, foot: /* @__PURE__ */ (0, z.jsx)("div", { className: l, children: i }), children: [
    c,
    /* @__PURE__ */ (0, z.jsx)("div", { className: "ae-look", children: u }),
    a.kind === "merge" && a.task && /* @__PURE__ */ (0, z.jsx)("a", { className: "link", href: ot.merging(a.task), "data-f": "mergesteps", children: "Read its steps" })
  ] }, a.decision);
}
function W0({ context: t, view: e }) {
  let { now: a, kept: l, down: n } = t, { ui: u } = e, i = [...l.projects.values()], o = ot.needs(a, i), c = nT(t, e);
  c || (Ts = { id: "", at: 0 });
  for (let f of a.projects) f.fixes || V0(`next:fixes:${f.project}`, []);
  let s = ot.held(a);
  return /* @__PURE__ */ (0, z.jsxs)(Qe, { name: "now", side: se, bar: qa, kind: "now", usual: "half", opened: c && uT(t, e, c), head: /* @__PURE__ */ (0, z.jsx)("h1", { children: "Now" }), children: [
    n && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.refused || "ae isn't running. This is how it was." }),
    /* @__PURE__ */ (0, z.jsx)(aT, { context: t, view: e }),
    !n && s && /* @__PURE__ */ (0, z.jsx)("p", { className: "held", role: "status", children: s }),
    u.problem && u.problem !== u.refused && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", children: u.problem }),
    u.hint && !u.shown && /* @__PURE__ */ (0, z.jsx)("p", { className: "trouble", role: "alert", children: u.hint }),
    u.open.has("since") && /* @__PURE__ */ (0, z.jsx)("div", { className: "since-list", children: ot.doneBy(a).map((f) => /* @__PURE__ */ (0, z.jsxs)("section", { children: [
      /* @__PURE__ */ (0, z.jsx)("h3", { children: f.name }),
      /* @__PURE__ */ (0, z.jsx)("ul", { children: f.done.map((p) => /* @__PURE__ */ (0, z.jsx)("li", { children: /* @__PURE__ */ (0, z.jsx)($0, { context: t, one: p, f: `pop:${p.task}` }) }, p.task)) })
    ] }, f.name)) }),
    o.length > 0 && /* @__PURE__ */ (0, z.jsx)(be, { title: "Waits for you", children: o.map((f) => f.type === "wait" ? /* @__PURE__ */ (0, z.jsx)(Pw, { view: e, row: f }, f.wait.decision) : /* @__PURE__ */ (0, z.jsx)(K0, { context: t, row: f }, f.flight.task)) }),
    ot.rows(a, i).map((f) => /* @__PURE__ */ (0, z.jsx)(be, { title: f.name, children: f.rows.map((p) => /* @__PURE__ */ (0, z.jsx)(eT, { context: t, view: e, group: f, row: p }, `${p.type}:${p.stream?.id || p.flight?.task || p.conversation || ""}`)) }, f.project)),
    l.projects.size ? !a.projects.length && !a.waits.length && !a.planned.length && /* @__PURE__ */ (0, z.jsx)("p", { className: "muted", children: "Nothing is under way." }) : /* @__PURE__ */ (0, z.jsxs)("div", { className: "empty", children: [
      /* @__PURE__ */ (0, z.jsx)("h2", { children: "A project is where work begins." }),
      /* @__PURE__ */ (0, z.jsx)("button", { type: "button", className: "btn", "data-f": "firstproject", onClick: t.newProject, children: "New project" })
    ] })
  ] });
}

// screens/chat.jsx
var De = O(R(), 1), bm = (t, e = "ae-look") => /* @__PURE__ */ (0, De.jsx)(Wl, { className: e, build: () => t });
function F0({ view: t }) {
  let { beside: e } = t, a = e && (e.answering ? /* @__PURE__ */ (0, De.jsx)(ce, { title: "To answer", actions: e.answering.shut, foot: e.answering.foot, children: e.answering.read }, "answering") : /* @__PURE__ */ (0, De.jsx)("aside", { className: "pane", children: /* @__PURE__ */ (0, De.jsx)("div", { className: "ae-look hosted", children: /* @__PURE__ */ (0, De.jsx)(Wl, { className: e.className, build: () => e.nodes }) }) }, e.key));
  return /* @__PURE__ */ (0, De.jsx)(
    oo,
    {
      name: t.name,
      side: se,
      title: t.title,
      from: t.from,
      tabs: t.tabs,
      actions: t.actions,
      onBack: t.onBack,
      banner: bm(t.banner),
      top: /* @__PURE__ */ (0, De.jsxs)(De.Fragment, { children: [
        bm(t.top),
        t.pictured && bm(t.pictured, "ae-look pictured")
      ] }),
      below: /* @__PURE__ */ (0, De.jsxs)(De.Fragment, { children: [
        t.asks,
        /* @__PURE__ */ (0, De.jsx)(Wl, { className: "below-box", build: () => t.box })
      ] }),
      pane: a,
      size: e?.size,
      onPane: t.onPane,
      answering: !!e?.answering,
      children: t.talk
    }
  );
}

// screens/chats.jsx
var Ot = O(R(), 1), I0 = ({ f: t, name: e, tail: a, needs: l, href: n, make: u }) => /* @__PURE__ */ (0, Ot.jsx)(
  fl,
  {
    f: t,
    href: n || void 0,
    onPress: u,
    needs: l,
    mark: l && /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
      /* @__PURE__ */ (0, Ot.jsx)(ye, {}),
      /* @__PURE__ */ (0, Ot.jsx)("span", { className: "unseen", children: "waits for you" })
    ] }),
    name: e,
    why: "",
    num: a || void 0
  },
  t
);
function P0({ context: t, view: e }) {
  let { projects: a, finished: l } = e.list(), n = e.form(), u = e.isOpen();
  return /* @__PURE__ */ (0, Ot.jsxs)(Qe, { name: "chats", side: se, bar: qa, head: /* @__PURE__ */ (0, Ot.jsx)("h1", { children: "Chats" }), banner: ua(t), children: [
    a.map(({ p: i, rows: o }) => /* @__PURE__ */ (0, Ot.jsxs)(
      be,
      {
        title: /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
          /* @__PURE__ */ (0, Ot.jsx)("a", { className: "link", "data-f": `name:${i.id}`, href: e.planAt(i.id), children: i.name }),
          e.needs(i.id) && /* @__PURE__ */ (0, Ot.jsx)(ye, {})
        ] }),
        acts: /* @__PURE__ */ (0, Ot.jsx)("button", { type: "button", className: "icon-btn", "data-f": `menu:${i.id}`, "aria-label": `${i.name} menu`, onClick: () => e.menu(i.id), children: "\u2026" }),
        children: [
          o.map(I0),
          e.healthAt(i.id) && /* @__PURE__ */ (0, Ot.jsx)(fl, { f: `sidehealth:${i.id}`, href: e.healthAt(i.id), name: "Health", why: "", num: "slow tests" })
        ]
      },
      i.id
    )),
    /* @__PURE__ */ (0, Ot.jsx)("div", { className: "ae-look", children: n && /* @__PURE__ */ (0, Ot.jsx)(Wl, { build: () => n }) }),
    l.length > 0 && /* @__PURE__ */ (0, Ot.jsxs)(Ot.Fragment, { children: [
      /* @__PURE__ */ (0, Ot.jsx)("button", { type: "button", className: "link muted", "data-f": "finished", "aria-expanded": u, onClick: e.toggle, children: `Finished, ${l.length}` }),
      u && /* @__PURE__ */ (0, Ot.jsx)(be, { children: l.map(I0) })
    ] }),
    /* @__PURE__ */ (0, Ot.jsx)(be, { children: /* @__PURE__ */ (0, Ot.jsx)(fl, { f: "settings", href: "#settings", name: "Settings", why: "", num: e.trouble() || void 0 }) })
  ] });
}

// screens/decided.jsx
import * as Nm from "../../api.js";
import { draft as iT, drafts as oT } from "../../kit.js";
import * as dl from "../now-rules.js";
var W = O(R(), 1), Il = { kept: 0, undone: 0 }, Qu = [], rl = null, ro = "", mo = "#decided", Sm = (t) => `${mo}/${encodeURIComponent(t)}`;
function t1() {
  Il.kept = Il.undone = Qu.length = 0, rl = null, ro = "";
}
function e1({ context: t, at: e }) {
  let { now: a, kept: l } = t, n = t.down, u = a?.decided || [], i = u.find((r) => r.id === e.id);
  i?.id === ro && (ro = ""), i && rl?.id !== i.id && (rl = { id: i.id, since: Date.now() }), e.id && e.id !== ro && a && !i && queueMicrotask(() => {
    t.now && !t.now.decided.some((r) => r.id === e.id) && location.hash === Sm(e.id) && La(t, mo);
  });
  let o = () => !n && (!rl || dl.settled(rl.since, Date.now())), c = (r) => {
    r.repeat && (r.key === "Enter" || r.key === " ") && r.preventDefault();
  }, s = (r) => () => {
    o() && (rl && (rl.since = Date.now()), t.tell(r));
  }, f = (r) => Fl(t, mo, Sm(r)), p = (r, v) => s(async () => {
    let y = u.map((A) => A.id), k = y.indexOf(r[0].id);
    for (let A of r)
      await Nm.post("look_over", { decided: A.id, how: v }), Il[v] += 1, v === "kept" && Qu.push(A.id);
    if (!e.id || location.hash !== Sm(e.id)) return;
    let H = new Set(r.map((A) => A.id)), B = [...y.slice(k + 1), ...y.slice(0, k)].find((A) => !H.has(A));
    B ? f(B) : La(t, mo);
  }), d = s(async () => {
    let r = Qu[Qu.length - 1];
    await Nm.post("look_over", { decided: r, how: "again" }), Qu.pop(), Il.kept -= 1, ro = r, f(r);
  }), h = (r, v, y, k) => /* @__PURE__ */ (0, W.jsx)(C, { "data-f": r, variant: v, disabled: n, onKeyDown: c, onClick: k, children: y }), b = Qu.length > 0 && /* @__PURE__ */ (0, W.jsx)(gt, { "data-f": "oneBack", disabled: n, onKeyDown: c, onClick: d, children: "Back to the one before" }), T = u.filter((r) => !r.undoing), U = Il.kept + Il.undone, m = null;
  if (i) {
    let r = dl.preview(a, i), v = l.projects.get(i.project)?.name || "", y = i.chat ? /* @__PURE__ */ (0, W.jsx)("a", { className: "btn", href: dl.talk(i.chat), "data-f": `talk:${i.id}`, onClick: () => iT(i.chat, dl.aboutDecided(i.what, oT[i.chat])), children: "Talk about it" }) : h(`talk:${i.id}`, void 0, "Talk about it", () => {
      o() && (rl && (rl.since = Date.now()), t.start(i.project, a.opens[i.stream] ? i.stream : void 0, { words: dl.aboutDecided(i.what) }));
    });
    m = /* @__PURE__ */ (0, W.jsxs)(
      ce,
      {
        title: i.what,
        onClose: () => La(t, mo),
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
            /* @__PURE__ */ (0, W.jsx)("ol", { children: r.tickets.map((k, H) => /* @__PURE__ */ (0, W.jsxs)("li", { className: k.added ? "added" : void 0, children: [
              k.title,
              k.added && /* @__PURE__ */ (0, W.jsx)("em", { children: "added" })
            ] }, H)) })
          ] }),
          i.undoing && /* @__PURE__ */ (0, W.jsx)("p", { children: `Undo didn't finish, so work on this ticket waits. ${i.undo ? "Press Undo again, or Keep." : "Keep lets it go on."}` }),
          /* @__PURE__ */ (0, W.jsx)("p", { className: "muted", children: i.undo ? "Nothing is deleted: a dropped ticket keeps its text." : "ae can't undo this one safely by itself. Talk about it to change it." })
        ]
      },
      i.id
    );
  }
  return /* @__PURE__ */ (0, W.jsxs)(
    Qe,
    {
      name: "decided",
      side: se,
      bar: qa,
      kind: "decided",
      usual: "half",
      banner: ua(t),
      opened: m,
      head: /* @__PURE__ */ (0, W.jsxs)(W.Fragment, { children: [
        /* @__PURE__ */ (0, W.jsx)("a", { className: "back narrow-only", href: "#now", "data-f": "back", "aria-label": "Back to Now", children: "\u2039" }),
        /* @__PURE__ */ (0, W.jsx)("h1", { children: "Decided without you" })
      ] }),
      children: [
        t.hinted && !(sl() && i) && /* @__PURE__ */ (0, W.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        u.length > 0 ? /* @__PURE__ */ (0, W.jsx)(be, { title: `${u.length} left`, children: u.map((r) => /* @__PURE__ */ (0, W.jsx)(Ae, { id: r.id, name: r.what, why: l.projects.get(r.project)?.name || "", tone: "muted", "data-f": `decided:${r.id}`, current: r.id === e.id, onOpen: () => f(r.id) }, r.id)) }) : a && /* @__PURE__ */ (0, W.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, W.jsx)("h2", { children: U ? "That was all of it" : "Nothing to look over" }),
          U > 0 && /* @__PURE__ */ (0, W.jsx)("p", { children: `${Il.kept} kept, ${Il.undone} undone.` }),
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
var Cs = O(jt(), 1);
import { about as sT, facts as fT, hundredths as l1, limitOf as rT, PARTS as ks, roughly as wm, SAYS as n1, sizeOf as dT, WRONG_LIMIT as a1 } from "../../health-rules.js";
import * as Y from "../health.js";
import { say as mT } from "../../kit.js";
import { many as qn } from "../../rules.js";
var S = O(R(), 1), Tm = { tests: "Tests", time: "Where the time goes", trees: "Worktrees" }, Em = (t, e) => `#health/${encodeURIComponent(t)}${e ? `/${e}` : ""}`, Pl = (t) => /* @__PURE__ */ (0, S.jsx)("p", { className: "muted", children: t }), Os = (t) => /* @__PURE__ */ (0, S.jsxs)("p", { className: "muted", children: [
  /* @__PURE__ */ (0, S.jsx)(il, {}),
  " ",
  t
] });
function hT({ all: t }, e) {
  return t ? t.wrong ? { why: "It couldn't be worked out.", mark: /* @__PURE__ */ (0, S.jsx)(ol, {}) } : t.says?.length ? { why: n1[t.says[0].what](t.says[0], t, Y.took)[0], mark: /* @__PURE__ */ (0, S.jsx)(ol, { label: "slow tests" }), tone: "bad" } : { why: t.runs.length ? `${Y.took(t.middle)} in the middle of the last ${qn(t.runs.length, "run")}` : "Not run to the end here yet" } : { why: e ? "ae isn't running." : "Working it out.", mark: e ? null : /* @__PURE__ */ (0, S.jsx)(il, {}) };
}
function pT({ all: t }) {
  let e = t && !t.wrong ? Object.values(t.share).reduce((l, n) => l + n, 0) : 0;
  if (!t || t.wrong) return { why: "" };
  if (!t.pieces || !e) return { why: "Nothing merged here yet" };
  let a = l1(ks.map(([l]) => t.share[l]), e);
  return { why: ks.map(([, l], n) => [l, a[n]]).sort((l, n) => n[1] - l[1]).slice(0, 2).map(([l, n]) => `${l} ${n}%`).join(", ") };
}
function vT({ trees: t, clearing: e }) {
  if (e) return { why: `Clearing ${qn(e, "worktree")}.`, mark: /* @__PURE__ */ (0, S.jsx)(il, {}) };
  if (!t) return { why: "Open to look" };
  if (t.wrong) return { why: "They couldn't be looked at.", mark: /* @__PURE__ */ (0, S.jsx)(ol, {}) };
  let a = t.worktrees.filter((l) => !l.why).length;
  return { why: t.worktrees.length ? `${qn(t.worktrees.length, "worktree")}, ${a} can go` : "None" };
}
var gT = { tests: hT, time: pT, trees: vT }, Xu = 320, Vu = 56, xn = 5;
function yT({ runs: t, limit: e }) {
  let a = t.map((o) => o.seconds), l = Math.max(...a, e || 0) || 1, n = (Xu - 2 * xn) / Math.max(1, t.length - 1), u = (o) => (xn + (t.length > 1 ? o * n : Xu - 2 * xn)).toFixed(1), i = (o) => (Vu - xn - o / l * (Vu - 2 * xn)).toFixed(1);
  return /* @__PURE__ */ (0, S.jsxs)("svg", { className: "spark", viewBox: `0 0 ${Xu} ${Vu}`, role: "img", "aria-label": `${qn(t.length, "run")}, from ${Y.took(Math.min(...a))} to ${Y.took(Math.max(...a))}. The last took ${Y.took(a.at(-1))}.`, children: [
    /* @__PURE__ */ (0, S.jsx)("line", { className: "floor", x1: "0", x2: Xu, y1: Vu - xn, y2: Vu - xn }),
    e > 0 && /* @__PURE__ */ (0, S.jsx)("line", { className: "limit", x1: "0", x2: Xu, y1: i(e), y2: i(e) }),
    /* @__PURE__ */ (0, S.jsx)("polyline", { points: a.map((o, c) => `${u(c)},${i(o)}`).join(" ") }),
    /* @__PURE__ */ (0, S.jsx)("circle", { cx: u(t.length - 1), cy: i(a.at(-1)), r: "4" }),
    a.map((o, c) => /* @__PURE__ */ (0, S.jsx)("rect", { className: "hit", x: (u(c) - n / 2).toFixed(1), y: "0", width: Math.min(n, Xu).toFixed(1), height: Vu, children: /* @__PURE__ */ (0, S.jsx)("title", { children: `${Y.took(o)}, run ${c + 1} of ${t.length}` }) }, c))
  ] });
}
function bT({ context: t, project: e, limit: a, typed: l }) {
  let n = l ?? (a || "");
  return /* @__PURE__ */ (0, S.jsxs)("form", { className: "inline-form", onSubmit: (u) => {
    u.preventDefault();
    let i = rT(String(n).trim());
    i ? Y.setLimit(e, i) : (Y.ui.limitWrong = e, mT(a1), t.draw());
  }, children: [
    /* @__PURE__ */ (0, S.jsx)("label", { htmlFor: "testlimit", children: "Your limit for a run, in seconds" }),
    /* @__PURE__ */ (0, S.jsx)("input", { className: "field", type: "text", inputMode: "numeric", autoComplete: "off", id: "testlimit", "data-f": "testlimit", value: n, onChange: (u) => {
      Y.type(e, u.target.value), t.draw();
    } }),
    /* @__PURE__ */ (0, S.jsx)(C, { type: "submit", disabled: t.down, children: a ? "Change it" : "Set it" }),
    a > 0 && /* @__PURE__ */ (0, S.jsx)(C, { variant: "quiet", "data-f": "nolimit", disabled: t.down, onClick: () => Y.setLimit(e, 0), children: "No limit" }),
    Y.ui.limitWrong === e && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: a1 })
  ] });
}
function ST({ context: t, project: e, all: a, typed: l }) {
  let { runs: n, limit: u } = a, i = n.map((c) => c.seconds), o = Y.ui.shownRuns === e;
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    a.says?.length > 0 && /* @__PURE__ */ (0, S.jsxs)("div", { className: "lp-says", children: [
      a.says.map((c) => {
        let [s, f] = n1[c.what](c, a, Y.took);
        return /* @__PURE__ */ (0, S.jsxs)("p", { children: [
          /* @__PURE__ */ (0, S.jsx)("b", { children: s }),
          f
        ] }, c.what);
      }),
      /* @__PURE__ */ (0, S.jsx)(C, { "data-f": "askhealth", disabled: t.down, onClick: () => Y.haveLookedInto(e, a), children: "Have the lead look into it" })
    ] }),
    n.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsxs)("p", { children: [
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(a.middle) }),
        ` is the middle of the last ${qn(n.length, "run")}, and the average is `,
        /* @__PURE__ */ (0, S.jsx)("b", { children: Y.took(a.average) }),
        "."
      ] }),
      /* @__PURE__ */ (0, S.jsx)(yT, { runs: n, limit: u }),
      Pl(`First ${Y.took(i[0])}, last ${Y.took(i.at(-1))}, fastest ${Y.took(Math.min(...i))}, slowest ${Y.took(Math.max(...i))}.${u ? ` The dashed line is your limit, ${Y.took(u)}.` : ""}`),
      /* @__PURE__ */ (0, S.jsxs)("div", { children: [
        /* @__PURE__ */ (0, S.jsxs)(gt, { muted: !0, "data-f": "eachrun", "aria-expanded": o, onClick: () => {
          Y.ui.shownRuns = o ? "" : e, t.draw();
        }, children: [
          "Each run",
          /* @__PURE__ */ (0, S.jsx)(_e, {})
        ] }),
        o && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
          Pl("Only ae's own runs that passed, as one that fails can end at once."),
          /* @__PURE__ */ (0, S.jsx)("ul", { className: "runs", children: [...i].reverse().map((c, s) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
            /* @__PURE__ */ (0, S.jsx)("span", { children: s ? `${s + 1} runs ago` : "the last" }),
            /* @__PURE__ */ (0, S.jsx)("span", { children: Y.took(c) })
          ] }, s)) })
        ] })
      ] })
    ] }) : Pl("ae hasn't run them to the end here yet, or they never passed."),
    /* @__PURE__ */ (0, S.jsx)(bT, { context: t, project: e, limit: u, typed: l })
  ] });
}
function NT({ all: { share: t, pieces: e } }) {
  let a = Object.values(t).reduce((n, u) => n + u, 0);
  if (!e || !a) return Pl("Nothing was merged here yet that ae kept all the times of.");
  let l = l1(ks.map(([n]) => t[n]), a);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("p", { children: e > 1 ? `The last ${e} merged pieces of work, from proposed to merged. They took ${wm(a / e)} on average.` : `The one merged piece of work, from proposed to merged. It took ${wm(a)}.` }),
    /* @__PURE__ */ (0, S.jsx)("ul", { className: "shares", children: ks.map(([n, u], i) => /* @__PURE__ */ (0, S.jsxs)("li", { children: [
      /* @__PURE__ */ (0, S.jsx)("span", { children: u }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "meter", "aria-hidden": "true", children: /* @__PURE__ */ (0, S.jsx)("i", { style: { width: `${t[n] / a * 100}%` } }) }),
      /* @__PURE__ */ (0, S.jsx)("span", { children: `${l[i]}%` }),
      /* @__PURE__ */ (0, S.jsx)("span", { className: "muted", children: wm(t[n] / e) })
    ] }, n)) }),
    Pl("Only work that ae kept all the times of. Each moment counts once.")
  ] });
}
function wT({ context: t, project: e, one: a, on: l, looking: n }) {
  let u = /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    /* @__PURE__ */ (0, S.jsx)("small", { children: fT(a) }),
    /* @__PURE__ */ (0, S.jsx)("small", { id: `about-${a.id}`, children: a.why || sT(a) })
  ] });
  return a.why ? /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)("b", { children: a.name }),
    u
  ] }) : /* @__PURE__ */ (0, S.jsxs)("li", { children: [
    /* @__PURE__ */ (0, S.jsx)(
      aa,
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
function TT({ context: t, project: e, going: a }) {
  let l = a.length === 1, n = a.filter((o) => o.branch_goes), u = a.some((o) => o.origin_goes), i = n.length ? ` ${l ? "Its branch goes" : n.length < a.length ? "The branches named above as going go" : "Their branches go"} too${u ? ", for merged ones also on GitHub" : ""}.` : "";
  return /* @__PURE__ */ (0, S.jsxs)(na, { label: "Delete them?", children: [
    /* @__PURE__ */ (0, S.jsxs)("p", { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: `Delete ${l ? "this folder" : `these ${a.length} folders`} for good? ` }),
      `${a.map((o) => o.name).join(", ")}, with all that's in ${l ? "it" : "them"}, also what git ignores.${i}`
    ] }),
    /* @__PURE__ */ (0, S.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, S.jsx)(C, { "data-f": "nevermind", onClick: () => {
        Y.ui.sure = "", t.draw(), Y.focus("cleartrees");
      }, children: "Never mind" }),
      /* @__PURE__ */ (0, S.jsx)(C, { "data-f": "clearsure", disabled: t.down, onClick: () => Y.clear(e, a.map((o) => o.id)), children: l ? "Delete it" : "Delete them" })
    ] })
  ] });
}
function ET({ context: t, project: e, trees: a, looking: l, clearing: n, came: u, ticked: i }) {
  let o = u && /* @__PURE__ */ (0, S.jsx)("ul", { className: "bullets", children: u.map((m) => /* @__PURE__ */ (0, S.jsx)("li", { children: m }, m)) });
  if (n) return Os(`Clearing ${qn(n, "worktree")}. ae looks at each again first.`);
  if (!a) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    Os("Looking at each, and asking GitHub what's merged. That can take a minute.")
  ] });
  let c = l ? Os("Looking again.") : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(gt, { "data-f": "treesagain", disabled: t.down, onClick: () => Y.lookAgain(e), children: "Look again" }) });
  if (a.wrong) return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: `They couldn't be looked at. ${a.wrong}` }),
    c
  ] });
  let { worktrees: s, problems: f } = a, p = s.filter((m) => !m.why), d = s.filter((m) => m.why), h = s.reduce((m, r) => m + r.size, 0), b = s.every((m) => m.whole), T = p.filter((m) => i.has(m.id)), U = (m) => /* @__PURE__ */ (0, S.jsx)(wT, { context: t, project: e, one: m, on: i, looking: l }, m.id);
  return /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
    o,
    /* @__PURE__ */ (0, S.jsx)("p", { children: s.length ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("b", { children: qn(s.length, "worktree") }),
      `, ${dT(h, b)}${b || h >= 1e6 ? " together" : ""}. ${p.length ? `${p.length} can go.` : "None can go now."}`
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
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: p.map(U) }),
      Y.ui.sure === e && T.length ? /* @__PURE__ */ (0, S.jsx)(TT, { context: t, project: e, going: T }) : /* @__PURE__ */ (0, S.jsx)("p", { children: /* @__PURE__ */ (0, S.jsx)(C, { "data-f": "cleartrees", disabled: t.down || !T.length || l, onClick: () => {
        Y.ui.sure = e, t.draw(), Y.focus("nevermind");
      }, children: T.length ? `Clear the ${T.length} ticked` : "Nothing is ticked" }) }),
      Pl("One with a commit that isn't on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that's in there first.")
    ] }),
    d.length > 0 && /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("h3", { className: "sub", children: "These can't be cleared here" }),
      /* @__PURE__ */ (0, S.jsx)("ul", { className: "removable", children: d.map(U) })
    ] })
  ] });
}
function u1({ context: t, at: e, back: a }) {
  let l = t.kept.projects.get(e.project), n = [...t.kept.projects.values()].filter((f) => Y.withRepo(f) || f.id === e.project), u = l && Tm[e.open] ? e.open : "";
  l && queueMicrotask(() => Y.wanted(e.project, !0));
  let i = () => La(t, Em(e.project));
  u !== "trees" && (Y.ui.sure = "");
  let o = (0, Cs.useRef)(null);
  (0, Cs.useEffect)(() => {
    if (!l) return;
    let f = o.current;
    o.current = { project: e.project, part: u }, !u && !f?.part && f?.project !== e.project && document.querySelector(`#screens [data-row="${e.project}/trees"]`)?.scrollIntoView?.({ block: "nearest" });
  }, [e.project, u, !!l]);
  let c = u && Y.of(e.project), s = null;
  if (u) {
    let { all: f } = c, p = u === "trees" ? /* @__PURE__ */ (0, S.jsx)(ET, { context: t, project: e.project, ...c }) : t.down && (!f || f.wrong) ? Pl("ae isn't running.") : f ? f.wrong ? /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
      /* @__PURE__ */ (0, S.jsx)("p", { children: `It couldn't be worked out. ${f.wrong}` }),
      /* @__PURE__ */ (0, S.jsx)(C, { variant: "go", "data-f": "healthagain", disabled: t.down, onClick: () => Y.again(e.project), children: "Try again" })
    ] }) : u === "tests" ? /* @__PURE__ */ (0, S.jsx)(ST, { context: t, project: e.project, all: f, typed: c.typed }) : /* @__PURE__ */ (0, S.jsx)(NT, { all: f }) : Os("Working it out.");
    s = /* @__PURE__ */ (0, S.jsxs)(ce, { title: Tm[u], aside: l.name, onClose: i, children: [
      t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
      p
    ] }, `${e.project}/${u}`);
  }
  return /* @__PURE__ */ (0, S.jsxs)(
    Qe,
    {
      name: "health",
      side: se,
      bar: qa,
      kind: "health",
      usual: "half",
      banner: ua(t),
      opened: s,
      head: /* @__PURE__ */ (0, S.jsxs)(S.Fragment, { children: [
        /* @__PURE__ */ (0, S.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "hback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, S.jsx)("h1", { tabIndex: -1, children: "Health" })
      ] }),
      children: [
        !l && t.ready && Pl("This project isn't here."),
        !u && t.hinted && /* @__PURE__ */ (0, S.jsx)("p", { className: "trouble", role: "alert", children: t.hinted }),
        n.map((f) => {
          let p = Y.of(f.id);
          return /* @__PURE__ */ (0, S.jsx)(be, { title: f.name, children: Object.entries(Tm).map(([d, h]) => {
            let b = gT[d](p, t.down);
            return /* @__PURE__ */ (0, S.jsx)(
              Ae,
              {
                id: `${f.id}/${d}`,
                name: h,
                why: b.why,
                tone: b.tone || "muted",
                mark: b.mark,
                "data-f": `health:${f.id}:${d}`,
                current: f.id === e.project && d === u,
                onOpen: () => Fl(t, Em(e.project), Em(f.id, d))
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
import * as c1 from "../../api.js";
import { draft as pa, drafts as fe, say as s1 } from "../../kit.js";
import { route as zT } from "../chat-rules.js";
import { talk as OT } from "../now-rules.js";
var V = O(R(), 1), po = "new", _s = "new:where", ho = "new:tries", Zu = "new:for", zm = "new:mode", en = {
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
}, kT = [
  ["Shape", [["feature", "New feature", "Talk it through, approve a design, then it's built."]]],
  ["Improve", [["walk", "App walkthrough", "Point at what's wrong with your app, and pick what to change."], ["repo", "Repo review", "Find old history the repo doesn't need, and pick what goes."]]],
  ["Fix", [["bug", "Quick bug fix", "Find why, fix it, try it."]]],
  ["Steer", []]
], ha = !1, tn = "", vo = !1, an = "", go = "", Om = !1;
async function f1(t, e, a, l, n) {
  ha = !0, t.draw();
  let u = JSON.stringify(l), i = fe[ho]?.[u] || crypto.randomUUID();
  pa(ho, { ...fe[ho], [u]: i });
  let o, c = await t.tell(async () => {
    o = await c1.post(e, { ...a, once: i }), t.merge({ conversations: [o] });
  });
  if (ha = !1, c) {
    let { [u]: s, ...f } = fe[ho] || {};
    pa(ho, Object.keys(f).length ? f : ""), n();
  }
  t.draw(), c && zT(location.hash).view === "new" && (location.hash = OT(o.id));
}
var r1 = (t) => t.kept.projects.has(fe[_s]) ? fe[_s] : [...t.kept.projects.keys()][0] || "";
async function i1(t) {
  let e = String(fe[po] || "").trim(), a = r1(t);
  if (!(ha || !a)) {
    if (go = "words", vo = !e, vo) {
      t.draw(), s1("There's nothing in it yet."), km();
      return;
    }
    pa(_s, a), await f1(t, "start_chat", { project: a, words: e }, [a, e], () => pa(po, ""));
  }
}
async function o1(t, e) {
  let a = String(fe[en[e].words] || "").trim() || en[e].otherwise || "", l = t.kept.projects.has(fe[Zu]) ? fe[Zu] : "", n = e === "bug" && fe[zm] || "prove";
  if (!ha) {
    if (go = e, an = !l && "Choose a project." || !a && en[e].none || "", an) {
      t.draw(), s1(an), document.getElementById(`new-${l ? "what" : "project"}-${e}`)?.focus();
      return;
    }
    await f1(t, "start_flow", { project: l, kind: e, words: a, mode: n }, e === "bug" ? [e, n, l, a] : [e, l, a], () => {
      pa(en[e].words, ""), pa(Zu, ""), tn = "";
    });
  }
}
function CT({ context: t, kind: e, told: a }) {
  let l = en[e], n = fe[zm] || "prove", u = t.kept.projects.has(fe[Zu]) ? fe[Zu] : "", i = (o, c, s) => /* @__PURE__ */ (0, V.jsx)(aa, { radio: !0, name: "new-mode", value: o, hint: s, checked: n === o, disabled: ha, onChange: () => {
    pa(zm, o), t.draw();
  }, children: c });
  return /* @__PURE__ */ (0, V.jsxs)("form", { className: "setup", onSubmit: (o) => {
    o.preventDefault(), o1(t, e);
  }, children: [
    /* @__PURE__ */ (0, V.jsx)("label", { htmlFor: `new-project-${e}`, children: "Project" }),
    /* @__PURE__ */ (0, V.jsxs)("select", { className: "field", id: `new-project-${e}`, value: u, disabled: ha, onChange: (o) => {
      pa(Zu, o.target.value), an = "", t.draw();
    }, children: [
      /* @__PURE__ */ (0, V.jsx)("option", { value: "", children: "Choose a project" }),
      [...t.kept.projects.values()].map((o) => /* @__PURE__ */ (0, V.jsx)("option", { value: o.id, children: o.name }, o.id))
    ] }),
    /* @__PURE__ */ (0, V.jsx)("label", { htmlFor: `new-what-${e}`, children: l.ask }),
    /* @__PURE__ */ (0, V.jsx)(
      uo,
      {
        rows: 2,
        id: `new-what-${e}`,
        placeholder: l.hint,
        value: fe[l.words] || "",
        readOnly: ha,
        onChange: (o) => {
          pa(l.words, o), an = "", t.draw();
        },
        onKeyDown: (o) => {
          o.key !== "Enter" || o.shiftKey || o.nativeEvent?.isComposing || sl() || (o.preventDefault(), o.repeat || o1(t, e));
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
    /* @__PURE__ */ (0, V.jsx)("div", { className: "acts", children: /* @__PURE__ */ (0, V.jsx)(C, { type: "submit", variant: "go", "aria-disabled": ha, children: "Start" }) })
  ] });
}
function d1({ context: t, back: e }) {
  let a = [...t.kept.projects.values()], l = t.hinted || (t.down ? "ae isn't running. What you wrote is kept." : ""), n = !!tn && go === tn, u = vo && "There's nothing in it yet." || (n ? "" : l), i = /* @__PURE__ */ (0, V.jsx)(ce, { title: "Flows", children: kT.map(([o, c]) => /* @__PURE__ */ (0, V.jsxs)("section", { className: "kind-row", children: [
    /* @__PURE__ */ (0, V.jsx)("h2", { children: o }),
    /* @__PURE__ */ (0, V.jsx)("div", { children: c.length ? c.map(([s, f, p]) => /* @__PURE__ */ (0, V.jsxs)("div", { children: [
      /* @__PURE__ */ (0, V.jsxs)(
        "button",
        {
          type: "button",
          className: "choice",
          "data-f": `flow:${s}`,
          disabled: !(s in en) || !a.length,
          "aria-expanded": s in en ? tn === s : void 0,
          onClick: () => {
            tn = tn === s ? "" : s, an = "", t.draw();
          },
          children: [
            /* @__PURE__ */ (0, V.jsxs)("b", { children: [
              f,
              !(s in en) && /* @__PURE__ */ (0, V.jsx)("em", { className: "muted", children: " Later" })
            ] }),
            /* @__PURE__ */ (0, V.jsx)("span", { children: p })
          ]
        }
      ),
      tn === s && /* @__PURE__ */ (0, V.jsx)(CT, { context: t, kind: s, told: go === s ? an || (n ? l : "") : "" })
    ] }, s)) : /* @__PURE__ */ (0, V.jsx)("p", { className: "muted", children: "No flow here yet. Say it in your own words." }) })
  ] }, o)) });
  return /* @__PURE__ */ (0, V.jsxs)(
    oo,
    {
      name: "new",
      side: se,
      title: "New",
      kind: "writeup",
      onBack: e,
      banner: ua(t),
      pane: i,
      paneNames: ["Say it", "Pick a flow"],
      onPane: Om,
      onTurn: (o) => {
        Om = o, t.draw();
      },
      below: ({ size: o }) => /* @__PURE__ */ (0, V.jsxs)(V.Fragment, { children: [
        o === "full" && (t.now ? u : l) && /* @__PURE__ */ (0, V.jsx)("p", { className: "trouble", role: "alert", children: t.now ? u : l }),
        t.now && (a.length > 0 ? (
          // The box says nothing of an empty send, so that's heard here.
          /* @__PURE__ */ (0, V.jsx)("div", { onSubmit: () => {
            String(fe[po] || "").trim() || i1(t);
          }, children: /* @__PURE__ */ (0, V.jsx)(
            tm,
            {
              label: "Or say it in your own words",
              placeholder: "the app loses my timer when i go to the next step",
              value: fe[po] || "",
              disabled: ha,
              onChange: (c) => {
                ha || (pa(po, c), vo = !1, t.draw());
              },
              onSend: () => i1(t),
              to: /* @__PURE__ */ (0, V.jsx)("select", { className: "field bare", "aria-label": "Where it goes", id: "start-where", value: r1(t), disabled: ha, onChange: (c) => {
                pa(_s, c.target.value), t.draw();
              }, children: a.map((c) => /* @__PURE__ */ (0, V.jsx)("option", { value: c.id, children: c.name }, c.id)) })
            }
          ) })
        ) : /* @__PURE__ */ (0, V.jsxs)("div", { className: "empty", children: [
          /* @__PURE__ */ (0, V.jsx)("p", { children: "A chat needs a project. Add one first." }),
          /* @__PURE__ */ (0, V.jsx)(C, { onClick: () => t.newProject(), children: "New project" })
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
function m1() {
  tn = "", vo = !1, Om = !1, an = go = "";
}
var km = () => document.getElementById("screens")?.querySelector(".composer textarea")?.focus({ preventScroll: !0 });

// screens/plan/screen.jsx
var H1 = O(jt(), 1);
import { talk as JT } from "../lead-chat.js";
import * as on from "../live-rules.js";

// screens/plan/build.jsx
import { tryIt as LT } from "../design.js";
import { clock as jT } from "../../kit.js";
import { talk as T1 } from "../lead-chat.js";
import { talk as E1 } from "../now-rules.js";
import * as Mt from "../live-rules.js";

// screens/plan/store.js
var Rm = {};
fb(Rm, {
  address: () => $u,
  answer: () => Ht,
  ctx: () => Xt,
  draw: () => $,
  everyList: () => bo,
  forget: () => Am,
  jot: () => Mm,
  jotted: () => Bm,
  listOf: () => Wu,
  move: () => kt,
  on: () => Xe,
  pause: () => Ku,
  pick: () => Ds,
  send: () => yt,
  show: () => Dm,
  shut: () => ml,
  stale: () => nn,
  step: () => So,
  targets: () => ja,
  toggle: () => Ln,
  ui: () => E,
  where: () => Ju
});
import * as ln from "../../api.js";
import { say as AT } from "../../kit.js";
var DT = 3e4, MT = 3e3, va = /* @__PURE__ */ new Map(), _m = () => ({ open: "", edit: null, picked: /* @__PURE__ */ new Set(), selecting: !1, picking: null, panel: null, shown: "", receipt: null, dropped: !1, answering: null, words: "", jumped: -1 }), E = _m(), As = /* @__PURE__ */ new Map(), Xe = "", Xt = null, Cm = !1, yo = 0, $ = () => Xt.draw(), Ht = () => va.get(Xe)?.answer || null, $u = (t, e) => `#plan/${encodeURIComponent(t)}${e ? `/${encodeURIComponent(e)}` : ""}`;
async function BT(t) {
  va.set(t, { ...va.get(t), asked: Date.now() });
  try {
    let e = await ln.get("live", { project: t });
    va.get(t).asked !== -1 && va.set(t, { asked: Date.now(), answer: e });
  } catch (e) {
    e instanceof ln.Down || va.set(t, { asked: Date.now(), answer: { ...va.get(t).answer || { builds: null }, problem: e.message } });
  }
  $();
}
function nn(t) {
  let e = va.get(t);
  e && va.set(t, { ...e, asked: 0 });
}
function Am() {
  E = _m(), Xe = "", clearTimeout(yo), yo = 0;
}
function Dm(t, e, a = "") {
  Xt = t, e !== Xe && (E = _m(), Xe = e), a !== E.open && (E.open = a, E.edit = null);
  let l = va.get(e);
  !Xt.down && Xt.ready && (!l || Date.now() - l.asked >= DT) && BT(e);
  let n = Ht(), u = (i) => i === "looking" || i === "planning";
  !yo && (n?.builds?.some((i) => u(i.look) || i.checking) || n?.running?.some((i) => u(i.review?.look))) && (yo = setTimeout(() => {
    yo = 0, nn(e), $();
  }, MT));
}
function Ln(t) {
  E.open === t ? ml() : Fl(Xt, $u(Xe), $u(Xe, t));
}
var ml = () => La(Xt, $u(Xe));
function Mm(t) {
  return As.has(t) || As.set(t, { title: "", label: "" }), As.get(t);
}
var Bm = (t) => As.set(t, { title: "", label: "" });
async function yt(t, e) {
  if (Cm) return !1;
  Cm = !0;
  let a = Xe, l = !1;
  try {
    let n = await ln.post(t, { project: a, ...e });
    va.set(a, { asked: Date.now(), answer: n }), E.receipt = { words: n.said, press: t === "live_undo" ? "" : n.undo?.press, joined: t === "live_move" ? e.to : "" }, l = !0;
  } catch (n) {
    E.receipt = { words: n instanceof ln.Down ? "ae isn't running. Nothing changed." : n.message, bad: !0, press: t === "live_undo" ? e.press : "" }, nn(a);
  }
  return Cm = !1, AT(E.receipt.words), $(), l;
}
async function kt(t, e, a = {}) {
  await yt("live_move", { tickets: t, to: e, ...a }) && (E.picked.clear(), t.includes(E.open) ? ml() : $());
}
var Ku = async (t, e) => {
  try {
    await ln.post(e ? "resume" : "pause", t);
  } catch (a) {
    E.receipt = { words: a.message, bad: !0 };
  }
  nn(Xe), $();
}, h1 = () => Ht().running || [], bo = () => [...h1().map((t) => [t.id, t.tickets]), ...Ht().builds.map((t) => [t.id, t.tickets]), ["backlog", Ht().backlog]], ja = () => [...h1(), ...Ht().builds], Ju = (t) => bo().find(([, e]) => e.some((a) => a.id === t))?.[0], Wu = (t) => bo().find(([e]) => e === t)?.[1] || [];
function So(t, e) {
  let a = Ju(t), l = Wu(a), n = l.findIndex((o) => o.id === t), u = n + e;
  if (u < 0 || u >= l.length) return;
  let i = l[e < 0 ? u : u + 1]?.id;
  kt([t], a, i ? { before: i } : {});
}
function Ds(t, e) {
  e ? E.picked.add(t) : E.picked.delete(t), $();
}

// screens/plan/parts.jsx
var Fu = O(R(), 1);
function un(t, e, a, l) {
  let n = a.filter(Boolean).map(([u, i, o]) => ({ label: u, "data-f": o, run: () => {
    i(), $();
  } }));
  return l ? /* @__PURE__ */ (0, Fu.jsxs)(Hn, { label: e, items: n, className: "btn", "data-f": t, children: [
    l,
    /* @__PURE__ */ (0, Fu.jsx)(_e, {})
  ] }) : /* @__PURE__ */ (0, Fu.jsx)(Hn, { label: e, items: n, "data-f": t });
}
var Ya = ({ into: t, name: e, f: a, rows: l, onWords: n, ...u }) => /* @__PURE__ */ (0, Fu.jsx)(uo, { rows: l, "data-f": a, value: t[e], onChange: (i) => {
  t[e] = i, n ? n() : $();
}, ...u }), Um = (t) => document.getElementById("screens")?.querySelector(`[data-f="${t}"]`);

// screens/plan/ticket.jsx
import * as hl from "../live-rules.js";
var q = O(R(), 1), RT = (t) => (e) => {
  e.dataTransfer.setData("text/plain", `ticket:${t}`), e.dataTransfer.effectAllowed = "move";
}, xm = (t) => {
  let [e, a] = String(t.dataTransfer.getData("text/plain")).split(":");
  return e === "ticket" ? a : "";
}, p1 = (t) => t?.querySelectorAll(".grip").forEach((e) => e.setAttribute("draggable", "true")), Hm = (t, e) => t.currentTarget.parentNode.classList[e ? "add" : "remove"]("drop-here"), v1 = (t) => ({ picked: E.picked.has(t.id), onPick: (e) => Ds(t.id, e), pickLabel: `Select ${t.title}` });
function g1({ t, list: e }) {
  let a = e === "backlog" ? null : Ht().builds.find((u) => u.id === e), l = [...ja().map((u) => [u.name, () => kt([t.id], u.id), `add:${t.id}:${u.id}`]), ["A new build", () => kt([t.id], "new"), `add:${t.id}:new`]], n = !a && !E.selecting && !t.minutes && (ja().length ? un(`add:${t.id}`, `Add ${t.title} to a build`, l, "Add to\u2026") : /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `start:${t.id}`, onClick: () => kt([t.id], "new"), children: "Start a build" }));
  return /* @__PURE__ */ (0, q.jsx)(
    Ae,
    {
      id: t.id,
      name: t.title,
      mark: /* @__PURE__ */ (0, q.jsx)(Ha, { state: "todo" }),
      "data-f": `t:${t.id}`,
      why: [hl.LABELS[t.type], t.stopped && "stopped part-way"].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      num: t.minutes ? hl.duration(t.minutes) : void 0,
      end: n || void 0,
      grip: !E.selecting,
      ...E.selecting && v1(t),
      current: E.open === t.id,
      onOpen: () => {
        E.selecting ? Ds(t.id, !E.picked.has(t.id)) : Ln(t.id);
      },
      draggable: !0,
      onDragStart: RT(t.id),
      onDragOver: (u) => {
        u.preventDefault(), Hm(u, !0);
      },
      onDragLeave: (u) => Hm(u, !1),
      onDrop: (u) => {
        u.preventDefault(), u.stopPropagation(), Hm(u, !1);
        let i = xm(u);
        i && i !== t.id && kt([i], e, { before: t.id });
      },
      onKeyDown: (u) => {
        u.altKey && (u.key === "ArrowUp" || u.key === "ArrowDown") && (u.preventDefault(), So(t.id, u.key === "ArrowUp" ? -1 : 1));
      }
    }
  );
}
var UT = { merged: /* @__PURE__ */ (0, q.jsx)(Ha, { state: "done" }), building: /* @__PURE__ */ (0, q.jsx)(il, {}), held: /* @__PURE__ */ (0, q.jsx)(ol, {}) };
function y1({ t, b: e }) {
  return /* @__PURE__ */ (0, q.jsx)(
    Ae,
    {
      id: t.id,
      name: t.title,
      "data-f": `t:${t.id}`,
      mark: t.paused ? /* @__PURE__ */ (0, q.jsx)(Ha, { state: "paused" }) : UT[t.state] || /* @__PURE__ */ (0, q.jsx)(Ha, { state: "todo" }),
      why: [hl.state(t, e), hl.LABELS[t.type]].filter(Boolean).join(" \xB7 "),
      tone: "muted",
      end: t.state === "merged" && !t.tried ? /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `try:${t.id}`, onClick: () => {
        E.open !== t.id && Ln(t.id);
      }, children: "Try it" }) : void 0,
      ...E.selecting && t.state !== "merged" && t.state !== "building" && v1(t),
      current: E.open === t.id,
      onOpen: () => Ln(t.id)
    }
  );
}
var b1 = ({ t }) => !t.tried && /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
  /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `right:${t.id}`, onClick: () => yt("live_tried", { ticket: t.id, right: !0 }), children: "Looks right" }),
  /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `wrong:${t.id}`, onClick: () => yt("live_tried", { ticket: t.id, right: !1 }), children: "Not right" })
] }), S1 = (t) => (e, a, l) => () => {
  E.edit = { ticket: t.id, mode: e, name: a, text: l, was: { title: t.title, text: t.text } }, $();
}, N1 = (t) => Object.entries(hl.LABELS).filter(([e]) => e !== t.type).map(([e, a]) => [`Label: ${a}`, () => yt("live_edit", { ticket: t.id, label: e }), `lb:${e}`]);
function HT(t, e, a) {
  let l = Wu(e), n = l.findIndex((f) => f.id === t.id), u = a ? l.slice(n).map((f) => f.id) : [], i = ja().filter((f) => f.id !== e), o = a && Ht().builds.at(-1) === a, c = [
    ...i.map((f) => [f.name, () => kt([t.id], f.id), `to:${f.id}`]),
    a && o && l.length > 1 && ["A follow-up build", () => kt([t.id], "new", { after: e }), "tonext"],
    !a && ["A new build", () => kt([t.id], "new"), "tonew"],
    a && ["Backlog", () => kt([t.id], "backlog", { top: !0 }), "toback"]
  ], s = S1(t);
  return {
    words: t.stopped && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Stopped part-way. The half-built code is kept. For now, building it again starts afresh." }),
    more: [
      n > 0 && ["Move to top", () => kt([t.id], e, { top: !0 }), "top"],
      n > 0 && ["Move up", () => So(t.id, -1), "up"],
      n < l.length - 1 && ["Move down", () => So(t.id, 1), "down"],
      ["Split in two", s("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      a && n > 0 && u.length > 1 && [`Split the build here (${u.length} go on)`, () => kt(u, "new", { after: e }), "here"],
      ...N1(t),
      ["Drop", () => yt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `editw:${t.id}`, onClick: s("edit", t.title, t.text), children: "Edit" }),
      un(`v:${t.id}`, `Move ${t.title}`, c, a ? "Move" : "Add to")
    ] })
  };
}
function xT(t, e) {
  let a = S1(t), l = t.held && /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: t.held });
  if (t.state === "merged")
    return { words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      l,
      /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Merged, so it can't be taken out. If it's wrong, say \u201CNot right\u201D and it becomes a fix." })
    ] }), more: [], acts: t.tried ? null : /* @__PURE__ */ (0, q.jsx)(b1, { t }) };
  if (t.state === "building")
    return {
      words: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
        l,
        /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: "Work has begun. Stopping it keeps the half-built code, but building it again starts afresh." })
      ] }),
      more: [
        [t.paused ? "Continue" : "Pause", () => Ku({ task: t.task }, t.paused), "pause"],
        ["Edit words", a("edit", t.title, t.text), "editw"]
      ],
      acts: /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `stop:${t.id}`, onClick: () => yt("live_stop", { build: e.id, ticket: t.id }), children: `Stop and move to ${e.follow}` })
    };
  let n = [
    ...ja().filter((o) => o.id !== e.id).map((o) => [o.name, () => kt([t.id], o.id), `to:${o.id}`]),
    ["A follow-up build", () => kt([t.id], "new", { after: e.id }), "tonext"],
    ["Backlog", () => kt([t.id], "backlog", { top: !0 }), "toback"]
  ], u = e.tickets.findIndex((o) => o.id === t.id), i = e.tickets.slice(u).filter((o) => ["waiting", "new", "held"].includes(o.state)).map((o) => o.id);
  return {
    words: l,
    more: [
      ["Split in two", a("split", `${t.title}: first part`, `${t.title}: the rest`), "split"],
      u > 0 && i.length > 1 && [`Split the build here (${i.length} go on)`, () => kt(i, "new", { after: e.id }), "here"],
      ...N1(t),
      ["Drop", () => yt("live_drop", { ticket: t.id }), "drop"]
    ],
    acts: /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
      /* @__PURE__ */ (0, q.jsx)(C, { "data-f": `editw:${t.id}`, onClick: a("edit", t.title, t.text), children: "Edit" }),
      un(`v:${t.id}`, `Move ${t.title}`, n, "Move")
    ] })
  };
}
function qm(t) {
  let e = Ht();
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
function w1({ found: t, project: e, talk: a }) {
  let { t: l, running: n, build: u, key: i, finished: o } = t, c = E.edit?.ticket === l.id, s = o ? { words: /* @__PURE__ */ (0, q.jsx)("p", { className: "muted", children: hl.state({ ...l, state: "merged" }, o) }), more: [], acts: l.tried ? null : /* @__PURE__ */ (0, q.jsx)(b1, { t: l }) } : n ? xT(l, n) : HT(l, i, u);
  return /* @__PURE__ */ (0, q.jsx)(
    ce,
    {
      title: l.title,
      onClose: ml,
      actions: !c && s.more.some(Boolean) ? un(`m:${l.id}`, `More for ${l.title}`, s.more) : null,
      foot: !c && /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
        s.acts,
        /* @__PURE__ */ (0, q.jsx)(C, { variant: "quiet", "data-f": "talkpane", onClick: a, children: "Talk to the lead" })
      ] }),
      children: /* @__PURE__ */ (0, q.jsxs)("div", { className: "reading", children: [
        /* @__PURE__ */ (0, q.jsxs)("p", { className: "meta", children: [
          e,
          " \xB7 ",
          t.where
        ] }),
        c ? /* @__PURE__ */ (0, q.jsx)(qT, { t: l }) : /* @__PURE__ */ (0, q.jsxs)(q.Fragment, { children: [
          /* @__PURE__ */ (0, q.jsx)("p", { children: l.text || "No words yet." }),
          s.words
        ] })
      ] })
    }
  );
}
function qT({ t }) {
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
      /* @__PURE__ */ (0, q.jsx)(Ya, { into: a, name: "name", f: "edit:name" })
    ] }),
    /* @__PURE__ */ (0, q.jsxs)("label", { children: [
      /* @__PURE__ */ (0, q.jsx)("span", { className: "muted", children: e ? "Second part" : "What it does" }),
      /* @__PURE__ */ (0, q.jsx)(Ya, { into: a, name: "text", f: "edit:text", rows: e ? void 0 : 3 })
    ] }),
    E.receipt?.bad && /* @__PURE__ */ (0, q.jsx)("p", { className: "trouble", role: "alert", children: E.receipt.words }),
    /* @__PURE__ */ (0, q.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, q.jsx)(C, { "data-f": "editok", variant: "go", type: "submit", children: e ? "Split" : "Save" }),
      /* @__PURE__ */ (0, q.jsx)(C, { "data-f": "editno", variant: "quiet", onClick: () => {
        E.edit = null, $();
      }, children: "Not now" })
    ] })
  ] });
}

// screens/plan/build.jsx
var w = O(R(), 1);
function Lm({ tickets: t, list: e, none: a }) {
  return /* @__PURE__ */ (0, w.jsx)(
    "ul",
    {
      className: "lp-rows",
      "aria-label": "Tickets",
      ref: p1,
      onDragOver: (l) => l.preventDefault(),
      onDragStart: (l) => {
        if (!l.target.classList?.contains("grip")) return;
        let n = l.target.closest("[data-row]");
        l.dataTransfer.setData("text/plain", `ticket:${n.dataset.row}`), l.dataTransfer.effectAllowed = "move", l.dataTransfer.setDragImage?.(n, 0, 0);
      },
      onDrop: (l) => {
        l.preventDefault();
        let n = xm(l), u = l.target.closest?.("[data-row]")?.dataset.row;
        n && n !== u && kt([n], e, u ? { before: u } : {});
      },
      children: t.length ? t.map((l) => /* @__PURE__ */ (0, w.jsx)(g1, { t: l, list: e }, l.id)) : /* @__PURE__ */ (0, w.jsx)("li", { className: "muted", children: a })
    }
  );
}
var No = () => {
  E.panel = null, $();
}, z1 = (t) => /* @__PURE__ */ (0, w.jsx)(C, { "data-f": t, variant: "quiet", onClick: No, children: "Keep it as it is" }), O1 = (t) => [["backlog", "to the top of the backlog"], ["follow", t]].map(([e, a]) => /* @__PURE__ */ (0, w.jsx)(aa, { radio: !0, name: "lp-to", "data-f": `to:${e}`, checked: E.panel.to === e, onChange: () => {
  E.panel.to = e, $();
}, children: a }, e));
function YT({ b: t }) {
  let e = E.panel, a = Mt.plural(t.tickets.length);
  return /* @__PURE__ */ (0, w.jsxs)(na, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `Nothing has merged. ${a} not started.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${a}, goes` }),
      O1("into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await yt("live_cancel", { build: t.id, to: e.to }) && No();
      }, children: "Cancel the build" }),
      z1("keepit")
    ] })
  ] });
}
function GT({ b: t }) {
  let e = E.panel, a = (i) => t.tickets.filter((o) => o.state === i).length, l = a("merged"), n = a("building"), u = t.tickets.length - l - n;
  return /* @__PURE__ */ (0, w.jsxs)(na, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: l ? `Finish ${t.name} here?` : `Cancel ${t.name}?` }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: [l ? `${Mt.plural(l)} merged, and stay merged.` : "Nothing has merged.", n ? `${Mt.plural(n)} being built ${n === 1 ? "is" : "are"} stopped, with the work kept.` : "", u ? `${Mt.plural(u)} not started.` : ""].filter(Boolean).join(" ") }),
    /* @__PURE__ */ (0, w.jsxs)("div", { children: [
      /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: `What's left, ${Mt.plural(n + u)}, goes` }),
      O1(t.design ? "into a follow-up build, on the same design" : "into a follow-up build")
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { className: "muted", children: "This can't be undone." }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": "dofinish", variant: "go", onClick: async () => {
        await yt("live_finish", { build: t.id, to: e.to }) && No();
      }, children: l ? "Finish here" : "Cancel the build" }),
      z1("keepit")
    ] })
  ] });
}
function QT({ b: t }) {
  let e = E.edit;
  return /* @__PURE__ */ (0, w.jsxs)(na, { onSubmit: async (a) => {
    a.preventDefault(), await yt("live_rename", { build: t.id, name: e.name, outcome: e.outcome }) && (E.edit = null, $());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Ya, { into: e, name: "name", f: "edit:name", "aria-label": "Build's name" }),
    /* @__PURE__ */ (0, w.jsx)(Ya, { into: e, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers", placeholder: "What it delivers" }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": "renok", variant: "go", type: "submit", children: "Save" }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": "renno", variant: "quiet", onClick: () => {
        E.edit = null, $();
      }, children: "Not now" })
    ] })
  ] });
}
function k1({ b: t }) {
  let e = Ht().backlog, a = t.review ? t.review.look : t.look;
  if (!e.length || a === "looking" || a === "planning") return null;
  if (E.picking?.build !== t.id) return /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-addmore", children: /* @__PURE__ */ (0, w.jsx)(gt, { "data-f": `pick:${t.id}`, onClick: () => {
    E.picking = { build: t.id, ids: /* @__PURE__ */ new Set() }, $();
  }, children: "+ Add from the backlog" }) });
  let l = E.picking.ids;
  return /* @__PURE__ */ (0, w.jsxs)("div", { className: "lp-picker", children: [
    /* @__PURE__ */ (0, w.jsx)("ul", { children: e.map((n) => /* @__PURE__ */ (0, w.jsx)("li", { children: /* @__PURE__ */ (0, w.jsxs)(aa, { "data-f": `p:${n.id}`, checked: l.has(n.id), onChange: (u) => {
      u ? l.add(n.id) : l.delete(n.id), $();
    }, children: [
      /* @__PURE__ */ (0, w.jsx)("span", { children: n.title }),
      n.type && /* @__PURE__ */ (0, w.jsxs)("span", { className: "muted", children: [
        " ",
        Mt.LABELS[n.type]
      ] })
    ] }) }, n.id)) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": "pickadd", variant: "go", onClick: () => {
        let n = e.filter((u) => l.has(u.id)).map((u) => u.id);
        E.picking = null, n.length ? kt(n, t.id) : $();
      }, children: l.size ? `Add ${l.size}` : "Add" }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": "pickno", variant: "quiet", onClick: () => {
        E.picking = null, $();
      }, children: "Not now" })
    ] })
  ] });
}
function C1(t, e) {
  let a = !e && !Ht().running?.length, l = () => yt("live_review", { build: t.id });
  return t.look === "ready" ? /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `start:${t.id}`, variant: a ? "needs" : void 0, onClick: () => yt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Start building" }) : t.look === "draft" ? /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `review:${t.id}`, variant: "go", onClick: l, children: "Ask for review" }) : t.look === "plan" ? /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `plan:${t.id}`, variant: "needs", onClick: l, children: "Plan it" }) : t.look === "failed" ? /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `retry:${t.id}`, onClick: l, children: "Try now" }) : t.look === "question" ? /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `answer:${t.id}`, variant: "needs", onClick: () => {
    E.answering = t.id, E.words = "", $(), Um(`reply:${t.id}`)?.focus();
  }, children: "Answer" }) : null;
}
function _1({ b: t }) {
  return t.look !== "question" || E.answering !== t.id ? null : /* @__PURE__ */ (0, w.jsxs)("form", { className: "lp-jot lp-reply", onSubmit: async (e) => {
    e.preventDefault();
    let a = E.words.trim();
    if (!a) {
      Um(`reply:${t.id}`)?.focus();
      return;
    }
    await yt("live_answer", { build: t.id, words: a }) && (E.answering = null, E.words = "", $());
  }, children: [
    /* @__PURE__ */ (0, w.jsx)(Ya, { into: E, name: "words", f: `reply:${t.id}`, "aria-label": "Your answer", placeholder: "Your answer" }),
    /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `send:${t.id}`, type: "submit", children: "Send" })
  ] });
}
var A1 = (t) => () => {
  let e = Xt.kept.design_sets.get(t.design.set);
  e && LT(e, t.design.key);
}, D1 = (t) => t.redraw && !t.redesign && ["Change the design", () => {
  E.panel = { build: t.id, design: !0 };
}, `des:${t.id}`], XT = (t, e) => /* @__PURE__ */ (0, w.jsx)(gt, { "data-f": e, onClick: () => {
  location.hash = E1(t);
}, children: "Open its chat" }), VT = "The design is being changed. This build waits for your sign-off.", M1 = (t) => t.redesign && /* @__PURE__ */ (0, w.jsxs)("p", { className: "muted", children: [
  VT,
  " ",
  XT(t.design_chat, `signat:${t.id}`)
] });
function B1({ b: t }) {
  if (E.panel?.build !== t.id || !E.panel.design) return null;
  let e = ja().filter((a) => a.design_chat === t.design_chat);
  return /* @__PURE__ */ (0, w.jsxs)(na, { children: [
    /* @__PURE__ */ (0, w.jsx)("h3", { children: "Change the design?" }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: Mt.redesign(e) }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `redo:${t.id}`, onClick: async () => {
        await yt("live_redesign", { build: t.id }) && No();
      }, children: "Change the design" }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `keepdes:${t.id}`, variant: "quiet", onClick: No, children: "Keep the design" })
    ] })
  ] });
}
function ZT({ b: t }) {
  if (!t.gone?.length) return null;
  let e = Mt.without(t), a = t.gone.length === 1 && Ht().builds.some((u, i) => (i === 0 || u.name === t.follow) && u.tickets.some((o) => o.id === t.gone[0].id)), l = async (u) => {
    await yt("live_outcome", { build: t.id, outcome: u }) && (E.edit = null, $());
  }, n = E.edit?.gone === t.id ? E.edit : null;
  return /* @__PURE__ */ (0, w.jsxs)(na, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(ye, {}),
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
      /* @__PURE__ */ (0, w.jsx)(Ya, { into: n, name: "outcome", f: "edit:outcome", "aria-label": "What it delivers" }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `newok:${t.id}`, variant: "go", type: "submit", children: "Save" }),
        /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `newno:${t.id}`, variant: "quiet", onClick: () => {
          E.edit = null, $();
        }, children: "Not now" })
      ] })
    ] }) : /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `newout:${t.id}`, variant: "needs", onClick: () => {
        t.without ? l(t.without) : (E.edit = { gone: t.id, outcome: t.outcome }, $());
      }, children: "Change the outcome" }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `putback:${t.id}`, onClick: () => yt("live_put_into", { build: t.id }), children: "Put it back" }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `talko:${t.id}`, variant: "quiet", onClick: () => T1(Xe, Xt), children: "Talk about it" })
    ] })
  ] });
}
function $T({ b: t }) {
  if (!t.ask) return null;
  let e = t.tickets.filter((l) => l.state === "held"), a = Ht().builds[0];
  return /* @__PURE__ */ (0, w.jsxs)(na, { children: [
    /* @__PURE__ */ (0, w.jsxs)("h3", { children: [
      /* @__PURE__ */ (0, w.jsx)(ye, {}),
      " ",
      `${t.name} takes ${Mt.duration(t.ask.longer)} longer. Keep it all in this build?`
    ] }),
    /* @__PURE__ */ (0, w.jsx)("p", { children: `${Mt.plural(e.length)} more than you agreed to: ${e.map((l) => l.title).join(", ")}. The rest carries on meanwhile.` }),
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `keep:${t.id}`, variant: "needs", onClick: () => yt("live_keep", { build: t.id }), children: `Keep, about ${Mt.duration(t.ask.total)}` }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `putnext:${t.id}`, onClick: () => kt(e.map((l) => l.id), a ? a.id : "new", a ? { top: !0 } : { after: t.id }), children: a ? "Put them in the next build" : "Put them in a follow-up" }),
      /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `talkq:${t.id}`, variant: "quiet", onClick: () => T1(Xe, Xt), children: "Talk about it" })
    ] })
  ] });
}
var KT = ({ b: t }) => (t.look === "question" || t.look === "plan") && /* @__PURE__ */ (0, w.jsx)(ye, {});
function R1({ b: t, index: e }) {
  let a = E.edit?.build === t.id;
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      !a && /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsxs)("span", { className: "lp-count", children: [
        /* @__PURE__ */ (0, w.jsx)(KT, { b: t }),
        " ",
        Mt.status(t, e, jT)
      ] }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.look === "ready" && !t.redesign && t.design && /* @__PURE__ */ (0, w.jsx)(gt, { "data-f": `design:${t.id}`, onClick: A1(t), children: "Design" }),
        !t.redesign && C1(t, e),
        un(`b:${t.id}`, `More for ${t.name}`, [
          ["Rename", () => {
            E.edit = { build: t.id, name: t.name, outcome: t.outcome };
          }, `ren:${t.id}`],
          D1(t),
          ["Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    a ? /* @__PURE__ */ (0, w.jsx)(QT, { b: t }) : (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Mt.reason(t) }),
    M1(t),
    /* @__PURE__ */ (0, w.jsx)(_1, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(B1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(YT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(Lm, { tickets: t.tickets, list: t.id, none: "No tickets." }),
    /* @__PURE__ */ (0, w.jsx)(k1, { b: t })
  ] });
}
var jm = (t) => t.review?.look === "draft" && /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `review:${t.id}`, variant: "go", onClick: () => yt("live_review", { build: t.id }), children: `Review ${t.review.new} new` });
function U1({ b: t }) {
  let e = { id: t.id, look: t.review?.look, why: t.review?.why, tries: t.review?.tries }, a = t.tickets.some((l) => l.state === "merged");
  return /* @__PURE__ */ (0, w.jsxs)("section", { className: "group", "aria-label": t.name, "data-build": t.id, children: [
    /* @__PURE__ */ (0, w.jsxs)("div", { className: "section-head", children: [
      /* @__PURE__ */ (0, w.jsx)("h2", { children: t.name }),
      /* @__PURE__ */ (0, w.jsx)("span", { className: "lp-count", children: Mt.running(t) }),
      /* @__PURE__ */ (0, w.jsxs)("div", { className: "acts", children: [
        t.why && /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `restart:${t.id}`, onClick: () => yt("live_start", { build: t.id, once: `${t.id}-${Date.now()}` }), children: "Try again" }),
        jm(t) || ["question", "plan", "failed"].includes(e.look) && C1(e, 0),
        !t.review?.new && !t.redesign && t.stream && /* @__PURE__ */ (0, w.jsx)(C, { "data-f": `pause:${t.id}`, onClick: () => Ku({ stream: t.stream }, t.paused), children: t.paused ? "Continue" : "Pause" }),
        un(`b:${t.id}`, `More for ${t.name}`, [
          t.review?.new && t.stream && [t.paused ? "Continue" : "Pause", () => Ku({ stream: t.stream }, t.paused), `pause:${t.id}`],
          Xt.now?.opens[t.stream]?.chat && ["Open its chat", () => {
            location.hash = E1(Xt.now.opens[t.stream].chat);
          }, `chat:${t.id}`],
          t.design && ["Open the design", A1(t), `open:${t.id}`],
          D1(t),
          [a ? "Finish here" : "Cancel build", () => {
            E.panel = { build: t.id, to: "backlog" };
          }, `fin:${t.id}`]
        ])
      ] })
    ] }),
    (t.why || t.outcome) && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: t.why || t.outcome }),
    e.why && /* @__PURE__ */ (0, w.jsx)("p", { className: "lp-outcome", children: Mt.reason(e) }),
    M1(t),
    /* @__PURE__ */ (0, w.jsx)(_1, { b: e }),
    /* @__PURE__ */ (0, w.jsx)(B1, { b: t }),
    E.panel?.build === t.id && !E.panel.design && /* @__PURE__ */ (0, w.jsx)(GT, { b: t }),
    /* @__PURE__ */ (0, w.jsx)(ZT, { b: t }),
    !t.gone?.length && /* @__PURE__ */ (0, w.jsx)($T, { b: t }),
    /* @__PURE__ */ (0, w.jsx)("ul", { className: "lp-rows", "aria-label": "Tickets", children: t.tickets.map((l) => /* @__PURE__ */ (0, w.jsx)(y1, { t: l, b: t }, l.id)) }),
    /* @__PURE__ */ (0, w.jsx)(k1, { b: t })
  ] });
}

// screens/plan/screen.jsx
var M = O(R(), 1);
function WT({ project: t }) {
  let e = (0, H1.useReducer)((l) => l + 1, 0)[1], a = Mm(t);
  return /* @__PURE__ */ (0, M.jsxs)("form", { className: "lp-adder", onSubmit: async (l) => {
    l.preventDefault();
    let n = a.title.trim();
    if (!n) {
      document.querySelector('[data-f="newticket"]')?.focus();
      return;
    }
    await yt("live_add", { title: n, ...a.label && { label: a.label } }) && (Bm(t), $());
  }, children: [
    /* @__PURE__ */ (0, M.jsxs)("div", { className: "add-line", children: [
      /* @__PURE__ */ (0, M.jsx)(Ya, { into: a, name: "title", f: "newticket", placeholder: "Jot an idea", "aria-label": "New ticket", onWords: e }),
      /* @__PURE__ */ (0, M.jsx)(C, { "data-f": "addticket", type: "submit", children: "Add" })
    ] }),
    /* @__PURE__ */ (0, M.jsx)("div", { className: "lp-labels", role: "group", "aria-label": "Label, if you like", hidden: !a.title, children: Object.entries(on.LABELS).map(([l, n]) => /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `new:${l}`, "aria-pressed": a.label === l, onClick: () => {
      a.label = a.label === l ? "" : l, $();
    }, children: n }, l)) })
  ] });
}
function FT() {
  let t = Ht()?.builds ? bo().flatMap(([, n]) => n).filter((n) => E.picked.has(n.id)) : [], e = t.map((n) => n.id), a = e.length ? Ju(e[0]) : "", l = !a || a === "backlog" ? [] : Wu(a).filter((n) => n.type === "feature");
  return /* @__PURE__ */ (0, M.jsx)(dm, { count: t.length, said: `${t.length} selected`, children: t.length > 0 && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    /* @__PURE__ */ (0, M.jsx)(C, { "data-f": "selnew", variant: "go", onClick: () => kt(e, "new", a === "backlog" ? {} : { after: a }), children: a === "backlog" ? "Make a new build" : "Move to a follow-up" }),
    ja().filter((n) => e.some((u) => Ju(u) !== n.id)).map((n) => /* @__PURE__ */ (0, M.jsx)(C, { "data-f": `sel-to:${n.id}`, onClick: () => kt(e, n.id), children: `To ${n.name}` }, n.id)),
    e.some((n) => Ju(n) !== "backlog") && /* @__PURE__ */ (0, M.jsx)(C, { "data-f": "selback", onClick: () => kt(e, "backlog", { top: !0 }), children: "To backlog" }),
    l.some((n) => !E.picked.has(n.id)) && /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "selallnew", onClick: () => {
      l.forEach((n) => E.picked.add(n.id)), $();
    }, children: `Select all ${l.length} new features` }),
    /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "selclear", onClick: () => {
      E.picked.clear(), $();
    }, children: "Clear" })
  ] }) });
}
function IT({ done: t }) {
  return t.length ? /* @__PURE__ */ (0, M.jsx)("section", { className: "group", children: t.map((e) => /* @__PURE__ */ (0, M.jsxs)("div", { "data-build": e.id, children: [
    /* @__PURE__ */ (0, M.jsx)("button", { type: "button", className: "group-head", "data-f": `done:${e.id}`, "aria-expanded": E.shown === e.id, onClick: () => {
      E.shown = E.shown === e.id ? "" : e.id, $();
    }, children: `${e.name}, finished. ${e.note}` }),
    E.shown === e.id && /* @__PURE__ */ (0, M.jsx)("ul", { children: e.tickets.map((a) => /* @__PURE__ */ (0, M.jsx)(Ae, { id: a.id, name: a.title, "data-f": `t:${a.id}`, mark: /* @__PURE__ */ (0, M.jsx)(Ha, { state: "done" }), why: on.state({ ...a, state: "merged" }, e), tone: "muted", current: E.open === a.id, onOpen: () => Ln(a.id) }, a.id)) })
  ] }, e.id)) }) : null;
}
function PT() {
  let t = Ht(), e = t.running || [], a = t.finished || [];
  return !t.builds.length && !e.length && !t.backlog.length && !t.dropped.length && !a.length ? /* @__PURE__ */ (0, M.jsx)(rm, { title: "Nothing in the backlog", children: "Jot an idea, or tell the lead what you want." }) : /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
    e.map((l) => /* @__PURE__ */ (0, M.jsx)(U1, { b: l }, `running-${l.id}`)),
    t.builds.map((l, n) => /* @__PURE__ */ (0, M.jsx)(R1, { b: l, index: n }, `build-${l.id}`)),
    /* @__PURE__ */ (0, M.jsxs)("section", { className: "group", "aria-label": "Backlog", "data-build": "backlog", children: [
      /* @__PURE__ */ (0, M.jsxs)("div", { className: "section-head", children: [
        /* @__PURE__ */ (0, M.jsx)("h2", { children: "Backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "lp-count", children: `${on.plural(t.backlog.length)}, most wanted first` })
      ] }),
      /* @__PURE__ */ (0, M.jsx)("p", { className: "lp-hint", children: "Not in a build. Nothing here starts by itself." }),
      /* @__PURE__ */ (0, M.jsx)(Lm, { tickets: t.backlog, list: "backlog", none: "Nothing waits here." })
    ] }, "backlog"),
    /* @__PURE__ */ (0, M.jsx)(IT, { done: a }, "finished"),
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
function t2() {
  let t = Ht(), e = on.waiting(t.builds, t.running || []);
  return e.length ? /* @__PURE__ */ (0, M.jsxs)(C, { "data-f": "waits", variant: "quiet", onClick: () => {
    E.jumped = (E.jumped + 1) % e.length, $(), document.getElementById("screens")?.querySelector(`[data-build="${e[E.jumped].id}"]`)?.scrollIntoView?.({ block: "start" });
  }, children: [
    /* @__PURE__ */ (0, M.jsx)(ye, {}),
    ` ${e.length} ${e.length === 1 ? "waits" : "wait"} for you`
  ] }) : null;
}
function e2({ project: t, name: e, needs: a }) {
  if (!sl()) return /* @__PURE__ */ (0, M.jsx)("h1", { children: e });
  let l = [...Xt.kept.projects.values()].map((n) => ({
    label: n.name,
    href: $u(n.id),
    "data-f": `pick:${n.id}`,
    "aria-current": n.id === t ? "true" : void 0,
    icon: a(n.id) ? /* @__PURE__ */ (0, M.jsx)(ye, { label: "needs you" }) : void 0
  }));
  return /* @__PURE__ */ (0, M.jsx)("h1", { children: /* @__PURE__ */ (0, M.jsxs)(Hn, { label: `Project: ${e}`, items: l, className: "lp-pick", "data-f": "pick", children: [
    e,
    /* @__PURE__ */ (0, M.jsx)(_e, {})
  ] }) });
}
function x1({ project: t, needs: e }) {
  let a = Xt.kept.projects.get(t)?.name || "", l = Ht(), n = E.receipt, u = !!l?.builds, i = () => JT(t, Xt), o = u && E.open ? qm(E.open) : null;
  return u && E.open && !o && queueMicrotask(() => {
    E.open && Ht()?.builds && !qm(E.open) && ml();
  }), /* @__PURE__ */ (0, M.jsxs)(
    Qe,
    {
      name: `plan:${t}`,
      side: se,
      bar: qa,
      kind: "ticket",
      head: /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        /* @__PURE__ */ (0, M.jsx)(e2, { project: t, name: a, needs: e }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "aside", children: "Plan and backlog" }),
        /* @__PURE__ */ (0, M.jsx)("span", { className: "spacer" }),
        u && (l.builds.length > 0 || l.backlog.length > 0) && /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "select", onClick: () => {
          E.selecting = !E.selecting, E.picked.clear(), $();
        }, children: E.selecting ? "Done" : "Select" }),
        u && /* @__PURE__ */ (0, M.jsx)(t2, {}),
        /* @__PURE__ */ (0, M.jsx)(C, { "data-f": "talklead", "aria-label": "Talk to the lead", onClick: i, children: sl() ? "Lead" : "Talk to the lead" })
      ] }),
      banner: (Xt.down || n) && /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
        ua(Xt),
        n && /* @__PURE__ */ (0, M.jsxs)(co, { action: n.press ? /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "undo", onClick: () => yt("live_undo", { press: n.press }), children: "Undo" }) : null, children: [
          n.bad ? /* @__PURE__ */ (0, M.jsx)("b", { className: "trouble", children: n.words }) : /* @__PURE__ */ (0, M.jsx)("span", { children: n.words }),
          n.joined && jm(l?.running?.find((c) => c.id === n.joined) || {})
        ] })
      ] }),
      foot: /* @__PURE__ */ (0, M.jsx)(FT, {}),
      opened: o ? /* @__PURE__ */ (0, M.jsx)(w1, { found: o, project: a, talk: i }, o.t.id) : null,
      children: [
        l?.problem && /* @__PURE__ */ (0, M.jsx)("p", { className: "trouble", children: /* @__PURE__ */ (0, M.jsxs)("span", { children: [
          l.problem,
          " ",
          /* @__PURE__ */ (0, M.jsx)(gt, { "data-f": "again", onClick: () => {
            nn(t), $();
          }, children: "Try again" })
        ] }) }),
        u ? /* @__PURE__ */ (0, M.jsxs)(M.Fragment, { children: [
          /* @__PURE__ */ (0, M.jsx)(WT, { project: t }),
          /* @__PURE__ */ (0, M.jsx)(PT, {})
        ] }) : !l && /* @__PURE__ */ (0, M.jsx)("p", { className: "muted", children: "Reading the tickets." })
      ]
    }
  );
}

// screens/settings/screen.jsx
import * as Jm from "../alerts.js";
import * as j from "../settings.js";

// screens/settings/laptop.jsx
var j1 = O(jt(), 1);
import * as Qa from "../alerts.js";
import * as lt from "../settings.js";
import * as wo from "../setup.js";

// screens/settings/parts.jsx
import * as At from "../settings.js";
var et = O(R(), 1), Ym = (...t) => t.filter(Boolean).join(" "), Ms = () => /* @__PURE__ */ (0, et.jsxs)("span", { className: "unsaved", children: [
  /* @__PURE__ */ (0, et.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }),
  "not saved"
] }), jn = (t, e) => At.edits.get(t)?.[e] != null, Ga = (t, e) => jn(t, e) && /* @__PURE__ */ (0, et.jsx)(Ms, {});
function pl({ scope: t, field: e }) {
  let a = At.ui.wrong[t]?.[e];
  return a ? /* @__PURE__ */ (0, et.jsx)("p", { className: "trouble", role: "alert", id: `why-${e}`, children: a }) : null;
}
var Bs = (t, e) => At.ui.wrong[t]?.[e] ? { "aria-invalid": "true", "aria-describedby": `why-${e}` } : {}, Ne = ({ title: t, id: e, children: a }) => /* @__PURE__ */ (0, et.jsxs)("section", { className: "lp-part", id: e, children: [
  t && /* @__PURE__ */ (0, et.jsx)("h3", { children: t }),
  a
] }), Vt = ({ children: t }) => /* @__PURE__ */ (0, et.jsx)("p", { className: "hint", children: t }), Rs = ({ f: t, id: e, title: a, open: l, unsaved: n }) => /* @__PURE__ */ (0, et.jsx)("h3", { children: /* @__PURE__ */ (0, et.jsxs)("button", { type: "button", className: "fold-head", "data-f": t, "aria-expanded": l, onClick: () => At.fold(e, l), children: [
  a,
  n && /* @__PURE__ */ (0, et.jsx)(Ms, {}),
  /* @__PURE__ */ (0, et.jsx)(_e, {})
] }) }), a2 = (t) => Array.isArray(t) ? t.map((e, a) => e.code ? /* @__PURE__ */ (0, et.jsx)("code", { children: e.code }, a) : e) : t, Us = ({ field: t, about: e }) => e ? /* @__PURE__ */ (0, et.jsx)("p", { className: "hint", id: `hint-${t}`, children: a2(e) }) : null;
function Gm({ context: t, scope: e, field: a, short: l, ...n }) {
  let u = Ym(At.HINTS[a] && `hint-${a}`, At.ui.wrong[e]?.[a] && `why-${a}`);
  return /* @__PURE__ */ (0, et.jsx)(
    "input",
    {
      type: "text",
      className: Ym("field", l && "short"),
      autoComplete: "off",
      spellCheck: !1,
      "data-f": `${e}${a}`,
      placeholder: At.HINTS[a]?.[1],
      ...Bs(e, a),
      ...n,
      "aria-describedby": u || void 0,
      value: At.valueOf(e, a) ?? "",
      onChange: (i) => At.change(e, a, i.target.value),
      onKeyDown: (i) => {
        i.key === "Enter" && !t.down && (i.preventDefault(), At.enter(e, a));
      }
    }
  );
}
function Iu({ context: t, scope: e, field: a, label: l, about: n = At.HINTS[a]?.[0], ...u }) {
  return /* @__PURE__ */ (0, et.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, et.jsxs)("label", { children: [
      /* @__PURE__ */ (0, et.jsxs)("span", { className: "label", children: [
        l,
        Ga(e, a)
      ] }),
      /* @__PURE__ */ (0, et.jsx)(Gm, { context: t, scope: e, field: a, ...u })
    ] }),
    /* @__PURE__ */ (0, et.jsx)(pl, { scope: e, field: a }),
    /* @__PURE__ */ (0, et.jsx)(Us, { field: a, about: n })
  ] });
}
function vl({ scope: t, field: e, label: a, options: l, about: n, now: u = At.valueOf(t, e), pick: i = (o) => At.change(t, e, o) }) {
  return /* @__PURE__ */ (0, et.jsxs)("fieldset", { className: "set", ...Bs(t, e), children: [
    /* @__PURE__ */ (0, et.jsxs)("legend", { className: "label", children: [
      a,
      Ga(t, e)
    ] }),
    /* @__PURE__ */ (0, et.jsx)("div", { className: "segmented", children: l.map(([o, c, s]) => /* @__PURE__ */ (0, et.jsxs)("label", { children: [
      /* @__PURE__ */ (0, et.jsx)("input", { type: "radio", name: `${t}${e}`, value: o, checked: o === u, disabled: !!s, "data-f": `${t}${e}${o}`, onChange: () => i(o) }),
      /* @__PURE__ */ (0, et.jsx)("span", { children: c })
    ] }, o)) }),
    /* @__PURE__ */ (0, et.jsx)(pl, { scope: t, field: e }),
    [n].flat().filter(Boolean).map((o) => /* @__PURE__ */ (0, et.jsx)(Vt, { children: o }, o))
  ] });
}
function Hs({ scope: t, field: e, options: a, className: l, ...n }) {
  return /* @__PURE__ */ (0, et.jsx)("select", { className: Ym("field", l), "data-f": `${t}${e}`, ...Bs(t, e), ...n, value: At.valueOf(t, e) ?? "", onChange: (u) => At.change(t, e, u.target.value), children: a.map(([u, i]) => /* @__PURE__ */ (0, et.jsx)("option", { value: u, children: i }, u)) });
}
function xs({ scope: t, field: e, label: a, about: l, off: n = !1 }) {
  let u = At.valueOf(t, e) === "yes" && !n;
  return /* @__PURE__ */ (0, et.jsxs)("div", { className: "set", children: [
    /* @__PURE__ */ (0, et.jsxs)(aa, { checked: u, disabled: n, "data-f": `${t}${e}`, hint: l, ...Bs(t, e), onChange: () => At.change(t, e, u ? "no" : "yes"), children: [
      a,
      Ga(t, e)
    ] }),
    /* @__PURE__ */ (0, et.jsx)(pl, { scope: t, field: e })
  ] });
}

// screens/settings/laptop.jsx
var _ = O(R(), 1), { LAPTOP: bt, WORK: q1, USUAL: l2 } = lt;
function n2() {
  let { mode: t } = globalThis;
  return /* @__PURE__ */ (0, _.jsx)(Ne, { title: "How ae looks", children: /* @__PURE__ */ (0, _.jsx)(
    vl,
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
function u2() {
  let { on: t, shut: e, how: a, why: l, still: n, example: u, kinds: i } = Qa.shownNow();
  return /* @__PURE__ */ (0, _.jsxs)(Ne, { title: "Alerts", children: [
    /* @__PURE__ */ (0, _.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, _.jsx)("p", { className: "label", children: t ? "Alerts are on" : e ? /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
        /* @__PURE__ */ (0, _.jsx)("span", { className: "words-bad", children: "! " }),
        "Alerts are blocked"
      ] }) : "Alerts are off" }),
      /* @__PURE__ */ (0, _.jsx)(Vt, { children: l }),
      e && a === "denied" ? /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
        /* @__PURE__ */ (0, _.jsx)(C, { "data-f": "alertscheck", onClick: Qa.check, children: "Check again" }),
        n && /* @__PURE__ */ (0, _.jsx)("p", { className: "hint", role: "status", children: "Checked just now: this browser still blocks them." })
      ] }) : a !== "none" && (t ? /* @__PURE__ */ (0, _.jsx)(C, { "data-f": "alertsoff", onClick: Qa.turnOff, children: "Turn them off" }) : /* @__PURE__ */ (0, _.jsx)(C, { variant: "go", "data-f": "alertson", onClick: Qa.turnOn, children: "Turn them on" })),
      u && /* @__PURE__ */ (0, _.jsxs)("div", { className: "note-box", role: "status", children: [
        /* @__PURE__ */ (0, _.jsx)("small", { children: "How one looks, from your computer:" }),
        /* @__PURE__ */ (0, _.jsx)("b", { children: "Alerts are on" }),
        /* @__PURE__ */ (0, _.jsx)("span", { children: "This is how one looks." })
      ] })
    ] }),
    t && /* @__PURE__ */ (0, _.jsxs)("fieldset", { className: "set", children: [
      /* @__PURE__ */ (0, _.jsx)("legend", { className: "label", children: "Tell me when" }),
      i.map(({ id: o, name: c, about: s, checked: f }) => /* @__PURE__ */ (0, _.jsx)(aa, { checked: f, "data-f": `alert${o}`, hint: s, onChange: () => Qa.flip(o), children: c }, o)),
      /* @__PURE__ */ (0, _.jsx)(Vt, { children: "Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb." })
    ] }),
    /* @__PURE__ */ (0, _.jsx)(Vt, { children: "Saved at once, for this browser only." })
  ] });
}
var i2 = () => /* @__PURE__ */ (0, _.jsxs)("div", { className: "note-box", children: [
  /* @__PURE__ */ (0, _.jsxs)("p", { children: [
    /* @__PURE__ */ (0, _.jsx)("b", { children: wo.CANT.title }),
    wo.CANT.what
  ] }),
  /* @__PURE__ */ (0, _.jsxs)("details", { children: [
    /* @__PURE__ */ (0, _.jsx)("summary", { children: wo.CANT.how }),
    /* @__PURE__ */ (0, _.jsx)("ol", { className: "numbered", children: wo.CANT.steps.map((t) => /* @__PURE__ */ (0, _.jsx)("li", { children: t }, t)) })
  ] })
] });
function Y1({ context: t }) {
  let { most: e, folder_note: a, screens_note: l } = lt.told.get(bt);
  return /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)(n2, {}),
    /* @__PURE__ */ (0, _.jsx)(u2, {}),
    /* @__PURE__ */ (0, _.jsxs)(Ne, { title: "This laptop", children: [
      /* @__PURE__ */ (0, _.jsx)(Iu, { context: t, scope: bt, field: "agents_at_once", label: "Agents at once", about: `Over all projects. ${e} at most.`, inputMode: "numeric", short: !0 }),
      /* @__PURE__ */ (0, _.jsx)(Iu, { context: t, scope: bt, field: "projects_folder", label: "Projects folder", about: `Where your repos are. A whole path, or one starting with ~.${a ? ` ${a}` : ""}` }),
      l && /* @__PURE__ */ (0, _.jsx)(i2, {})
    ] })
  ] });
}
function o2() {
  let t = !lt.toolOf("codex")?.there, e = t ? "claude,codex" : lt.valueOf(bt, "reviewers"), a = lt.valueOf(bt, "review_out"), [l, n] = e.split(",").map(lt.labelOf);
  return /* @__PURE__ */ (0, _.jsxs)(Ne, { title: "Reviews", children: [
    /* @__PURE__ */ (0, _.jsx)(vl, { scope: bt, field: "reviewers", label: "Reviews by", now: e, options: [["codex,claude", t ? "Codex (not on this laptop)" : lt.labelOf("codex"), t], ["claude,codex", lt.labelOf("claude")]] }),
    /* @__PURE__ */ (0, _.jsx)(
      vl,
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
function L1(t, e, a, l) {
  let n = `${t.name}.${e}.${a}`, u = e === "reviews" ? "by level" : l2[t.name]?.[e]?.[a] || "its own", i = [.../* @__PURE__ */ new Set([...t[`${a}s`], lt.told.get(bt).values[n]])];
  return /* @__PURE__ */ (0, _.jsx)(
    Hs,
    {
      scope: bt,
      field: n,
      options: i.map((o) => [o, o === "auto" ? `auto (${u})` : o]),
      "aria-label": `${t.label}, ${l}, ${a}`,
      className: jn(bt, n) ? "edited" : ""
    }
  );
}
function c2() {
  return lt.told.get(bt).tools.filter((t) => t.there || t.name !== "codex").map((t) => {
    let e = q1.some(([a]) => (/* @__PURE__ */ new Set([...t.models, lt.told.get(bt).values[`${t.name}.${a}.model`]])).size > 1);
    return /* @__PURE__ */ (0, _.jsxs)("div", { className: "set", children: [
      /* @__PURE__ */ (0, _.jsx)("h4", { className: "label", children: `${t.label}${t.there ? "" : " (not on this laptop)"}` }),
      /* @__PURE__ */ (0, _.jsxs)("div", { className: "matrix", children: [
        /* @__PURE__ */ (0, _.jsx)("span", { className: "col-head" }),
        /* @__PURE__ */ (0, _.jsx)("span", { className: "col-head", children: e && "model" }),
        /* @__PURE__ */ (0, _.jsx)("span", { className: "col-head", children: "effort" }),
        q1.map(([a, l, n]) => /* @__PURE__ */ (0, _.jsxs)(j1.Fragment, { children: [
          /* @__PURE__ */ (0, _.jsxs)("span", { className: "label", children: [
            l,
            Ga(bt, `${t.name}.${a}.model`) || Ga(bt, `${t.name}.${a}.effort`)
          ] }),
          e ? L1(t, a, "model", l) : /* @__PURE__ */ (0, _.jsx)("span", { className: "none" }),
          L1(t, a, "effort", l),
          ["model", "effort"].map((u) => lt.ui.wrong[bt]?.[`${t.name}.${a}.${u}`] && /* @__PURE__ */ (0, _.jsx)("div", { className: "under", children: /* @__PURE__ */ (0, _.jsx)(pl, { scope: bt, field: `${t.name}.${a}.${u}` }) }, u)),
          t.name === "claude" && /* @__PURE__ */ (0, _.jsx)("p", { className: "hint under", children: n })
        ] }, a))
      ] }),
      !e && /* @__PURE__ */ (0, _.jsx)(Vt, { children: `ae can't list ${t.label}'s models, so it picks its own.` })
    ] }, t.name);
  });
}
function s2() {
  return /* @__PURE__ */ (0, _.jsx)(Ne, { title: "Models and effort", children: lt.chosenThemselves() ? /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)(c2, {}),
    /* @__PURE__ */ (0, _.jsx)(C, { "data-f": "bylevel", onClick: lt.byLevel, children: "Go back to by level" })
  ] }) : /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)("p", { children: "ae picks them by the level of each ticket. Risky work gets the stronger model and more effort." }),
    /* @__PURE__ */ (0, _.jsx)(C, { "data-f": "choosemodels", onClick: lt.chooseMyself, children: "Choose them myself" })
  ] }) });
}
function f2() {
  let t = lt.told.get(bt).tools.map((l) => [l, `${l.name}.permissions`]).filter(([, l]) => lt.told.get(bt).values[l] !== void 0);
  if (!t.length) return null;
  let e = t.some(([, l]) => jn(bt, l)), a = lt.unfolded.has(bt) || e || t.some(([, l]) => lt.ui.wrong[bt]?.[l]);
  return /* @__PURE__ */ (0, _.jsxs)(Ne, { children: [
    /* @__PURE__ */ (0, _.jsx)(Rs, { f: "terminal", id: bt, title: "Only for agents in a terminal", open: a, unsaved: e }),
    !a && /* @__PURE__ */ (0, _.jsx)(Vt, { children: `${t.map(([l]) => l.label).join(" and ")}'s permissions.` }),
    a && /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
      /* @__PURE__ */ (0, _.jsx)(Vt, { children: "No agent of this app goes by these." }),
      t.map(([l, n]) => /* @__PURE__ */ (0, _.jsx)(
        vl,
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
function G1() {
  let t = lt.valueOf(bt, "tool");
  return /* @__PURE__ */ (0, _.jsxs)(_.Fragment, { children: [
    /* @__PURE__ */ (0, _.jsx)(o2, {}),
    /* @__PURE__ */ (0, _.jsx)(s2, {}),
    /* @__PURE__ */ (0, _.jsx)(Ne, { title: "Leads", children: /* @__PURE__ */ (0, _.jsx)(
      vl,
      {
        scope: bt,
        field: "tool",
        label: "The leads' AI tool",
        options: lt.told.get(bt).tools.map((e) => [e.name, `${e.label}${e.there ? "" : " (not on this laptop)"}`, !e.there && e.name !== t]),
        about: ["Leads and builders run on it.", !lt.toolOf(t)?.there && lt.toolOf(t)?.install]
      }
    ) }),
    /* @__PURE__ */ (0, _.jsx)(f2, {})
  ] });
}

// screens/settings/phone.jsx
import { when as r2 } from "../../kit.js";
import * as gl from "../phone-settings.js";
var X = O(R(), 1), qs = (t, e, a, l, n, u) => /* @__PURE__ */ (0, X.jsx)(C, { variant: l, "data-f": e, disabled: !!gl.ui.busy || t.down, onClick: () => gl.press(a, u), children: n }), To = (t) => /* @__PURE__ */ (0, X.jsx)("p", { className: "muted", children: t });
function Qm(t) {
  let [e, ...a] = t.split(/(?<=\.) +/), l = a.length > 1 && a.pop();
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsxs)("p", { className: "trouble", role: "alert", children: [
      /* @__PURE__ */ (0, X.jsx)("b", { children: e }),
      a.length > 0 && ` ${a.join(" ")}`
    ] }),
    l && /* @__PURE__ */ (0, X.jsx)("p", { children: l })
  ] });
}
function d2({ context: t }) {
  let { said: e, busy: a, failed: l } = gl.ui, n = l || e.problem, u = (i) => qs(t, "phonesetup", "phone_setup", "go", a === "phone_setup" ? "Setting up\u2026" : i);
  return n ? /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    Qm(n),
    u("Try again")
  ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)("p", { children: "Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet." }),
    /* @__PURE__ */ (0, X.jsx)("p", { children: "This runs, once:" }),
    /* @__PURE__ */ (0, X.jsx)("pre", { children: e.command }),
    To("It's never opened to the internet: ae doesn't use Funnel."),
    u("Set it up")
  ] });
}
function m2({ rows: t }) {
  let e = t.length + 8, a = t.flatMap((l, n) => [...l].map((u, i) => u === "1" ? `M${i} ${n}h1v1h-1z` : "")).join("");
  return /* @__PURE__ */ (0, X.jsxs)("svg", { className: "qr", viewBox: `-4 -4 ${e} ${e}`, role: "img", "aria-label": "A code for the phone's camera", shapeRendering: "crispEdges", children: [
    /* @__PURE__ */ (0, X.jsx)("rect", { x: "-4", y: "-4", width: e, height: e, fill: "#fff" }),
    /* @__PURE__ */ (0, X.jsx)("path", { fill: "#000", d: a })
  ] });
}
function h2({ context: t }) {
  let { code: e, address: a } = gl.ui.said;
  return /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)("p", { children: "Scan this with the phone's camera." }),
    /* @__PURE__ */ (0, X.jsx)(m2, { rows: e.qr }),
    /* @__PURE__ */ (0, X.jsxs)("p", { className: "muted", children: [
      "Or open ",
      /* @__PURE__ */ (0, X.jsx)("b", { children: a }),
      " on your phone and type"
    ] }),
    /* @__PURE__ */ (0, X.jsx)("p", { className: "codebig", children: e.code }),
    To("It works once, for 5 minutes."),
    qs(t, "phonecancel", "phone_cancel", "quiet", "Cancel")
  ] });
}
var p2 = (t) => new Date(t).toDateString() === (/* @__PURE__ */ new Date()).toDateString(), v2 = (t) => p2(t) ? "Paired today." : `Paired ${new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long" })}.`;
function Xm(t) {
  let e = gl.ui.said.phones;
  return e.length > 0 && /* @__PURE__ */ (0, X.jsx)("ul", { className: "holdings", children: e.map((a) => /* @__PURE__ */ (0, X.jsxs)("li", { children: [
    /* @__PURE__ */ (0, X.jsxs)("span", { children: [
      /* @__PURE__ */ (0, X.jsx)("b", { children: a.name }),
      " ",
      /* @__PURE__ */ (0, X.jsxs)("span", { className: "muted", children: [
        v2(a.paired),
        " ",
        a.here ? "Here now." : `Last here at ${r2(a.seen)}.`
      ] })
    ] }),
    qs(t, `phoneremove${a.id}`, "phone_remove", void 0, "Remove", { id: a.id })
  ] }, a.id)) });
}
function g2({ context: t }) {
  let { said: e, failed: a, removed: l } = gl.ui, n = e.phones.length > 0, u = (i, o) => qs(t, "phonepair", "phone_pair", i, o);
  return e.ran_out ? /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    Xm(t),
    a && Qm(a),
    /* @__PURE__ */ (0, X.jsx)("p", { children: "That code wasn't used in 5 minutes, so it no longer works." }),
    u("go", "Show a new code")
  ] }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    Xm(t) || /* @__PURE__ */ (0, X.jsx)("p", { children: l ? "The phone was removed. It shows nothing of your work any more." : "No phone is paired." }),
    a && Qm(a),
    u(n ? void 0 : "go", n ? "Pair another phone" : "Pair a phone"),
    To("A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here."),
    To("Your Mac does the work, so it has to be awake.")
  ] });
}
function Q1({ context: t }) {
  let { said: e } = gl.ui;
  return e ? /* @__PURE__ */ (0, X.jsx)("div", { className: "lp-phone", children: e.code ? /* @__PURE__ */ (0, X.jsx)(h2, { context: t }) : e.ready ? /* @__PURE__ */ (0, X.jsx)(g2, { context: t }) : /* @__PURE__ */ (0, X.jsxs)(X.Fragment, { children: [
    /* @__PURE__ */ (0, X.jsx)(d2, { context: t }),
    Xm(t)
  ] }) }) : /* @__PURE__ */ (0, X.jsx)("div", { className: "lp-phone", children: To("Looking at Tailscale.") });
}

// screens/settings/project.jsx
var Ls = O(jt(), 1);
import * as K1 from "../../api.js";
import * as J1 from "../health.js";
import { homeless as y2, when as b2 } from "../../kit.js";
import * as W1 from "../now-rules.js";
import * as L from "../settings.js";
import { seeing as S2, tried as N2 } from "../../rules.js";
import * as Gn from "../setup.js";
import * as Et from "../work-settings.js";
var g = O(R(), 1), X1 = "what you said yes to. To change them, tell the lead.", ia = { main: "Main branch", check_command: "Checked with", page_command: "Starts the app", page_address: "Answers at", page_files: "The browser gets", page_setup: "Fetches what it needs", page_data: "Which files are your data", page_listen: "How its command takes the address and port", tickets_repo: "The repo for its tickets" };
function w2({ context: t, id: e, name: a, ask: l, asked: n }) {
  let { ui: u } = Et, i = Et.onIn(e), o = Et.terminal(e), c = o.length === 1, s = t.down || u.going, f = Et.atWork(e), p = (d, h) => u.failed?.id === e && u.failed.part === d && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `${h} ${u.failed.why}` });
  return /* @__PURE__ */ (0, g.jsxs)(Ne, { title: "Work", id: "at-work", children: [
    i ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is on. " }),
        "Agents build here what you approve."
      ] }),
      u.asking === e ? /* @__PURE__ */ (0, g.jsxs)(na, { label: "Switch work off?", children: [
        /* @__PURE__ */ (0, g.jsxs)("p", { children: [
          /* @__PURE__ */ (0, g.jsx)("b", { children: `Switch work off in ${a}? ` }),
          f > 0 && `${f === 1 ? "The builder that's at work is" : `The ${f} at work are`} stopped. `,
          "Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again."
        ] }),
        /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
          /* @__PURE__ */ (0, g.jsx)(C, { "data-f": "nevermind", onClick: Et.shut, children: "Never mind" }),
          /* @__PURE__ */ (0, g.jsx)(C, { "data-f": "workoffsure", disabled: s, onClick: () => Et.switchOff(e), children: "Switch it off" })
        ] })
      ] }) : /* @__PURE__ */ (0, g.jsx)(C, { "data-f": "workoff", disabled: s, onClick: () => Et.ask(e), children: "Switch work off" }),
      p("work", "Not switched off."),
      o.length > 0 && /* @__PURE__ */ (0, g.jsx)(Vt, { children: `${Et.names(o)} may still be open in a terminal. ae can't see what ${c ? "it does" : "they do"} there, or stop ${c ? "it" : "them"}: let ${c ? "it" : "them"} finish, or close ${c ? "it" : "them"}.` })
    ] }) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsxs)("p", { children: [
        /* @__PURE__ */ (0, g.jsx)("b", { children: "Work is off. " }),
        "You can talk to the lead, and nothing is built here."
      ] }),
      !n && /* @__PURE__ */ (0, g.jsx)(C, { "data-f": "asklead", disabled: s || !l, onClick: () => Et.askLead(l), children: "Have the lead ask me" })
    ] }),
    /* @__PURE__ */ (0, g.jsxs)("div", { children: [
      /* @__PURE__ */ (0, g.jsxs)(gt, { muted: !0, "data-f": "holds", "aria-expanded": u.holds, onClick: Et.holds, children: [
        "What holds an agent, and what doesn't",
        /* @__PURE__ */ (0, g.jsx)(_e, {})
      ] }),
      u.holds && /* @__PURE__ */ (0, g.jsx)("ul", { className: "bullets", children: Et.held(e).map((d) => /* @__PURE__ */ (0, g.jsx)("li", { children: d }, d)) })
    ] })
  ] });
}
function T2({ context: t, id: e }) {
  let { ui: a } = Et, l = Et.foldersIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(Ne, { title: "Folders the lead may read", children: [
    l.length ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(Vt, { children: "Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut." }),
      /* @__PURE__ */ (0, g.jsx)("ul", { className: "holdings", children: l.map((n, u) => /* @__PURE__ */ (0, g.jsxs)("li", { children: [
        /* @__PURE__ */ (0, g.jsx)("code", { children: y2(n) }),
        /* @__PURE__ */ (0, g.jsx)(C, { "data-f": `take${u}`, disabled: t.down || a.going, onClick: () => Et.takeBack(e, n, u), children: "Take it back" })
      ] }, n)) })
    ] }) : /* @__PURE__ */ (0, g.jsx)(Vt, { children: "None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here." }),
    a.failed?.id === e && a.failed.part === "folders" && /* @__PURE__ */ (0, g.jsx)("p", { className: "trouble", role: "alert", children: `Not taken back. ${a.failed.why}` }),
    a.took?.id === e && !l.includes(a.took.folder) && /* @__PURE__ */ (0, g.jsx)("p", { className: "hint folderhead", tabIndex: -1, role: "status", children: "Taken back. The lead asks again from its next look on. What it has read stays in its conversation." })
  ] });
}
var Eo = (t) => /* @__PURE__ */ (0, g.jsx)("code", { children: t });
function Vm(t, e, a, l, n) {
  let u = ia[a], i = `${e}|${a}`, o = L.told.get(e).values[a] ?? "", c = L.ui.editing === i || !!L.ui.wrong[e]?.[a] || jn(e, a), s = l ?? o, p = l != null && o !== l && (o || a === "check_command") && ["main", "check_command"].includes(a) && (a === "check_command" ? /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved here: ",
    o ? Eo(o) : "nothing",
    ". Used when work is next switched on, if the lead names no check. To change it now, have the lead look again."
  ] }) : /* @__PURE__ */ (0, g.jsxs)("small", { className: "next", children: [
    "Saved for next time: ",
    Eo(o),
    ". It counts once you switch work off and on again, unless the lead names another."
  ] }));
  if (c) {
    let d = L.valueOf(e, a);
    return /* @__PURE__ */ (0, g.jsxs)(Ls.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
      /* @__PURE__ */ (0, g.jsx)("dd", { children: /* @__PURE__ */ (0, g.jsxs)("div", { className: "edit", "data-key": i, children: [
        l != null && s !== d && /* @__PURE__ */ (0, g.jsxs)("small", { children: [
          "Now: ",
          s ? Eo(s) : "nothing"
        ] }),
        a === "main" ? /* @__PURE__ */ (0, g.jsx)($m, { id: e }) : /* @__PURE__ */ (0, g.jsx)(Gm, { context: t, scope: e, field: a, "aria-label": u }),
        /* @__PURE__ */ (0, g.jsx)(pl, { scope: e, field: a }),
        /* @__PURE__ */ (0, g.jsx)(Us, { field: a, about: L.HINTS[a][0] }),
        Ga(e, a),
        /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": `cancel${i}`, onClick: () => L.cancel(e, a), children: "Cancel" })
      ] }) })
    ] }, a);
  }
  return /* @__PURE__ */ (0, g.jsxs)(Ls.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: u }),
    /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
      /* @__PURE__ */ (0, g.jsxs)("div", { className: "value", children: [
        s ? Eo(s) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
        /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": `change${i}`, "aria-label": `Change: ${u}`, onClick: () => L.opens(e, a), children: "Change" })
      ] }),
      n,
      p
    ] })
  ] }, a);
}
var Yn = (t, e, a) => /* @__PURE__ */ (0, g.jsxs)(Ls.Fragment, { children: [
  /* @__PURE__ */ (0, g.jsx)("dt", { children: t }),
  /* @__PURE__ */ (0, g.jsxs)("dd", { children: [
    e ? Eo(e) : /* @__PURE__ */ (0, g.jsx)("span", { children: "Nothing" }),
    a
  ] })
] }, t);
function $m({ id: t }) {
  let e = L.told.get(t), a = ["hint-main", L.ui.wrong[t]?.main && "why-main"].filter(Boolean).join(" ");
  return /* @__PURE__ */ (0, g.jsx)(Hs, { scope: t, field: "main", options: (e.branches.length ? e.branches : [e.values.main]).map((l) => [l, l]), "aria-label": ia.main, "aria-describedby": a });
}
function E2({ context: t, see: e }) {
  let a = Gn.pictureUrl(e, t.draw);
  return a ? /* @__PURE__ */ (0, g.jsx)("figure", { className: "shot small-shot", children: /* @__PURE__ */ (0, g.jsx)("img", { src: a, width: e.width, height: e.height, alt: "Picture of the app" }) }) : /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: Gn.noPicture(a) });
}
function z2(t, e) {
  let a = L.told.get(e), l = L.onIn(e), n = l || L.lastYes(e), u = L.askedOf(e), i = L.leadOf(e, n), o = { tell: t.tell }, c = () => Gn.tell(o, i, "Please look at how the project is set up again."), s = (H, B, A, ft) => /* @__PURE__ */ (0, g.jsx)(C, { "data-f": H, variant: A, disabled: t.down || !i, onClick: B, children: ft }), f = (H, B) => s("openchat", () => {
    location.hash = W1.talk(u?.conversation || n.outcome.see?.planning || n.conversation);
  }, B, H);
  if (u) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      "The lead has found how. ",
      /* @__PURE__ */ (0, g.jsx)("b", { children: "It waits for your yes." })
    ] }),
    f("Read and answer", "needs")
  ] });
  if (!n) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once." }),
    s("setup", () => Gn.tell(o, i, "I'd like to set this project up. Look up how it's run and checked, and ask me."), void 0, "Set it up now")
  ] });
  let { about: p, outcome: d } = n, h = S2(n), b = N2(n), T = d.see || {}, U = l && p.page_command && /* @__PURE__ */ (0, g.jsx)(Vt, { children: `Its app's command, address, files and fetch command are ${X1}` });
  if (l && L.trying(n)) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { children: "ae is trying it now." }),
    U,
    f("See how it goes")
  ] });
  if (l && h === "failed") return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "! Agents can't see this app. " }),
      T.why,
      " Planning here waits."
    ] }),
    U,
    /* @__PURE__ */ (0, g.jsxs)("div", { className: "acts", children: [
      f("See what to do", "go"),
      s("tryagain", () => t.tell(() => K1.post("retry", { decision: n.id, part: "try" })), void 0, "Try again")
    ] })
  ] });
  let m = { passed: "Passed", failed: "Didn't pass when ae tried it", anyway: "Didn't pass, and you said to go on" }[b], r = p.own?.length > 0 && /* @__PURE__ */ (0, g.jsx)("small", { children: `${p.own.join(", ")} is your own data.` }), v = !a.why_not, y = v && L.valueOf(e, "stays") === "yes" && !a.gone, k = () => p.page_command ? l || !v ? [
    Yn(ia.page_command, p.page_command),
    Yn(ia.page_address, p.page_address),
    Yn(ia.page_files, p.page_files, r),
    Yn(ia.page_setup, p.page_setup, l && /* @__PURE__ */ (0, g.jsx)("small", { children: `These four are ${X1}` }))
  ] : L.APP.map((H) => Vm(t, e, H, null)) : /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("dt", { children: "The app" }),
    /* @__PURE__ */ (0, g.jsx)("dd", { children: a.values?.page_command ? "Run as set under More settings." : "No screen yet. ae asks when the first one appears." })
  ] });
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    v && /* @__PURE__ */ (0, g.jsx)(Vt, { children: l ? "Work is on: ae goes by what you said yes to." : "Work is off, so no yes counts. Lines with Change are what's saved here, and the others are from your last yes." }),
    /* @__PURE__ */ (0, g.jsxs)("dl", { className: "pairs", children: [
      y ? Vm(t, e, "main", l ? p.into : null) : Yn(ia.main, p.into),
      p.setup && Yn("Gets a copy ready", p.setup),
      v ? Vm(t, e, "check_command", l ? p.checks : null, l && p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })) : Yn(ia.check_command, p.checks, p.checks && /* @__PURE__ */ (0, g.jsx)("small", { children: m })),
      k()
    ] }),
    h === "cant" ? /* @__PURE__ */ (0, g.jsxs)("p", { children: [
      /* @__PURE__ */ (0, g.jsx)("b", { children: "No agent can look at it on this laptop. " }),
      "Planning goes on."
    ] }) : h === "passed" && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      /* @__PURE__ */ (0, g.jsx)(E2, { context: t, see: T }),
      /* @__PURE__ */ (0, g.jsx)(Vt, { children: `Seen ${b2(T.at)}. ae looks again each time planning starts.` })
    ] }),
    /* @__PURE__ */ (0, g.jsx)("div", { children: s("lookagain", c, void 0, "Have the lead look again") })
  ] });
}
function O2({ context: t, id: e }) {
  let a = L.told.get(e), l = L.moreFields(e), n = L.onIn(e) || L.lastYes(e), u = L.valueOf(e, "stays") === "yes", i = l.some((f) => jn(e, f)), o = L.unfolded.has(e) || i || l.some((f) => L.ui.wrong[e]?.[f]), c = l.includes("check_command") ? "Its check command, how its app is run, and what's only for a terminal." : l.includes("page_command") ? "How its app is run, and what's only for a terminal." : "Pictures for a walkthrough, and what's only for a terminal.", s = (f) => /* @__PURE__ */ (0, g.jsx)(Iu, { context: t, scope: e, field: f, label: ia[f] }, f);
  return /* @__PURE__ */ (0, g.jsxs)(Ne, { id: "at-more", children: [
    /* @__PURE__ */ (0, g.jsx)(Rs, { f: `${e}more`, id: e, title: "More settings", open: o, unsaved: i }),
    !o && /* @__PURE__ */ (0, g.jsx)(Vt, { children: c }),
    o && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
      l.includes("main") && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            ia.main,
            Ga(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)($m, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(pl, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(Us, { field: "main", about: L.HINTS.main[0] })
      ] }),
      l.includes("check_command") && s("check_command"),
      l.includes("page_command") && /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        /* @__PURE__ */ (0, g.jsx)("h4", { children: "How its app is run" }),
        /* @__PURE__ */ (0, g.jsx)(Vt, { children: "Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these." }),
        L.APP.map(s)
      ] }),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "For a walkthrough's pictures" }),
      s("page_data"),
      s("page_listen"),
      /* @__PURE__ */ (0, g.jsx)("h4", { children: "Only for agents in a terminal" }),
      /* @__PURE__ */ (0, g.jsx)(Vt, { children: "No agent of this app goes by these." }),
      /* @__PURE__ */ (0, g.jsx)(xs, { scope: e, field: "install_dependencies", label: "Install dependencies in each new worktree", about: n?.about.setup ? /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
        "This app gets its copies ready with ",
        /* @__PURE__ */ (0, g.jsx)("code", { children: n.about.setup }),
        "."
      ] }) : "This app uses the command that you say yes to." }),
      /* @__PURE__ */ (0, g.jsx)(xs, { scope: e, field: "copy_env_files", label: "Copy .env files into each new worktree", about: "This app never does: they stay out of an agent's folder." }),
      /* @__PURE__ */ (0, g.jsx)(
        xs,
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
var Zm = (t, e) => /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": `jump${t}`, onClick: () => document.querySelector(`#at-${t}`)?.scrollIntoView({ block: "start" }), children: e }), V1 = ({ id: t }) => /* @__PURE__ */ (0, g.jsx)(Ne, { children: /* @__PURE__ */ (0, g.jsx)("p", { children: /* @__PURE__ */ (0, g.jsx)(gt, { "data-f": "tohealth", onClick: () => {
  location.hash = J1.address(t);
}, children: "Health: tests, time and old folders \u203A" }) }) });
function Z1(t, e, a) {
  let l = L.onIn(e);
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    (!a.why_not || l) && /* @__PURE__ */ (0, g.jsx)(w2, { context: t, id: e, name: L.nameOf(e), ask: L.leadOf(e, l), asked: !!L.askedOf(e) }),
    /* @__PURE__ */ (0, g.jsx)(T2, { context: t, id: e })
  ] });
}
var $1 = (t, e) => /* @__PURE__ */ (0, g.jsx)(Ne, { title: "How it's set up", id: "at-setup", children: z2(t, e) });
function F1({ context: t, id: e }) {
  let a = L.told.get(e);
  if (!a) return /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: L.ui.trouble || "Looking at it." });
  if (a.why_not) return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    /* @__PURE__ */ (0, g.jsx)("p", { className: "muted", children: a.why_not }),
    /* @__PURE__ */ (0, g.jsx)(V1, { id: e }),
    Z1(t, e, a),
    $1(t, e)
  ] });
  let l = L.valueOf(e, "stays") === "yes", n = L.valueOf(e, "tickets") === "github", u = L.onIn(e)?.about;
  return /* @__PURE__ */ (0, g.jsxs)(g.Fragment, { children: [
    a.answered === !1 && /* @__PURE__ */ (0, g.jsxs)("div", { className: "note-box", children: [
      /* @__PURE__ */ (0, g.jsx)("p", { children: "These have no answers from you yet. What's here is a suggestion." }),
      !L.edits.has(e) && /* @__PURE__ */ (0, g.jsx)(C, { "data-f": "asis", onClick: () => L.asIs(e), children: "Use them as they are" })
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
      Zm("work", "Work"),
      Zm("setup", "How it's set up"),
      Zm("more", "More settings")
    ] }),
    /* @__PURE__ */ (0, g.jsxs)(Ne, { children: [
      /* @__PURE__ */ (0, g.jsx)(vl, { scope: e, field: "stays", label: "Its work", options: [["yes", "stays on this laptop"], ["no", a.on_github ? "goes to GitHub" : "may be pushed", !a.may_leave]], about: !a.may_leave && "It has no copy anywhere else." }),
      a.gone && l && /* @__PURE__ */ (0, g.jsxs)("div", { className: "set", children: [
        /* @__PURE__ */ (0, g.jsxs)("label", { children: [
          /* @__PURE__ */ (0, g.jsxs)("span", { className: "label", children: [
            ia.main,
            Ga(e, "main")
          ] }),
          /* @__PURE__ */ (0, g.jsx)($m, { id: e })
        ] }),
        /* @__PURE__ */ (0, g.jsx)(pl, { scope: e, field: "main" }),
        /* @__PURE__ */ (0, g.jsx)(Vt, { children: /* @__PURE__ */ (0, g.jsx)("b", { children: `It was ${a.gone}, which isn't there any more. Choose where finished work goes.` }) })
      ] }),
      /* @__PURE__ */ (0, g.jsx)(
        vl,
        {
          scope: e,
          field: "tickets",
          label: "Its tickets",
          options: [["files", "files on this laptop", !a.has_gh && n], ["github", "GitHub Issues", !a.has_gh]],
          about: [!a.has_gh && "GitHub Issues need gh, which isn't on this laptop or doesn't run.", "Tickets it has now stay where they are. It counts at once."]
        }
      ),
      n && /* @__PURE__ */ (0, g.jsx)(Iu, { context: t, scope: e, field: "tickets_repo", label: ia.tickets_repo })
    ] }),
    /* @__PURE__ */ (0, g.jsx)(V1, { id: e }),
    Z1(t, e, a),
    $1(t, e),
    /* @__PURE__ */ (0, g.jsx)(O2, { context: t, id: e })
  ] });
}

// screens/settings/screen.jsx
var x = O(R(), 1), { LAPTOP: Pu, LIST: Wm } = j, I1 = (t, e) => `${Wm}/${t}${e ? `/${encodeURIComponent(e)}` : ""}`, P1 = (t) => /* @__PURE__ */ (0, x.jsx)("ul", { children: t.map((e, a) => /* @__PURE__ */ (0, x.jsxs)("li", { children: [
  e.what,
  e.now && /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
    ": ",
    /* @__PURE__ */ (0, x.jsx)("span", { className: "muted", children: e.was }),
    " \u2192 ",
    /* @__PURE__ */ (0, x.jsx)("b", { children: e.now })
  ] })
] }, a)) }), js = (t) => j.narrow() && t.length > 1 ? /* @__PURE__ */ (0, x.jsxs)("details", { open: j.ui.listOpen, onToggle: (e) => {
  j.ui.listOpen = e.target.open;
}, children: [
  /* @__PURE__ */ (0, x.jsx)("summary", { children: `${t.length} changes` }),
  P1(t)
] }) : P1(t), Km = (t) => /* @__PURE__ */ (0, x.jsx)("p", { className: "trouble", role: "alert", children: t });
function k2(t) {
  let { asking: e, saved: a, saving: l, trouble: n, failed: u, wrong: i, elsewhere: o } = j.ui, c = t.down;
  if (e) {
    let [h, ...b] = e.question.split(`
`).sort((U, m) => m.endsWith("?") - U.endsWith("?")), T = j.pending();
    return /* @__PURE__ */ (0, x.jsx)("div", { className: "savebar", role: "group", "aria-label": h, children: /* @__PURE__ */ (0, x.jsxs)("div", { className: "confirm", children: [
      /* @__PURE__ */ (0, x.jsx)("h3", { tabIndex: -1, children: `${j.nameOf(e.scope)}: ${h}` }),
      b.map((U) => /* @__PURE__ */ (0, x.jsx)("p", { children: U }, U)),
      a && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Already saved:" }),
        js(a.list)
      ] }),
      T.length > 0 && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Yes saves:" }),
        js(T)
      ] }),
      /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
        /* @__PURE__ */ (0, x.jsx)(C, { variant: "needs", "data-f": "agree", disabled: c, onClick: j.agree, children: "Yes, and save" }),
        /* @__PURE__ */ (0, x.jsx)(C, { "data-f": "goback", onClick: j.goBack, children: "No, go back" })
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
        js(a.list)
      ] }),
      d && /* @__PURE__ */ (0, x.jsxs)("div", { children: [
        c && Km("ae isn't running. What you changed stays here, and can be saved once it's back."),
        u && !c && Km(`Not saved. ${u}`),
        n && !c && Km(`ae couldn't read them. ${n}`),
        [...o].map(([h, b]) => /* @__PURE__ */ (0, x.jsxs)("p", { className: "trouble", role: "alert", children: [
          `${h === Pu ? "" : `${j.nameOf(h)}: `}${b} `,
          /* @__PURE__ */ (0, x.jsx)(gt, { "data-f": `read${h}`, onClick: () => j.readAgain(h), children: "Read them again" })
        ] }, h)),
        f > 0 && /* @__PURE__ */ (0, x.jsx)("p", { className: "trouble", children: p.length ? `Not saved. ${p.join(" and ")}: its tickets can't move yet. Why is under \u201CIts tickets\u201D.` : "Not saved. Put right what's marked, and save again." }),
        s.length > 0 && /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
          /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "Not saved yet:" }),
          js(s)
        ] })
      ] })
    ] }),
    s.length > 0 && /* @__PURE__ */ (0, x.jsxs)("div", { className: "acts", children: [
      /* @__PURE__ */ (0, x.jsx)(C, { variant: "quiet", "data-f": "putback", disabled: l, onClick: j.putBack, children: "Put it back" }),
      /* @__PURE__ */ (0, x.jsx)(C, { variant: "go", "data-f": "savesettings", disabled: l || c || o.size > 0, onClick: () => j.save(), children: l ? "Saving..." : "Save" })
    ] })
  ] }) });
}
var tb = (t) => [...j.edits].some(([e, a]) => e === Pu && Object.keys(a).some((l) => (/^(projects_folder|agents_at_once)$/.test(l) ? "general" : "tools") === t));
function C2(t) {
  if (t === "general") return Jm.trouble() ? `Light or dark, ${Jm.trouble()}, this laptop` : "Light or dark, alerts, this laptop";
  if (t === "phone") return "Use ae from your phone";
  if (!j.told.get(Pu)) return "";
  let a = j.toolOf("codex")?.there ? j.valueOf(Pu, "reviewers").split(",")[0] : "claude";
  return `${j.labelOf(j.valueOf(Pu, "tool"))} builds, ${j.labelOf(a)} reviews`;
}
function _2(t, e) {
  return e.id === "projects" ? t.down && !j.told.has(e.project) ? /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "ae isn't running." }) : /* @__PURE__ */ (0, x.jsx)(F1, { context: t, id: e.project }) : e.id === "phone" ? /* @__PURE__ */ (0, x.jsx)(Q1, { context: t }) : j.told.get(Pu) ? e.id === "tools" ? /* @__PURE__ */ (0, x.jsx)(G1, {}) : /* @__PURE__ */ (0, x.jsx)(Y1, { context: t }) : /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: t.down ? "ae isn't running." : j.ui.trouble || "Looking at what's on this laptop." });
}
function eb({ context: t, at: e, back: a }) {
  let l = [...t.kept.projects.values()], n = () => La(t, Wm), u = k2(t), i = (c, s, f, p, d, h) => /* @__PURE__ */ (0, x.jsx)(
    Ae,
    {
      id: c,
      name: f,
      why: d ? `${p ? `${p} \xB7 ` : ""}not saved` : p,
      tone: "muted",
      "data-f": s,
      mark: d ? /* @__PURE__ */ (0, x.jsx)("i", { className: "dot-unsaved", "aria-hidden": "true" }) : void 0,
      current: h === location.hash,
      onOpen: () => Fl(t, Wm, h)
    },
    c
  ), o = null;
  if (e.id) {
    let c = e.id !== "projects" || t.kept.projects.has(e.project), s = e.id === "projects" ? j.nameOf(e.project) : j.SECTIONS[e.id], f = e.id === "projects" ? j.edits.has(e.project) : tb(e.id);
    o = /* @__PURE__ */ (0, x.jsx)(ce, { label: s || "Settings", title: /* @__PURE__ */ (0, x.jsx)("span", { tabIndex: -1, "data-f": "setitle", children: s || "Settings" }), aside: f && /* @__PURE__ */ (0, x.jsx)(Ms, {}), onClose: n, foot: u, children: /* @__PURE__ */ (0, x.jsx)("div", { className: "lp-form", "data-f": `settings:${e.id}/${e.project}`, inert: j.ui.saving, children: c ? _2(t, e) : t.ready && /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "This project isn't here." }) }) }, `${e.id}/${e.project}`);
  }
  return /* @__PURE__ */ (0, x.jsxs)(
    Qe,
    {
      name: "settings",
      side: se,
      kind: "settings",
      usual: "half",
      banner: ua(t),
      opened: o,
      foot: !o && u,
      head: /* @__PURE__ */ (0, x.jsxs)(x.Fragment, { children: [
        /* @__PURE__ */ (0, x.jsx)("button", { type: "button", className: "back narrow-only", "data-f": "setback", "aria-label": "Back", onClick: a, children: "\u2039" }),
        /* @__PURE__ */ (0, x.jsx)("h1", { tabIndex: -1, children: "Settings" })
      ] }),
      children: [
        /* @__PURE__ */ (0, x.jsx)(be, { title: "This laptop", children: Object.entries(j.SECTIONS).map(([c, s]) => i(c, `sec:${c}`, s, C2(c), tb(c), I1(c))) }),
        /* @__PURE__ */ (0, x.jsx)(be, { title: "Projects", children: l.map((c) => i(`project:${c.id}`, `set${c.id}`, c.name, j.standing(c.id), j.edits.has(c.id), I1("projects", c.id))) }),
        !l.length && t.ready && /* @__PURE__ */ (0, x.jsx)("p", { className: "muted", children: "There are no projects yet." })
      ]
    }
  );
}

// screens/index.jsx
var ga = O(R(), 1);
import * as ab from "../settings.js";
var A2 = ["now", "chats", "decided", "health", "new", "plan", "settings"], $z = km, Kz = nn, ti = null;
function Jz(t, e) {
  if (ti && ti.host !== t && (ti.root.unmount(), ti = null), !t) return;
  ti ||= { host: t, root: (0, Im.createRoot)(t) };
  let a = so(() => e(zs));
  globalThis.redraw.around(t, () => (0, Fm.flushSync)(() => ti.root.render(/* @__PURE__ */ (0, ga.jsx)("div", { className: "app", children: /* @__PURE__ */ (0, ga.jsx)(F0, { view: a }) }))));
}
var ei = null, Ys = null, zo = "";
function Wz(t, e, a) {
  let l = A2.includes(e.view) ? e.view : "";
  if (ei || (ei = document.getElementById("screens")), l !== zo && (zo === "plan" && (Am(), document.body.classList.remove("selecting")), zo === "decided" && t1(), zo === "new" && m1(), zo = l), ei.hidden = !l, !l && !Ys) return;
  Ys || (Ys = (0, Im.createRoot)(ei)), l === "plan" && Dm(t, e.project, e.open);
  let n = l && /* @__PURE__ */ (0, ga.jsx)("div", { className: "app", children: l === "now" ? /* @__PURE__ */ (0, ga.jsx)(W0, { context: t, view: a.now }) : l === "chats" ? /* @__PURE__ */ (0, ga.jsx)(P0, { context: t, view: a.chats }) : l === "plan" ? /* @__PURE__ */ (0, ga.jsx)(x1, { project: e.project, needs: a.needs }) : l === "health" ? /* @__PURE__ */ (0, ga.jsx)(u1, { context: t, at: e, back: a.back }) : l === "decided" ? /* @__PURE__ */ (0, ga.jsx)(e1, { context: t, at: e }) : l === "settings" ? /* @__PURE__ */ (0, ga.jsx)(eb, { context: t, at: e, back: a.settingsBack }) : /* @__PURE__ */ (0, ga.jsx)(d1, { context: t, back: a.newBack }) });
  globalThis.redraw.around(ei, () => (0, Fm.flushSync)(() => Ys.render(n || null)));
}
function Fz(t, e) {
  let { ui: a } = Rm;
  if (e.view === "plan") {
    if (a.edit || a.panel || a.picking || a.answering) a.edit = a.panel = a.picking = a.answering = null;
    else if (a.open) {
      ml();
      return;
    } else if (a.picked.size) a.picked.clear();
    else return;
    t.draw();
    return;
  }
  if (e.view === "settings") {
    if (ab.shutAsk()) return;
    if (!e.id) {
      location.hash = "#now";
      return;
    }
  }
  ei?.querySelector(".pane .head .back")?.click?.();
}
export {
  A2 as VIEWS,
  Jz as chat,
  Wz as draw,
  Fz as escape,
  $z as focusNew,
  Kz as stale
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
