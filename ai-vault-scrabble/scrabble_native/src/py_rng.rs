//! Python ``random.Random`` shuffle for parity with CPython.

use pyo3::prelude::*;
use pyo3::types::PyList;

pub fn shuffle_strings(
    py: Python<'_>,
    rng_state: &Bound<'_, PyAny>,
    items: &mut Vec<String>,
) -> PyResult<Py<PyAny>> {
    let random = py.import_bound("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let py_list = PyList::new_bound(py, items.as_slice());
    rnd.call_method1("shuffle", (py_list.clone(),))?;
    let mut out = Vec::with_capacity(py_list.len());
    for item in py_list.iter() {
        out.push(item.extract::<String>()?);
    }
    *items = out;
    Ok(rnd.call_method0("getstate")?.unbind())
}
