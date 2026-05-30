import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:money_control_tower/core/widgets/loading_view.dart';
import 'package:money_control_tower/core/widgets/error_view.dart';
import 'categories_provider.dart';
import 'categories_repository.dart';

class CategoriesScreen extends ConsumerWidget {
  const CategoriesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final catsAsync = ref.watch(categoriesProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Categories'),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16),
            child: ElevatedButton.icon(
              icon: const Icon(Icons.add),
              label: const Text('Add Category'),
              onPressed: () => _showAddDialog(context, ref),
            ),
          ),
        ],
      ),
      body: catsAsync.when(
        data: (cats) => ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: cats.length,
          itemBuilder: (context, i) {
            final cat = cats[i];
            final color = _parseColor(cat['color'] as String);
            return Card(
              child: ListTile(
                leading: CircleAvatar(
                    backgroundColor: color, radius: 12),
                title: Text(cat['name'] as String),
                trailing: (cat['is_system'] as bool)
                    ? const Chip(
                        label: Text('System',
                            style: TextStyle(fontSize: 11)))
                    : IconButton(
                        icon: const Icon(Icons.delete_outline,
                            color: Colors.red),
                        onPressed: () async {
                          final confirmed = await _confirm(
                              context,
                              'Delete "${cat['name']}"? Transactions will be moved to Other.');
                          if (confirmed) {
                            await CategoriesRepository()
                                .deleteCategory(cat['id'] as String);
                            ref.invalidate(categoriesProvider);
                          }
                        },
                      ),
              ),
            );
          },
        ),
        loading: () => const LoadingView(),
        error: (e, _) => ErrorView(
          message: e.toString(),
          onRetry: () => ref.invalidate(categoriesProvider),
        ),
      ),
    );
  }

  Color _parseColor(String hex) {
    final h = hex.replaceFirst('#', '');
    return Color(int.parse('FF$h', radix: 16));
  }

  Future<bool> _confirm(BuildContext context, String message) async {
    return await showDialog<bool>(
          context: context,
          builder: (_) => AlertDialog(
            title: const Text('Confirm'),
            content: Text(message),
            actions: [
              TextButton(
                  onPressed: () => Navigator.pop(context, false),
                  child: const Text('Cancel')),
              ElevatedButton(
                  onPressed: () => Navigator.pop(context, true),
                  child: const Text('Delete')),
            ],
          ),
        ) ??
        false;
  }

  void _showAddDialog(BuildContext context, WidgetRef ref) {
    final nameCtrl = TextEditingController();
    String selectedColor = '#6366F1';
    const colors = [
      '#6366F1', '#22C55E', '#EF4444', '#F59E0B', '#0EA5E9',
      '#F97316', '#8B5CF6', '#EC4899', '#06B6D4', '#64748B',
    ];

    showDialog(
      context: context,
      builder: (_) => StatefulBuilder(builder: (ctx, setState) {
        return AlertDialog(
          title: const Text('Add Category'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: nameCtrl,
                decoration: const InputDecoration(
                    labelText: 'Category Name'),
              ),
              const SizedBox(height: 12),
              const Align(
                  alignment: Alignment.centerLeft,
                  child: Text('Color')),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                children: colors.map((c) {
                  final color = Color(
                      int.parse('FF${c.substring(1)}', radix: 16));
                  return GestureDetector(
                    onTap: () => setState(() => selectedColor = c),
                    child: CircleAvatar(
                      backgroundColor: color,
                      radius: 14,
                      child: selectedColor == c
                          ? const Icon(Icons.check,
                              color: Colors.white, size: 14)
                          : null,
                    ),
                  );
                }).toList(),
              ),
            ],
          ),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Cancel')),
            ElevatedButton(
              onPressed: () async {
                final name = nameCtrl.text.trim();
                if (name.isEmpty) return;
                await CategoriesRepository()
                    .createCategory(name, selectedColor);
                ref.invalidate(categoriesProvider);
                if (ctx.mounted) Navigator.pop(ctx);
              },
              child: const Text('Add'),
            ),
          ],
        );
      }),
    );
  }
}
