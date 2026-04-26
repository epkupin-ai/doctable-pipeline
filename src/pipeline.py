"""Main extraction pipeline."""

from pdf_text import extract_text_parts
from vision import extract_scanned_pages
from writer import save_csv, split_and_save
from cost_tracker import CostTracker
from logger import setup_logger


def extract_pdf(pdf_path, use_vision=False, output_path=None, patterns=None, logger=None):
    """Extract parts from PDF catalog.

    Args:
        pdf_path: Path to input PDF
        use_vision: If True, use Claude Vision for scanned pages
        output_path: Path for output CSV (default: replace .pdf with .csv)
        patterns: List of regex patterns for section detection (default: from config)
        logger: Logger instance (optional)

    Returns:
        Dictionary with extraction results
    """
    if logger is None:
        logger = setup_logger()

    if output_path is None:
        output_path = pdf_path.replace(".pdf", ".csv")

    cost_tracker = CostTracker()
    failed_pages = {}

    logger.info(f"Starting extraction: {pdf_path}")
    if use_vision:
        logger.info("Vision fallback: enabled")

    # Step 1: Extract from text-based tables
    logger.info("Extracting tables via pdfplumber...")
    try:
        text_rows, scanned_pages = extract_text_parts(pdf_path, patterns=patterns)
        logger.info(f"  Found {len(text_rows)} parts via pdfplumber")
    except Exception as e:
        logger.error(f"Pdfplumber extraction failed: {e}")
        text_rows = []
        scanned_pages = []
        failed_pages["pdfplumber"] = str(e)[:200]

    # Step 2: Extract from scanned pages if requested
    vision_rows = []
    if use_vision and scanned_pages:
        logger.info(f"  Scanned pages detected: {[p[0] + 1 for p in scanned_pages]}")
        logger.info("Extracting scanned pages via Claude Vision...")
        try:
            vision_rows, vision_failed = extract_scanned_pages(pdf_path, scanned_pages, logger, cost_tracker)
            failed_pages.update(vision_failed)
            if vision_failed:
                logger.warning(f"  {len(vision_failed)} pages failed during Vision extraction")
            logger.info(f"  Found {len(vision_rows)} parts via Claude Vision")
            cost_summary = cost_tracker.get_summary()
            logger.info(
                f"Vision cost: {cost_summary['total_api_calls']} calls "
                f"({cost_summary['successful_calls']} ok, {cost_summary['failed_calls']} failed, "
                f"{cost_summary['retry_attempts']} retries), "
                f"est. ${cost_summary['estimated_cost_usd']:.4f}"
            )
        except Exception as e:
            logger.error(f"Vision extraction failed: {e}")
            failed_pages["vision_pipeline"] = str(e)[:200]

    # Step 3: Merge, validate, and split
    all_rows = text_rows + vision_rows
    logger.info(f"Validating and splitting {len(all_rows)} parts...")
    try:
        output_info = split_and_save(
            all_rows,
            output_path,
            cost_summary=cost_tracker.get_summary(),
            input_file=pdf_path,
            pdfplumber_count=len(text_rows),
            vision_count=len(vision_rows),
            failed_pages=failed_pages,
        )
        logger.info(f"Clean: {output_info['clean_file']} ({output_info['clean_rows']} rows)")
        logger.info(f"Review: {output_info['review_file']} ({output_info['review_rows']} rows)")
        logger.info(f"Report: {output_info['report_file']}")
    except Exception as e:
        logger.error(f"Failed to write output: {e}")
        raise

    summary = {
        "output_file": output_info["clean_file"],
        "total_parts": len(all_rows),
        "clean_parts": output_info["clean_rows"],
        "review_parts": output_info["review_rows"],
        "pdfplumber_parts": len(text_rows),
        "vision_parts": len(vision_rows),
        "failed_pages": failed_pages,
        "cost_summary": cost_tracker.get_summary(),
        "report_file": output_info["report_file"],
    }

    if failed_pages:
        logger.warning(f"Summary: {summary['clean_parts']} clean + {summary['review_parts']} review = {summary['total_parts']} total ({len(failed_pages)} pages/steps failed)")
    else:
        logger.info(f"Summary: {summary['clean_parts']} clean + {summary['review_parts']} review = {summary['total_parts']} total")

    return summary
