import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:file_picker/file_picker.dart';
import 'package:money_control_tower/core/widgets/loading_view.dart';
import 'package:money_control_tower/core/widgets/error_view.dart';
import 'upload_provider.dart';

class UploadScreen extends ConsumerWidget {
  const UploadScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final uploadState = ref.watch(uploadProvider);
    final uploadsAsync = ref.watch(uploadsListProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Upload Statement')),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  children: [
                    const Icon(Icons.upload_file,
                        size: 48, color: Color(0xFF6366F1)),
                    const SizedBox(height: 12),
                    const Text('Upload HSBC PDF Statement',
                        style: TextStyle(
                            fontSize: 18, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 8),
                    const Text('Supports HSBC composite statement format',
                        style: TextStyle(color: Colors.grey)),
                    const SizedBox(height: 16),
                    uploadState.when(
                      data: (result) => result == null
                          ? const _PickButton()
                          : _SuccessView(result: result),
                      loading: () => const LoadingView(),
                      error: (e, _) => ErrorView(
                        message: e.toString(),
                        onRetry: () =>
                            ref.read(uploadProvider.notifier).reset(),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 24),
            const Text('Upload History',
                style:
                    TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            Expanded(
              child: uploadsAsync.when(
                data: (uploads) => uploads.isEmpty
                    ? const Center(child: Text('No uploads yet'))
                    : _UploadHistoryTable(uploads: uploads),
                loading: () => const LoadingView(),
                error: (e, _) => ErrorView(message: e.toString()),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _PickButton extends ConsumerWidget {
  const _PickButton({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return ElevatedButton.icon(
      icon: const Icon(Icons.folder_open),
      label: const Text('Choose PDF File'),
      onPressed: () async {
        final result = await FilePicker.platform.pickFiles(
          type: FileType.custom,
          allowedExtensions: ['pdf'],
          withData: true,
        );
        if (result == null || result.files.single.bytes == null) return;
        final file = result.files.single;
        // Capture notifier before async gap
        final notifier = ref.read(uploadProvider.notifier);
        await notifier.upload(file.name, file.bytes!.toList());
        ref.invalidate(uploadsListProvider);
      },
    );
  }
}

class _SuccessView extends ConsumerWidget {
  final Map<String, dynamic> result;

  const _SuccessView({super.key, required this.result});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Column(
      children: [
        const Icon(Icons.check_circle, color: Colors.green, size: 32),
        const SizedBox(height: 8),
        Text('Imported ${result['transactions_imported']} transactions'),
        if ((result['transactions_skipped_duplicate'] ?? 0) > 0)
          Text(
            'Skipped ${result['transactions_skipped_duplicate']} duplicates',
            style: const TextStyle(color: Colors.orange),
          ),
        const SizedBox(height: 12),
        OutlinedButton(
          onPressed: () => ref.read(uploadProvider.notifier).reset(),
          child: const Text('Upload Another'),
        ),
      ],
    );
  }
}

class _UploadHistoryTable extends StatelessWidget {
  final List<Map<String, dynamic>> uploads;

  const _UploadHistoryTable({required this.uploads});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: SingleChildScrollView(
        child: DataTable(
          columns: const [
            DataColumn(label: Text('File')),
            DataColumn(label: Text('Status')),
            DataColumn(label: Text('Uploaded')),
          ],
          rows: uploads.map((u) {
            final status = u['status'] as String;
            return DataRow(cells: [
              DataCell(Text(u['file_name'] as String? ?? '')),
              DataCell(Chip(
                label: Text(status),
                backgroundColor: status == 'processed'
                    ? Colors.green.shade100
                    : status == 'failed'
                        ? Colors.red.shade100
                        : Colors.orange.shade100,
              )),
              DataCell(Text(
                ((u['created_at'] as String?) ?? '').length >= 10
                    ? (u['created_at'] as String).substring(0, 10)
                    : (u['created_at'] as String?) ?? '',
              )),
            ]);
          }).toList(),
        ),
      ),
    );
  }
}
