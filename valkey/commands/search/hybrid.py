from typing import Dict, List, Optional, Union

from .aggregation import AggregateRequest


class HybridRequest(AggregateRequest):
    """Hybrid search request for ``FT.HYBRID``."""

    def __init__(self) -> None:
        super().__init__()
        self._search_args: List = []
        self._vsim_args: List = []
        self._combine_args: List = []
        self._timeout: Optional[int] = None

    def search(
        self, query: str, scorer: Optional[str] = None, yield_score_as: Optional[str] = None
    ) -> "HybridRequest":
        args: List = ["SEARCH", query]
        if scorer is not None:
            args += ["SCORER", scorer]
        if yield_score_as is not None:
            args += ["YIELD_SCORE_AS", yield_score_as]
        self._search_args = args
        return self

    def vsim(
        self,
        field: str,
        param: str,
        k: Optional[int] = None,
        ef_runtime: Optional[int] = None,
        shard_k_ratio: Optional[float] = None,
        filter: Optional[str] = None,
        policy: Optional[str] = None,
        batch_size: Optional[int] = None,
        yield_score_as: Optional[str] = None,
    ) -> "HybridRequest":
        f = field if field.startswith("@") else f"@{field}"
        p = param if param.startswith("$") else f"${param}"
        args: List = ["VSIM", f, p]
        knn = [
            x
            for k_, v_ in (("K", k), ("EF_RUNTIME", ef_runtime), ("SHARD_K_RATIO", shard_k_ratio))
            if v_ is not None
            for x in (k_, str(v_))
        ]
        if knn:
            args += ["KNN", str(len(knn)), *knn]
        if filter is not None:
            fargs: List = [filter]
            if policy is not None:
                fargs += ["POLICY", policy]
                if batch_size is not None:
                    fargs += ["BATCH_SIZE", str(batch_size)]
            elif batch_size is not None:
                raise ValueError("batch_size requires policy")
            args += ["FILTER", str(len(fargs)), *fargs]
        elif policy is not None or batch_size is not None:
            raise ValueError("policy and batch_size require filter")
        if yield_score_as is not None:
            args += ["YIELD_SCORE_AS", yield_score_as]
        self._vsim_args = args
        return self

    def _set_combine(
        self, method: str, args: List, window: Optional[int], yield_score_as: Optional[str]
    ) -> "HybridRequest":
        if window is not None:
            args += ["WINDOW", str(window)]
        if yield_score_as is not None:
            args += ["YIELD_SCORE_AS", yield_score_as]
        self._combine_args = ["COMBINE", method, str(len(args)), *args]
        return self

    def combine_rrf(
        self, constant: Optional[float] = None, window: Optional[int] = None, yield_score_as: Optional[str] = None
    ) -> "HybridRequest":
        args = ["CONSTANT", str(constant)] if constant is not None else []
        return self._set_combine("RRF", args, window, yield_score_as)

    def combine_linear(
        self, alpha: Optional[float] = None, beta: Optional[float] = None, window: Optional[int] = None, yield_score_as: Optional[str] = None
    ) -> "HybridRequest":
        args = [x for k_, v_ in (("ALPHA", alpha), ("BETA", beta)) if v_ is not None for x in (k_, str(v_))]
        return self._set_combine("LINEAR", args, window, yield_score_as)

    def combine_function(
        self, expr: str, window: Optional[int] = None, yield_score_as: Optional[str] = None
    ) -> "HybridRequest":
        return self._set_combine("FUNCTION", ["EXPR", expr], window, yield_score_as)

    def timeout(self, timeout_ms: int) -> "HybridRequest":
        self._timeout = timeout_ms
        return self

    def build_args(
        self, query_params: Optional[Dict[str, Union[str, int, float, bytes]]] = None
    ) -> List:
        if not self._search_args or not self._vsim_args:
            raise ValueError("HybridRequest requires both search() and vsim()")
        ret: List = [*self._search_args, *self._vsim_args, *self._combine_args]
        if self._dialect:
            ret += ["DIALECT", self._dialect]
        if self._loadall:
            ret += ["LOAD", "*"]
        elif self._loadfields:
            ret += ["LOAD", str(len(self._loadfields)), *self._loadfields]
        if query_params:
            ret += ["PARAMS", len(query_params) * 2]
            for key, value in query_params.items():
                ret += [key, value]
        if self._timeout is not None:
            ret += ["TIMEOUT", str(self._timeout)]
        return ret + self._cursor + self._aggregateplan
