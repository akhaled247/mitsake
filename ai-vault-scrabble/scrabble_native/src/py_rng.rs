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

pub fn weighted_index(
    py: Python<'_>,
    rng_state: &Bound<'_, PyAny>,
    weights: &[f64],
) -> PyResult<(usize, Py<PyAny>)> {
    if weights.is_empty() {
        return Err(pyo3::exceptions::PyValueError::new_err("empty weights"));
    }
    let random = py.import_bound("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let population = PyList::new_bound(py, (0..weights.len()).collect::<Vec<usize>>());
    let kwargs = pyo3::types::PyDict::new_bound(py);
    kwargs.set_item("weights", PyList::new_bound(py, weights))?;
    kwargs.set_item("k", 1usize)?;
    let picked = rnd.call_method("choices", (population,), Some(&kwargs))?;
    let idx = picked.get_item(0)?.extract::<usize>()?;
    Ok((idx, rnd.call_method0("getstate")?.unbind()))
}
