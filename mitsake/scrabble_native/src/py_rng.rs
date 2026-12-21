//! Python ``random.Random`` shuffle for parity with CPython.

use pyo3::prelude::*;
use pyo3::types::PyList;

/// Uniform ``k``-subset without replacement via CPython ``Random.sample``.
pub fn sample_strings_subset(
    py: Python<'_>,
    rng_state: &Bound<'_, PyAny>,
    population: &[String],
    k: usize,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    if k > population.len() {
        return Err(pyo3::exceptions::PyValueError::new_err(format!(
            "cannot sample {k} tiles from pool of {}",
            population.len()
        )));
    }
    let random = py.import("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let py_list = PyList::new(py, population)?;
    let sampled = rnd.call_method1("sample", (py_list, k))?;
    let out: Vec<String> = sampled.extract()?;
    Ok((out, rnd.call_method0("getstate")?.unbind()))
}

pub fn shuffle_strings(
    py: Python<'_>,
    rng_state: &Bound<'_, PyAny>,
    items: &mut Vec<String>,
) -> PyResult<Py<PyAny>> {
    let random = py.import("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let py_list = PyList::new(py, items.as_slice())?;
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
    let random = py.import("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let population = PyList::new(py, (0..weights.len()).collect::<Vec<usize>>())?;
    let kwargs = pyo3::types::PyDict::new(py);
    kwargs.set_item("weights", PyList::new(py, weights)?)?;
    kwargs.set_item("k", 1usize)?;
    let picked = rnd.call_method("choices", (population,), Some(&kwargs))?;
    let idx = picked.get_item(0)?.extract::<usize>()?;
    Ok((idx, rnd.call_method0("getstate")?.unbind()))
}

pub fn random_u64(py: Python<'_>, rng_state: &Bound<'_, PyAny>) -> PyResult<(u64, Py<PyAny>)> {
    let random = py.import("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let seed = rnd.call_method1("getrandbits", (64u8,))?.extract::<u64>()?;
    Ok((seed, rnd.call_method0("getstate")?.unbind()))
}

/// Draw standard Gumbel variates from the caller's Python ``random.Random`` stream.
pub fn standard_gumbels(
    py: Python<'_>,
    rng_state: &Bound<'_, PyAny>,
    count: usize,
) -> PyResult<(Vec<f64>, Py<PyAny>)> {
    let random = py.import("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let mut values = Vec::with_capacity(count);
    for _ in 0..count {
        let u = rnd.call_method0("random")?.extract::<f64>()?;
        // CPython random() is in [0, 1); guard the exact endpoints for log safety.
        let u = u.clamp(f64::MIN_POSITIVE, 1.0 - f64::EPSILON);
        values.push(-(-u.ln()).ln());
    }
    Ok((values, rnd.call_method0("getstate")?.unbind()))
}
