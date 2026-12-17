
#[derive(Debug, Clone)]
pub struct SolveReport
{
    pub signal: crate::coerce::signal::Signal,
    pub duration: std::time::Duration
}

pub fn solve<Model, Audit, Field, Queue, Cache, Probe>(model: Model) -> SolveReport
where
    Model: crate::model::ModelLike + Copy,
    Audit: crate::assert::audit::AuditLike<Model, Field> + crate::coerce::revert::Revertible,
    Field: crate::assert::field::FieldLike<Model>,
    Queue: crate::assert::queue::QueueLike<Model>,
    Cache: crate::assert::cache::CacheLike<Model>,
    Probe: crate::coerce::probe::ProbeLike<Model, Field> + crate::coerce::revert::Revertible,
    crate::coerce::solver::Solver<Model, Audit, Field, Queue, Cache, Probe>: From<Model>
{
    let mut solver = crate::coerce::solver::Solver::from(model);

    let mut solution = crate::solver::SolverLike::solution(& mut solver);

    let instant = std::time::Instant::now();

    let signal = solution.finish();

    let duration = instant.elapsed();

    let report = SolveReport { signal, duration };

    return report;
}

#[derive(Debug, Clone)]
pub struct GaugeReport
{
    pub nexts: usize,
    pub locates: usize,
    pub settles: usize,
    pub negates: usize,
    pub selects: usize,
    pub coerces: usize,
    pub reverts: usize,
    pub signal: crate::coerce::signal::Signal,
    pub duration: std::time::Duration,
    pub validation: String
}

pub fn gauge<Model, Audit, Field, Queue, Cache, Probe>(model: Model, timeout: std::time::Duration, validate: fn(Model, & Field) -> String) -> Option<GaugeReport>
where
    Model: crate::model::ModelLike + Copy,
    Audit: crate::assert::audit::AuditLike<Model, Field> + crate::coerce::revert::Revertible,
    Field: crate::assert::field::FieldLike<Model>,
    Queue: crate::assert::queue::QueueLike<Model>,
    Cache: crate::assert::cache::CacheLike<Model>,
    Probe: crate::coerce::probe::ProbeLike<Model, Field> + crate::coerce::revert::Revertible,
    crate::coerce::solver::Solver<Model, Audit, Field, Queue, Cache, Probe>: From<Model>
{
    let mut solver = crate::coerce::solver::Solver::from(model);

    let mut solution = crate::solver::SolverLike::solution(& mut solver);

    let mut nexts = 0;
    let mut locates = 0;
    let mut settles = 0;
    let mut negates = 0;
    let mut selects = 0;
    let mut coerces = 0;
    let mut reverts = 0;
    
    let instant = std::time::Instant::now();

    let signal = loop
    {
        match unsafe { solution.step() }
        {
            Ok(action) => 
            {
                match action
                {
                    crate::coerce::action::Action::Assert { action } =>
                    {
                        match action
                        {
                            crate::assert::action::Action::Next =>
                            {
                                nexts += 1;
                            },
                            crate::assert::action::Action::Locate =>
                            {
                                locates += 1;
                            },
                            crate::assert::action::Action::Settle =>
                            {
                                settles += 1;
                            },
                            crate::assert::action::Action::Negate =>
                            {
                                negates += 1;
                            }
                        };
                    },
                    crate::coerce::action::Action::Select =>
                    {
                        selects += 1;
                    },
                    crate::coerce::action::Action::Coerce =>
                    {
                        if instant.elapsed() > timeout
                        {
                            return None;
                        };

                        coerces += 1;
                    },
                    crate::coerce::action::Action::Revert =>
                    {
                        reverts += 1;
                    }
                };
            },
            Err(signal) =>
            {
                break signal;
            }
        }
    };

    let duration = instant.elapsed();

    let validation = validate(model, solver.inner().field());

    let report = GaugeReport { nexts, locates, settles, negates, selects, coerces, reverts, signal, duration, validation };

    return Some(report);
}

const PERPETUAL: std::time::Duration = std::time::Duration::from_secs(u64::MAX);

#[derive(Debug, Clone)]
pub struct BenchReport
{
    pub sample: GaugeReport,
    pub durations: Box<[std::time::Duration]>
}

pub fn bench<Model, Audit, Field, Queue, Cache, Probe>(model: Model, minimum: usize, prepare: std::time::Duration, mut timeout: std::time::Duration, validate: fn(Model, & Field) -> String) -> BenchReport
where
    Model: crate::model::ModelLike + Copy,
    Audit: crate::assert::audit::AuditLike<Model, Field> + crate::coerce::revert::Revertible,
    Field: crate::assert::field::FieldLike<Model>,
    Queue: crate::assert::queue::QueueLike<Model>,
    Cache: crate::assert::cache::CacheLike<Model>,
    Probe: crate::coerce::probe::ProbeLike<Model, Field> + crate::coerce::revert::Revertible,
    crate::coerce::solver::Solver<Model, Audit, Field, Queue, Cache, Probe>: From<Model>
{
    timeout += prepare;

    let instant = std::time::Instant::now();

    let mut durations = Vec::new();

    let sample = gauge(model, PERPETUAL, validate).unwrap();

    println!("{:?}", sample);

    assert!(matches!(sample.signal, crate::coerce::signal::Signal::Finish), "bench gauge did not finish");

    assert_eq!(sample.validation, "ok", "bench guage failed validation");

    loop
    {
        if durations.len() >= minimum && instant.elapsed() > timeout
        {
            break;
        };

        let report = solve(model);

        assert!(matches!(report.signal, crate::coerce::signal::Signal::Finish), "bentch solve did not finish");

        if instant.elapsed() < prepare
        {
            continue;
        };

        durations.push(report.duration);

        print!("{:0.2?} ", report.duration);

        std::io::Write::flush(& mut std::io::stdout()).unwrap();
    };

    println!("");

    let durations = durations.into_boxed_slice();

    let report = BenchReport { sample, durations };

    return report;
}

pub fn get_bench_write_handle(duration_file_path: & str, showcase_file_path: & str) -> impl FnMut((&str, BenchReport))
{
    let duration_file = std::fs::OpenOptions::new().create(true).append(true).open(duration_file_path).unwrap();

    let mut duration_writer = csv::WriterBuilder::new().has_headers(false).from_writer(duration_file);

    let showcase_file = std::fs::OpenOptions::new().create(true).append(true).open(showcase_file_path).unwrap();

    let mut showcase_writer = csv::WriterBuilder::new().has_headers(false).from_writer(showcase_file);

    let handle = move |(name, report): (& str, BenchReport)|
    {
        for duration in report.durations.iter()
        {
            let duration = duration.as_nanos().to_string();

            duration_writer.write_record(& [name, & duration]).unwrap();

            duration_writer.flush().unwrap();
        };

        let sample = report.sample;

        let sample_row = [
            name,
            & sample.nexts.to_string(), 
            & sample.locates.to_string(), 
            & sample.settles.to_string(), 
            & sample.negates.to_string(), 
            & sample.selects.to_string(), 
            & sample.coerces.to_string(), 
            & sample.reverts.to_string(), 
            & sample.validation
        ];

        showcase_writer.write_record(& sample_row).unwrap();
    };

    return handle;
}