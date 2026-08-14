"""
Model Evaluation Module for LLM Performance Assessment
Uses QAEvalChain-inspired methodology to evaluate model responses
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
import json
from datetime import datetime

# Lazy import pandas only when needed
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    logging.warning("Pandas not available. Some export features will be limited.")

# Lazy import LangChain only when needed
LANGCHAIN_AVAILABLE = False  # Default to False, load on demand

logger = logging.getLogger(__name__)


class ModelEvaluator:
    """
    A class to evaluate LLM model performance and accuracy using QAEvalChain methodology.
    Tracks model quality, response accuracy, and provides detailed performance metrics.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the ModelEvaluator.
        
        Args:
            api_key (str, optional): OpenAI API key for QAEvalChain
        """
        self.api_key = api_key
        self.evaluation_results: List[Dict[str, Any]] = []
        self.performance_metrics: Dict[str, Any] = {}
        
        # Initialize QAEvalChain if available
        if LANGCHAIN_AVAILABLE and self.api_key:
            try:
                self.eval_chain = QAEvalChain.from_llm(
                    ChatOpenAI(api_key=self.api_key, temperature=0)
                )
                logger.info("QAEvalChain initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize QAEvalChain: {e}")
                self.eval_chain = None
        else:
            self.eval_chain = None
            logger.info("Using fallback evaluation methods")
    
    def evaluate_single_response(
        self,
        question: str,
        answer: str,
        ground_truth: Optional[str] = None,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluate a single model response for quality and accuracy.
        
        Args:
            question (str): The input question/prompt
            answer (str): The model's generated answer
            ground_truth (str, optional): The expected/correct answer for comparison
            context (str, optional): Additional context used in generation
            
        Returns:
            Dict[str, Any]: Evaluation results including scores and metrics
        """
        logger.info(f"Evaluating response for question: {question[:50]}...")
        
        evaluation = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': answer,
            'ground_truth': ground_truth,
            'context_length': len(context) if context else 0
        }
        
        # Use QAEvalChain if available
        if self.eval_chain and ground_truth:
            try:
                eval_result = self._evaluate_with_qaeval_chain(
                    question, answer, ground_truth
                )
                evaluation.update(eval_result)
            except Exception as e:
                logger.error(f"QAEvalChain evaluation failed: {e}")
                evaluation.update(self._fallback_evaluation(question, answer, ground_truth))
        else:
            # Fallback evaluation methods
            evaluation.update(self._fallback_evaluation(question, answer, ground_truth))
        
        # Store evaluation result
        self.evaluation_results.append(evaluation)
        
        return evaluation
    
    def _evaluate_with_qaeval_chain(
        self,
        question: str,
        answer: str,
        ground_truth: str
    ) -> Dict[str, Any]:
        """
        Evaluate using LangChain's QAEvalChain.
        
        Args:
            question (str): The question
            answer (str): Model's answer
            ground_truth (str): Expected answer
            
        Returns:
            Dict[str, Any]: QAEvalChain evaluation results
        """
        examples = [
            {
                "query": question,
                "answer": answer,
                "result": ground_truth
            }
        ]
        
        predictions = self.eval_chain.evaluate(
            examples,
            predictions=[{"result": answer}]
        )
        
        return {
            'qaeval_score': predictions[0].get('score', 0.0),
            'qaeval_reasoning': predictions[0].get('reasoning', ''),
            'evaluation_method': 'QAEvalChain',
            'correctness': predictions[0].get('score', 0.0) > 0.7
        }
    
    def _fallback_evaluation(
        self,
        question: str,
        answer: str,
        ground_truth: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Fallback evaluation methods when QAEvalChain is not available.
        Uses heuristic-based quality metrics.
        
        Args:
            question (str): The question
            answer (str): Model's answer
            ground_truth (str, optional): Expected answer
            
        Returns:
            Dict[str, Any]: Evaluation metrics
        """
        metrics = {}
        
        # 1. Response Quality Metrics
        metrics['response_length'] = len(answer)
        metrics['response_word_count'] = len(answer.split())
        metrics['is_empty'] = len(answer.strip()) == 0
        metrics['has_punctuation'] = any(p in answer for p in ['.', '!', '?'])
        
        # 2. Relevance Score (basic keyword matching)
        question_keywords = set(question.lower().split())
        answer_keywords = set(answer.lower().split())
        keyword_overlap = len(question_keywords.intersection(answer_keywords))
        metrics['keyword_relevance_score'] = min(
            keyword_overlap / len(question_keywords) if question_keywords else 0,
            1.0
        )
        
        # 3. Completeness Score
        metrics['completeness_score'] = self._calculate_completeness(answer)
        
        # 4. Accuracy Score (if ground truth available)
        if ground_truth:
            metrics['accuracy_score'] = self._calculate_accuracy(answer, ground_truth)
            metrics['similarity_score'] = self._calculate_similarity(answer, ground_truth)
        else:
            metrics['accuracy_score'] = None
            metrics['similarity_score'] = None
        
        # 5. Overall Quality Score
        metrics['overall_quality_score'] = self._calculate_overall_quality(metrics)
        
        # 6. Pass/Fail Assessment
        metrics['evaluation_method'] = 'Fallback_Heuristic'
        metrics['correctness'] = metrics['overall_quality_score'] > 0.6
        
        return metrics
    
    def _calculate_completeness(self, answer: str) -> float:
        """
        Calculate response completeness based on structure and content.
        
        Args:
            answer (str): The answer to evaluate
            
        Returns:
            float: Completeness score (0-1)
        """
        score = 0.0
        
        # Check for minimum length
        if len(answer) > 50:
            score += 0.3
        
        # Check for structured content (sentences)
        sentences = [s.strip() for s in answer.split('.') if s.strip()]
        if len(sentences) >= 2:
            score += 0.3
        
        # Check for proper capitalization
        if answer and answer[0].isupper():
            score += 0.2
        
        # Check for ending punctuation
        if answer and answer.rstrip()[-1] in ['.', '!', '?']:
            score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_accuracy(self, answer: str, ground_truth: str) -> float:
        """
        Calculate accuracy by comparing answer to ground truth.
        
        Args:
            answer (str): Model's answer
            ground_truth (str): Expected answer
            
        Returns:
            float: Accuracy score (0-1)
        """
        answer_lower = answer.lower().strip()
        truth_lower = ground_truth.lower().strip()
        
        # Exact match
        if answer_lower == truth_lower:
            return 1.0
        
        # Substring match
        if truth_lower in answer_lower or answer_lower in truth_lower:
            return 0.8
        
        # Word overlap
        answer_words = set(answer_lower.split())
        truth_words = set(truth_lower.split())
        
        if not truth_words:
            return 0.0
        
        overlap = len(answer_words.intersection(truth_words))
        return min(overlap / len(truth_words), 1.0)
    
    def _calculate_similarity(self, answer: str, ground_truth: str) -> float:
        """
        Calculate semantic similarity between answer and ground truth.
        Uses simple token-based similarity.
        
        Args:
            answer (str): Model's answer
            ground_truth (str): Expected answer
            
        Returns:
            float: Similarity score (0-1)
        """
        # Jaccard similarity
        answer_tokens = set(answer.lower().split())
        truth_tokens = set(ground_truth.lower().split())
        
        if not answer_tokens and not truth_tokens:
            return 1.0
        if not answer_tokens or not truth_tokens:
            return 0.0
        
        intersection = len(answer_tokens.intersection(truth_tokens))
        union = len(answer_tokens.union(truth_tokens))
        
        return intersection / union if union > 0 else 0.0
    
    def _calculate_overall_quality(self, metrics: Dict[str, Any]) -> float:
        """
        Calculate overall quality score from individual metrics.
        
        Args:
            metrics (Dict[str, Any]): Individual metric scores
            
        Returns:
            float: Overall quality score (0-1)
        """
        weights = {
            'completeness_score': 0.3,
            'keyword_relevance_score': 0.3,
            'accuracy_score': 0.4  # Highest weight if available
        }
        
        total_score = 0.0
        total_weight = 0.0
        
        for metric, weight in weights.items():
            if metric in metrics and metrics[metric] is not None:
                total_score += metrics[metric] * weight
                total_weight += weight
        
        return total_score / total_weight if total_weight > 0 else 0.5
    
    def evaluate_batch_responses(
        self,
        qa_pairs: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Evaluate multiple Q&A pairs in batch.
        
        Args:
            qa_pairs (List[Dict[str, str]]): List of dicts with 'question', 'answer', 
                                              optional 'ground_truth' and 'context'
        
        Returns:
            Dict[str, Any]: Batch evaluation results with aggregate metrics
        """
        logger.info(f"Evaluating batch of {len(qa_pairs)} responses...")
        
        batch_results = []
        
        for pair in qa_pairs:
            result = self.evaluate_single_response(
                question=pair.get('question', ''),
                answer=pair.get('answer', ''),
                ground_truth=pair.get('ground_truth'),
                context=pair.get('context')
            )
            batch_results.append(result)
        
        # Calculate aggregate metrics
        aggregate_metrics = self._calculate_aggregate_metrics(batch_results)
        
        return {
            'batch_size': len(qa_pairs),
            'individual_results': batch_results,
            'aggregate_metrics': aggregate_metrics,
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_aggregate_metrics(
        self,
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate aggregate metrics from individual evaluation results.
        
        Args:
            results (List[Dict[str, Any]]): Individual evaluation results
            
        Returns:
            Dict[str, Any]: Aggregate metrics
        """
        if not results:
            return {}
        
        # Use pandas if available for faster calculation, otherwise use manual calculation
        if PANDAS_AVAILABLE:
            df = pd.DataFrame(results)
            
            metrics = {
                'total_evaluations': len(results),
                'avg_overall_quality': df['overall_quality_score'].mean() if 'overall_quality_score' in df else None,
                'avg_completeness': df['completeness_score'].mean() if 'completeness_score' in df else None,
                'avg_relevance': df['keyword_relevance_score'].mean() if 'keyword_relevance_score' in df else None,
                'pass_rate': df['correctness'].sum() / len(results) if 'correctness' in df else None,
                'avg_response_length': df['response_length'].mean() if 'response_length' in df else None,
                'empty_responses': df['is_empty'].sum() if 'is_empty' in df else 0
            }
            
            # Add accuracy metrics if ground truth was provided
            if 'accuracy_score' in df and df['accuracy_score'].notna().any():
                metrics['avg_accuracy'] = df['accuracy_score'].mean()
                metrics['avg_similarity'] = df['similarity_score'].mean() if 'similarity_score' in df else None
        else:
            # Manual calculation without pandas
            metrics = self._calculate_metrics_manually(results)
        
        return metrics
    
    def _calculate_metrics_manually(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Manual metric calculation without pandas."""
        total = len(results)
        
        metrics = {'total_evaluations': total}
        
        # Calculate averages manually
        for key in ['overall_quality_score', 'completeness_score', 'keyword_relevance_score', 'response_length', 'accuracy_score', 'similarity_score']:
            values = [r.get(key) for r in results if r.get(key) is not None]
            metrics[f'avg_{key.replace("_score", "")}'] = sum(values) / len(values) if values else None
        
        # Calculate pass rate
        correct = sum(1 for r in results if r.get('correctness'))
        metrics['pass_rate'] = correct / total if total > 0 else None
        
        # Count empty responses
        metrics['empty_responses'] = sum(1 for r in results if r.get('is_empty'))
        
        return metrics
    
    def get_performance_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive performance report from all evaluations.
        
        Returns:
            Dict[str, Any]: Detailed performance report
        """
        if not self.evaluation_results:
            return {
                'status': 'no_evaluations',
                'message': 'No evaluations performed yet'
            }
        
        aggregate = self._calculate_aggregate_metrics(self.evaluation_results)
        
        report = {
            'report_generated_at': datetime.now().isoformat(),
            'total_evaluations': len(self.evaluation_results),
            'evaluation_period': {
                'start': self.evaluation_results[0]['timestamp'],
                'end': self.evaluation_results[-1]['timestamp']
            },
            'performance_metrics': aggregate,
            'model_status': self._determine_model_status(aggregate),
            'recommendations': self._generate_recommendations(aggregate)
        }
        
        return report
    
    def _determine_model_status(self, metrics: Dict[str, Any]) -> str:
        """
        Determine overall model status based on metrics.
        
        Args:
            metrics (Dict[str, Any]): Aggregate metrics
            
        Returns:
            str: Model status (Excellent, Good, Fair, Poor)
        """
        avg_quality = metrics.get('avg_overall_quality', 0)
        pass_rate = metrics.get('pass_rate', 0)
        
        if avg_quality >= 0.8 and pass_rate >= 0.9:
            return 'Excellent'
        elif avg_quality >= 0.7 and pass_rate >= 0.75:
            return 'Good'
        elif avg_quality >= 0.5 and pass_rate >= 0.6:
            return 'Fair'
        else:
            return 'Poor - Requires Attention'
    
    def _generate_recommendations(self, metrics: Dict[str, Any]) -> List[str]:
        """
        Generate actionable recommendations based on performance metrics.
        
        Args:
            metrics (Dict[str, Any]): Aggregate metrics
            
        Returns:
            List[str]: List of recommendations
        """
        recommendations = []
        
        avg_quality = metrics.get('avg_overall_quality', 0)
        pass_rate = metrics.get('pass_rate', 0)
        avg_completeness = metrics.get('avg_completeness', 0)
        avg_relevance = metrics.get('avg_relevance', 0)
        empty_responses = metrics.get('empty_responses', 0)
        
        # Quality recommendations
        if avg_quality < 0.6:
            recommendations.append(
                "⚠️ Overall quality is below acceptable threshold. "
                "Consider fine-tuning prompts or model parameters."
            )
        
        # Pass rate recommendations
        if pass_rate < 0.7:
            recommendations.append(
                "⚠️ Pass rate is low. Review failed responses and adjust "
                "prompt engineering strategy."
            )
        
        # Completeness recommendations
        if avg_completeness < 0.6:
            recommendations.append(
                "📝 Responses lack completeness. Consider adding explicit "
                "instructions for structured, detailed answers."
            )
        
        # Relevance recommendations
        if avg_relevance < 0.5:
            recommendations.append(
                "🎯 Keyword relevance is low. Ensure prompts clearly specify "
                "the information required."
            )
        
        # Empty responses
        if empty_responses > 0:
            recommendations.append(
                f"🚨 {empty_responses} empty responses detected. "
                "Investigate error handling and fallback mechanisms."
            )
        
        # Positive feedback
        if avg_quality >= 0.8 and pass_rate >= 0.9:
            recommendations.append(
                "✅ Model performance is excellent! Maintain current prompt "
                "engineering and monitoring practices."
            )
        
        return recommendations if recommendations else [
            "✅ No critical issues detected. Continue monitoring performance."
        ]
    
    def export_results_to_csv(self, output_path: str) -> None:
        """
        Export evaluation results to CSV for analysis.
        
        Args:
            output_path (str): Path to save CSV file
        """
        if not self.evaluation_results:
            logger.warning("No results to export")
            return
        
        if not PANDAS_AVAILABLE:
            logger.error("Pandas not available. Cannot export to CSV.")
            # Fallback: export as JSON
            import json
            json_path = output_path.replace('.csv', '.json')
            with open(json_path, 'w') as f:
                json.dump(self.evaluation_results, f, indent=2)
            logger.info(f"Exported as JSON instead: {json_path}")
            return
        
        df = pd.DataFrame(self.evaluation_results)
        df.to_csv(output_path, index=False)
        logger.info(f"Evaluation results exported to {output_path}")
    
    def reset_evaluations(self) -> None:
        """Reset all evaluation results."""
        self.evaluation_results = []
        self.performance_metrics = {}
        logger.info("Evaluation results reset")

