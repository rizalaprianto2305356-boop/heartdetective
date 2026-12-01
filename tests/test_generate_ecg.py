from tools.generate_case_ecg import ECGGenerator

generator = ECGGenerator(
    r"E:\mit-bih-arrhythmia-database-1.0.0"
)

generator.generate(

    record="100",

    beat_index=1432,

    output_file=r"E:\HeartDetective\cases\case001\ecg.npy"

)