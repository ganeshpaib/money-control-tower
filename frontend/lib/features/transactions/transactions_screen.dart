import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:money_control_tower/core/widgets/loading_view.dart';
import 'package:money_control_tower/core/widgets/error_view.dart';
import 'transactions_provider.dart';
import 'transactions_repository.dart';

class TransactionsScreen extends ConsumerStatefulWidget {
  const TransactionsScreen({super.key});

  @override
  ConsumerState<TransactionsScreen> createState() =>
      _TransactionsScreenState();
}

class _TransactionsScreenState
    extends ConsumerState<TransactionsScreen> {
  final _searchCtrl = TextEditingController();

  @override
  void dispose() {
    _searchCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final txnsAsync = ref.watch(transactionsProvider);
    final filter = ref.watch(transactionsFilterProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Transactions')),
      body: Column(
        children: [
          // Filter bar
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
            child: Row(children: [
              Expanded(
                child: TextField(
                  controller: _searchCtrl,
                  decoration: const InputDecoration(
                    hintText: 'Search description…',
                    prefixIcon: Icon(Icons.search),
                    isDense: true,
                    border: OutlineInputBorder(),
                  ),
                  onChanged: (v) =>
                      ref.read(transactionsFilterProvider.notifier).update(
                            (s) => s.copyWith(search: v, page: 1),
                          ),
                ),
              ),
              const SizedBox(width: 12),
              DropdownButton<String?>(
                value: filter.type,
                hint: const Text('Type'),
                items: const [
                  DropdownMenuItem(value: null, child: Text('All')),
                  DropdownMenuItem(value: 'D', child: Text('Debit')),
                  DropdownMenuItem(value: 'C', child: Text('Credit')),
                ],
                onChanged: (v) =>
                    ref.read(transactionsFilterProvider.notifier).update(
                          (s) => s.copyWith(type: v, page: 1),
                        ),
              ),
            ]),
          ),
          const SizedBox(height: 8),
          // Table
          Expanded(
            child: txnsAsync.when(
              data: (data) {
                final items = (data['items'] as List)
                    .cast<Map<String, dynamic>>();
                final total = data['total'] as int;
                final page = data['page'] as int;
                final perPage = data['per_page'] as int;

                if (items.isEmpty) {
                  return const Center(
                      child: Text('No transactions match'));
                }

                return Column(
                  children: [
                    Expanded(
                      child: SingleChildScrollView(
                        scrollDirection: Axis.horizontal,
                        child: SingleChildScrollView(
                          child: DataTable(
                            columnSpacing: 20,
                            headingRowColor: WidgetStateProperty.all(
                                const Color(0xFFF8FAFC)),
                            columns: const [
                              DataColumn(label: Text('Date')),
                              DataColumn(label: Text('Description')),
                              DataColumn(
                                  label: Text('Amount'), numeric: true),
                              DataColumn(label: Text('Type')),
                              DataColumn(
                                  label: Text('Balance'), numeric: true),
                              DataColumn(label: Text('Category')),
                            ],
                            rows: items.map((txn) {
                              final isDebit =
                                  txn['transaction_type'] == 'D';
                              return DataRow(cells: [
                                DataCell(Text(txn['transaction_date']
                                    as String)),
                                DataCell(
                                  ConstrainedBox(
                                    constraints: const BoxConstraints(
                                        maxWidth: 300),
                                    child: Text(
                                        txn['description'] as String,
                                        overflow:
                                            TextOverflow.ellipsis),
                                  ),
                                ),
                                DataCell(Text(
                                  '${isDebit ? '-' : '+'}₹${txn['amount']}',
                                  style: TextStyle(
                                      color: isDebit
                                          ? Colors.red
                                          : Colors.green),
                                )),
                                DataCell(Chip(
                                  label: Text(isDebit ? 'D' : 'C',
                                      style: const TextStyle(
                                          fontSize: 11)),
                                  backgroundColor: isDebit
                                      ? Colors.red.shade100
                                      : Colors.green.shade100,
                                  materialTapTargetSize:
                                      MaterialTapTargetSize.shrinkWrap,
                                  padding: EdgeInsets.zero,
                                )),
                                DataCell(
                                    Text('₹${txn['balance'] ?? '-'}')),
                                DataCell(_CategoryDropdown(
                                  txnId: txn['id'] as String,
                                  currentCategoryId:
                                      txn['category_id'] as String?,
                                )),
                              ]);
                            }).toList(),
                          ),
                        ),
                      ),
                    ),
                    // Pagination
                    Padding(
                      padding: const EdgeInsets.all(8),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text('$total results'),
                          const SizedBox(width: 16),
                          IconButton(
                            icon: const Icon(Icons.chevron_left),
                            onPressed: page <= 1
                                ? null
                                : () => ref
                                    .read(transactionsFilterProvider
                                        .notifier)
                                    .update((s) =>
                                        s.copyWith(page: page - 1)),
                          ),
                          Text(
                              'Page $page of ${((total - 1) ~/ perPage) + 1}'),
                          IconButton(
                            icon: const Icon(Icons.chevron_right),
                            onPressed: page * perPage >= total
                                ? null
                                : () => ref
                                    .read(transactionsFilterProvider
                                        .notifier)
                                    .update((s) =>
                                        s.copyWith(page: page + 1)),
                          ),
                        ],
                      ),
                    ),
                  ],
                );
              },
              loading: () => const LoadingView(),
              error: (e, _) => ErrorView(
                message: e.toString(),
                onRetry: () => ref.invalidate(transactionsProvider),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _CategoryDropdown extends ConsumerWidget {
  final String txnId;
  final String? currentCategoryId;

  const _CategoryDropdown({
    required this.txnId,
    required this.currentCategoryId,
  });

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final catsAsync = ref.watch(categoriesForTxnProvider);

    return catsAsync.when(
      data: (cats) => DropdownButton<String>(
        value: currentCategoryId,
        isDense: true,
        underline: const SizedBox(),
        items: cats
            .map((c) => DropdownMenuItem<String>(
                  value: c['id'] as String,
                  child: Text(c['name'] as String,
                      style: const TextStyle(fontSize: 12)),
                ))
            .toList(),
        onChanged: (newId) async {
          if (newId == null || newId == currentCategoryId) return;
          await TransactionsRepository()
              .updateCategory(txnId, newId);
          ref.invalidate(transactionsProvider);
        },
      ),
      loading: () => const SizedBox(
          width: 16,
          height: 16,
          child: CircularProgressIndicator(strokeWidth: 2)),
      error: (_, __) =>
          Text(currentCategoryId ?? '', style: const TextStyle(fontSize: 12)),
    );
  }
}
