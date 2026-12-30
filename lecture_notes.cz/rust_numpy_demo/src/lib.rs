use numpy::{IntoPyArray, PyArray1, PyReadonlyArray1};
use pyo3::prelude::*;

#[pyfunction]
fn square<'py>(py: Python<'py>, values: PyReadonlyArray1<'py, f64>) -> Bound<'py, PyArray1<f64>> {
    values
        .as_array()
        .mapv(|value| value * value)
        .into_pyarray(py)
}

#[pymodule]
fn rust_numpy_demo(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(square, module)?)?;
    Ok(())
}
