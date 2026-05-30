import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'transactions_repository.dart';

final transactionsRepositoryProvider =
    Provider((_) => TransactionsRepository());

class TransactionsFilter {
  final String? month;
  final String? categoryId;
  final String? type;
  final String? search;
  final int page;

  const TransactionsFilter({
    this.month,
    this.categoryId,
    this.type,
    this.search,
    this.page = 1,
  });

  TransactionsFilter copyWith({
    String? month,
    String? categoryId,
    String? type,
    String? search,
    int? page,
  }) =>
      TransactionsFilter(
        month: month ?? this.month,
        categoryId: categoryId ?? this.categoryId,
        type: type ?? this.type,
        search: search ?? this.search,
        page: page ?? this.page,
      );
}

final transactionsFilterProvider =
    StateProvider<TransactionsFilter>((_) => const TransactionsFilter());

final transactionsProvider =
    FutureProvider<Map<String, dynamic>>((ref) {
  final filter = ref.watch(transactionsFilterProvider);
  return ref.read(transactionsRepositoryProvider).getTransactions(
        month: filter.month,
        categoryId: filter.categoryId,
        type: filter.type,
        search: filter.search,
        page: filter.page,
      );
});

final categoriesForTxnProvider =
    FutureProvider<List<Map<String, dynamic>>>((ref) {
  return ref.read(transactionsRepositoryProvider).getCategories();
});
