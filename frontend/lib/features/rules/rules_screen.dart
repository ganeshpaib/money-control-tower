import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:money_control_tower/core/widgets/loading_view.dart';
import 'package:money_control_tower/core/widgets/error_view.dart';
import 'package:money_control_tower/features/categories/categories_provider.dart';
import 'rules_provider.dart';
import 'rules_repository.dart';

class RulesScreen extends ConsumerWidget {
  const RulesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final rulesAsync = ref.watch(rulesProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Rules Engine'),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16),
            child: ElevatedButton.icon(
              icon: const Icon(Icons.add),
              label: const Text('Add Rule'),
              onPressed: () => _showAddDialog(context, ref),
            ),
          ),
        ],
      ),
      body: rulesAsync.when(
        data: (rules) => rules.isEmpty
            ? const Center(
                child: Padding(
                padding: EdgeInsets.all(32),
                child: Text(
                  'No rules yet.\nCreate rules to auto-categorize future uploads.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: Colors.grey),
                ),
              ))
            : SingleChildScrollView(
                padding: const EdgeInsets.all(16),
                child: DataTable(
                  columns: const [
                    DataColumn(label: Text('Name')),
                    DataColumn(label: Text('Match Field')),
                    DataColumn(label: Text('Match Value')),
                    DataColumn(label: Text('Category')),
                    DataColumn(label: Text('Priority')),
                    DataColumn(label: Text('Active')),
                    DataColumn(label: Text('')),
                  ],
                  rows: rules.map((rule) {
                    return DataRow(cells: [
                      DataCell(
                          Text(rule['rule_name'] as String? ?? '—')),
                      DataCell(
                          Text(rule['match_field'] as String)),
                      DataCell(
                          Text(rule['match_value'] as String)),
                      DataCell(Text(rule['category_id'] as String)),
                      DataCell(Text('${rule['priority']}')),
                      DataCell(Switch(
                        value: rule['is_active'] as bool,
                        onChanged: (v) async {
                          await RulesRepository()
                              .toggleRule(rule['id'] as String, v);
                          ref.invalidate(rulesProvider);
                        },
                      )),
                      DataCell(IconButton(
                        icon: const Icon(Icons.delete_outline,
                            color: Colors.red),
                        onPressed: () async {
                          await RulesRepository()
                              .deleteRule(rule['id'] as String);
                          ref.invalidate(rulesProvider);
                        },
                      )),
                    ]);
                  }).toList(),
                ),
              ),
        loading: () => const LoadingView(),
        error: (e, _) => ErrorView(
          message: e.toString(),
          onRetry: () => ref.invalidate(rulesProvider),
        ),
      ),
    );
  }

  void _showAddDialog(BuildContext context, WidgetRef ref) {
    final nameCtrl = TextEditingController();
    final valueCtrl = TextEditingController();
    String matchField = 'description_contains';
    String? selectedCategoryId;

    showDialog(
      context: context,
      builder: (_) => StatefulBuilder(builder: (ctx, setState) {
        return AlertDialog(
          title: const Text('Add Rule'),
          content: SizedBox(
            width: 400,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextField(
                  controller: nameCtrl,
                  decoration: const InputDecoration(
                      labelText: 'Rule Name (optional)'),
                ),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  value: matchField,
                  decoration: const InputDecoration(
                      labelText: 'Match Field'),
                  items: const [
                    DropdownMenuItem(
                        value: 'description_contains',
                        child: Text('Description Contains')),
                    DropdownMenuItem(
                        value: 'description_regex',
                        child: Text('Description Regex')),
                    DropdownMenuItem(
                        value: 'amount_equals',
                        child: Text('Amount Equals')),
                  ],
                  onChanged: (v) =>
                      setState(() => matchField = v!),
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: valueCtrl,
                  decoration: const InputDecoration(
                      labelText: 'Match Value'),
                ),
                const SizedBox(height: 8),
                Consumer(builder: (_, ref, __) {
                  final catsAsync = ref.watch(categoriesProvider);
                  return catsAsync.when(
                    data: (cats) => DropdownButtonFormField<String>(
                      value: selectedCategoryId,
                      decoration: const InputDecoration(
                          labelText: 'Category'),
                      items: cats
                          .map((c) => DropdownMenuItem<String>(
                                value: c['id'] as String,
                                child: Text(c['name'] as String),
                              ))
                          .toList(),
                      onChanged: (v) =>
                          setState(() => selectedCategoryId = v),
                    ),
                    loading: () =>
                        const CircularProgressIndicator(),
                    error: (_, __) =>
                        const Text('Could not load categories'),
                  );
                }),
              ],
            ),
          ),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Cancel')),
            ElevatedButton(
              onPressed: () async {
                final value = valueCtrl.text.trim();
                if (value.isEmpty || selectedCategoryId == null) {
                  return;
                }
                await RulesRepository().createRule(
                  matchField: matchField,
                  matchValue: value,
                  categoryId: selectedCategoryId!,
                  ruleName: nameCtrl.text.trim().isEmpty
                      ? null
                      : nameCtrl.text.trim(),
                );
                ref.invalidate(rulesProvider);
                if (ctx.mounted) Navigator.pop(ctx);
              },
              child: const Text('Create'),
            ),
          ],
        );
      }),
    );
  }
}
